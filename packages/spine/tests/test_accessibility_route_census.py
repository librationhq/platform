"""Bounded-allowlist, fail-closed HTML route-enrollment regression census for `packages.spine.api.app.app` (no browser, no DB).

Scope and Limits:
  This module is a non-adversarial HTML route-enrollment regression census verifying that
  every FastAPI/Starlette/Pydantic route, parameter validator/default, `PrivateAttr`,
  dependency, mutable app/router field, middleware, exception handler, and first-party
  response surface on `packages.spine.api.app.app` either returns non-HTML machine data
  or is explicitly enrolled in `ENROLLED_HTML_ROUTES`.

  Limits (outside the threat model): an in-process Python test census cannot act as a
  security sandbox against deliberate same-process adversarial CPython memory, bytecode,
  AST, reflection, introspection, or `exec`-spoofing attacks. Those hostile same-process
  attacks are outside the threat model of this regression census.

Recognized route, handler, dependency, state, and response shapes (bounded list):
  Any route, router, app/state/extra seam, handler, dependency, parameter, helper, or
  response outside this bounded allowlist FAILS CLOSED loudly ("unrecognised route shape: ...").

  1. Application, router, state, and included-router shapes:
     - Exact `type(app) is FastAPI`, `type(app.router) is APIRouter`,
       `type(app.state) is starlette.datastructures.State` (with `__dict__` keys
       `{"_state"}` only), stock `FastAPI` / `APIRouter` / `APIRoute` / `Route` /
       `Mount` attribute sets (allowing only exact `api._openapi` as
       `app.__dict__["openapi"]`),
     - Every object in `app.state._state`, `app.extra`, and stock mutable
       `FastAPI` / `APIRouter` fields (`swagger_ui_parameters`, `openapi_tags`,
       `servers`, `openapi_external_docs`, `contact`, `license_info`,
       `swagger_ui_init_oauth`, `webhooks`, `router.responses`, `router.callbacks`,
       `router.dependencies`, `router.tags`) audited deeply with fail-closed
       rejection of unknown non-inert third-party/stdlib holders,
     - Included routers strictly `type(route) is _IncludedRouter` and
       `type(orig_router) is APIRouter` with stock `__dict__` fields only,
       empty `on_startup` / `on_shutdown`, and `_EffectiveRouteContext` with stock
       fields only,
     - `app.debug is False`, empty `dependency_overrides`, exact object-identity (`is`)
       checks for middleware (`DoorPolicy`), exception handlers (FastAPI defaults +
       `api.validation_refused` + key-bound `#1378` member browser error handlers
       `api.browser_http_error` on `StarletteHTTPException` and
       `api.browser_server_error` on `Exception` / `ServerErrorMiddleware.handler` +
       Starlette `ExceptionMiddleware` defaults),
       stock `build_middleware_stack`, `router.middleware_stack`, `router.default`,
       empty `on_startup` and `on_shutdown`, and stock lifespan.
  2. Recognized route classes (everything else fails closed):
     - Exact `APIRoute` with stock `__dict__` keys only (enrolled HTML routes in
       `ENROLLED_HTML_ROUTES`, non-HTML machine routes under `/api/`, `/webhooks/`,
       `/healthz`, or the single top-level built-console `console_spa` catch-all at
       `app.routes[-1]`),
     - The exact 4 FastAPI built-in docs `Route` entries (`/openapi.json`,
       `/docs`, `/docs/oauth2-redirect`, `/redoc`) verified by code/globals identity
       and stock `Route` fields,
     - At most one top-level `/assets` `StaticFiles(html=False)` `Mount` paired
       with `console_spa` with stock `Mount` fields.
     - Refused unconditionally: `app.frontend`/`router.frontend` low-priority
       routes, `Host`, all other `Mount`s, non-builtin `Route`s, unknown
       `BaseRoute` subclasses, duplicate `(method, path)` registrations, and
       earlier overlapping parameterized/wildcard routes shadowing enrolled HTML.
  3. Recognized machine-route handler, parameter, dependency, helper, and response shapes:
     - Source-inspectable Python endpoints, `Depends(...)` trees, all FastAPI
       `Dependant` parameter lists (`query_params`, `header_params`, `cookie_params`,
       `path_params`, `body_params`) including recursive `Annotated`/`Union`/container
       type-annotation unpacking, `response_model`, first-party `packages.*` helpers,
       closures, bound methods, descriptors, dataclasses (`dataclasses.fields`),
       `TypedDict`/`NamedTuple` field annotations, and Pydantic models (`model_fields` +
       nested annotations, `model_computed_fields`, `__private_attributes__` `PrivateAttr`
       defaults/factories, callable and non-callable `Annotated` metadata such as
       `GetPydanticSchema`, custom `__get_pydantic_core_schema__` markers, `Discriminator`,
       validators/serializers, `__pydantic_decorators__`), returning JSON/data or pinned
       non-HTML responses.
     - Refused unconditionally on machine routes and reachable helpers:
       dynamic code execution/reflection (`eval`, `exec`, `compile`, `globals`,
       `locals`, `__import__`, `importlib.import_module`, `pkgutil.resolve_name`,
       `pydoc.locate`, `sys.modules`, `sys._getframe`, `sys._current_frames`,
       `gc.get_referents`/`get_objects`/`get_referrers`, `inspect.currentframe`/
       `stack`/`trace`/`getmembers`/`getattr_static`, `vars`, `setattr`, `delattr`,
       non-literal `getattr`, 3-arg `type(...)`), reflective dunder access
       (`__getattribute__`, `__getstate__`, `__reduce__`, `__reduce_ex__`,
       `__base__`, `__bases__`, `__mro__`, `__subclasses__`, `__globals__`,
       `__code__`, `__closure__`, `__builtins__`, `__dict__`, `__new__`,
       `__delattr__`, non-`__name__` `__class__`, non-`super()` `.__init__`),
       post-construction response/header mutation, and any uninspectable callable
       outside C builtins and provenance-verified frozen stdlib / `@dataclass` /
       `NamedTuple` synthesized methods.
  4. Per-call memoization only:
     - Zero cross-call mutable caches (`html_route_inventory()` builds fresh per-call
       memos and fresh OpenAPI metadata on every call and discards them on return).

Both unbuilt (`web/dist` absent) and built (`mount_console` with a fictional
`web/dist` on disk) states are exercised identically; synthetic test routes
are inserted ahead of any `/{spa_path:path}` catch-all and restored verbatim.
"""
from __future__ import annotations

import argparse
import ast
import asyncio
import builtins
import collections
import concurrent.futures
import contextlib
import contextvars
import ctypes
import dataclasses
import datetime
import decimal
import dis
import enum
import functools
import gc
import importlib
import importlib.util
import inspect
import itertools
import logging
import marshal
import mimetypes
import operator
import os
import pathlib
import pickle
import pkgutil
import pydoc
import queue
import re
import reprlib
import runpy
import shutil
import string
import sys
import tempfile
import textwrap
import types
import typing
import unittest
import uuid
import weakref
import xml.parsers.expat as _xml_expat
from collections.abc import (
    AsyncGenerator,
    AsyncIterator,
    Coroutine,
    Generator,
    Iterator,
    Mapping,
    MappingView,
    Set as AbstractSet,
)
from contextlib import asynccontextmanager, contextmanager
from dataclasses import dataclass, field
import urllib.parse as _urllib_parse
from urllib.parse import unquote

try:
    import annotationlib as _annotationlib
except ImportError:
    _annotationlib = None

try:
    import typing_extensions as _typing_extensions
except ImportError:
    _typing_extensions = None

_TYPE_ALIAS_TYPES: tuple[type, ...] = tuple(
    dict.fromkeys(
        t
        for t in (
            getattr(typing, "TypeAliasType", None),
            getattr(_typing_extensions, "TypeAliasType", None) if _typing_extensions is not None else None,
        )
        if isinstance(t, type)
    )
)
_NEW_TYPE_TYPES: tuple[type, ...] = tuple(
    dict.fromkeys(
        t
        for t in (
            getattr(typing, "NewType", None),
            getattr(_typing_extensions, "NewType", None) if _typing_extensions is not None else None,
        )
        if isinstance(t, type)
    )
)
_TYPE_VAR_TYPES: tuple[type, ...] = tuple(
    dict.fromkeys(
        t
        for t in (
            getattr(typing, "TypeVar", None),
            getattr(typing, "ParamSpec", None),
            getattr(typing, "TypeVarTuple", None),
            getattr(_typing_extensions, "TypeVar", None) if _typing_extensions is not None else None,
            getattr(_typing_extensions, "ParamSpec", None) if _typing_extensions is not None else None,
            getattr(_typing_extensions, "TypeVarTuple", None) if _typing_extensions is not None else None,
        )
        if isinstance(t, type)
    )
)
_NO_DEFAULT_SENTINELS: tuple[object, ...] = tuple(
    s
    for s in (
        getattr(typing, "NoDefault", None),
        getattr(_typing_extensions, "NoDefault", None) if _typing_extensions is not None else None,
    )
    if s is not None
)


def _is_typeddict_cls(cls_obj: object) -> bool:
    return bool(
        typing.is_typeddict(cls_obj)
        or (_typing_extensions is not None and _typing_extensions.is_typeddict(cls_obj))
    )


def _typevar_targets(tv: object) -> tuple[object, ...]:
    """Return non-empty bound, constraints, and default (excluding None/NoDefault) of a `TypeVar`."""
    out: list[object] = []
    try:
        bound = getattr(tv, "__bound__", None)
    except Exception:  # noqa: BLE001 — lazy PEP 649 evaluator audited separately
        bound = None
    if bound is not None:
        out.append(bound)
    try:
        constraints = getattr(tv, "__constraints__", None) or ()
    except Exception:  # noqa: BLE001
        constraints = ()
    for c in constraints:
        if c is not None:
            out.append(c)
    try:
        default = getattr(tv, "__default__", None)
    except Exception:  # noqa: BLE001
        default = None
    if default is not None and not any(default is s for s in _NO_DEFAULT_SENTINELS):
        out.append(default)
    return tuple(out)


def _iter_type_param_evaluators(obj: object) -> Iterator[object]:
    """Yield PEP 649 lazy evaluator callables on `TypeVar`/`ParamSpec`/`TypeVarTuple`/`TypeAliasType`."""
    for attr_name in ("evaluate_bound", "evaluate_constraints", "evaluate_default", "evaluate_value"):
        ev = getattr(obj, attr_name, None)
        if ev is not None:
            yield ev


import fastapi.applications as _fastapi_applications
import fastapi.routing as _fastapi_routing
import starlette.routing as _starlette_routing
from fastapi import APIRouter, Depends, FastAPI, HTTPException
from fastapi._compat import ModelField as FastAPIModelField
from fastapi.datastructures import DefaultPlaceholder
from fastapi.dependencies.models import Dependant as FastAPIDependant
from fastapi.exception_handlers import (
    http_exception_handler,
    request_validation_exception_handler,
    websocket_request_validation_exception_handler,
)
from fastapi.middleware.asyncexitstack import AsyncExitStackMiddleware
from fastapi.params import Depends as DependsParam
from fastapi.responses import (
    FileResponse,
    HTMLResponse,
    JSONResponse,
    PlainTextResponse,
    RedirectResponse,
    Response,
    StreamingResponse,
)
from fastapi.routing import (
    APIRoute,
    RouteContext,
    _DefaultLifespan as FastAPIDefaultLifespan,
    _EffectiveRouteContext,
    _IncludedRouter,
    _merge_lifespan_context as _fastapi_merge_lifespan_context,
    iter_route_contexts,
)
import pydantic
import pydantic.dataclasses as _pydantic_dataclasses
from fastapi.staticfiles import StaticFiles
from fastapi.testclient import TestClient
from fastapi.utils import generate_unique_id as _fastapi_generate_unique_id
from starlette.applications import Starlette
from starlette.convertors import (
    FloatConvertor,
    IntegerConvertor,
    PathConvertor,
    StringConvertor,
    UUIDConvertor,
)
from starlette.datastructures import Headers, MutableHeaders, State
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.middleware import Middleware as StarletteMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.middleware.errors import ServerErrorMiddleware
from starlette.middleware.exceptions import ExceptionMiddleware
from starlette.routing import (
    BaseRoute,
    Host,
    Match,
    Mount,
    Route,
    Router,
    _DefaultLifespan as StarletteDefaultLifespan,
)

from packages.spine.api import app as api
from packages.spine.api.ask_door import DoorPolicy

# Exact enrolled HTML-capable routes on `packages.spine.api.app.app`:
# 10 server-rendered member routes plus `POST /api/reports` (which returns
# `HTMLResponse(receipt_door.refused_page(), status_code=404)` on
# `appeal.NotYours`, `packages/spine/api/app.py:995`).
ENROLLED_HTML_ROUTES: frozenset[tuple[str, str]] = frozenset({
    ("GET", "/ask"),
    ("POST", "/ask"),
    ("GET", "/ask/{token}"),
    ("POST", "/ask/report"),
    ("GET", "/r/{receipt}"),
    ("POST", "/r/{receipt}"),
    ("GET", "/n/{token}"),
    ("POST", "/n/{token}/{word}"),
    ("GET", "/stop-email/{token}"),
    ("POST", "/stop-email/{token}"),
    ("POST", "/api/reports"),
})

HTML_MEDIA_TYPES: frozenset[str] = frozenset({"text/html", "application/xhtml+xml"})
XHTML_NAMESPACE: str = "http://www.w3.org/1999/xhtml"
SVG_NAMESPACE: str = "http://www.w3.org/2000/svg"
MATHML_NAMESPACE: str = "http://www.w3.org/1998/Math/MathML"
XLINK_NAMESPACE: str = "http://www.w3.org/1999/xlink"
XML_MEDIA_TYPES: frozenset[str] = frozenset({"application/xml", "text/xml"})
_XML_NS_SEP: str = "\x1f"
_XML_FORBIDDEN_NAMESPACES: frozenset[str] = frozenset({
    XHTML_NAMESPACE,
    "http://www.w3.org/1999/xsl/transform",
    "http://www.mozilla.org/keymaster/gatekeeper/there.is.only.xul",
    "http://www.mozilla.org/xbl",
    "http://www.w3.org/2001/xml-events",
})
_XML_INTERACTIVE_LOCAL_NAMES: frozenset[str] = frozenset({
    "script",
    "style",
    "foreignobject",
    "iframe",
    "embed",
    "object",
    "portal",
    "video",
    "audio",
    "canvas",
    "maction",
    "handler",
    "listener",
    "set",
    "animate",
    "animatecolor",
    "animatemotion",
    "animatetransform",
    "discard",
})
_XML_INTERACTIVE_ATTR_NAMES: frozenset[str] = frozenset({
    "tabindex",
    "autofocus",
    "contenteditable",
    "role",
})
_XML_INTERACTIVE_HREF_NAMESPACES: frozenset[str] = frozenset({
    SVG_NAMESPACE.lower(),
    MATHML_NAMESPACE.lower(),
    XLINK_NAMESPACE.lower(),
})
_XML_FORBIDDEN_URI_SCHEMES: tuple[str, ...] = ("javascript:", "data:", "vbscript:")
_SAFE_XML_PUBLIC_IDS: frozenset[str] = frozenset({
    "-//w3c//dtd svg 1.0//en",
    "-//w3c//dtd svg 1.1//en",
    "-//w3c//dtd svg 1.1 basic//en",
    "-//w3c//dtd svg 1.1 tiny//en",
})
_SAFE_XML_SYSTEM_IDS: frozenset[str] = frozenset({
    "http://www.w3.org/tr/2001/rec-svg-20010904/dtd/svg10.dtd",
    "http://www.w3.org/graphics/svg/1.1/dtd/svg11.dtd",
    "http://www.w3.org/graphics/svg/1.1/dtd/svg11-basic.dtd",
    "http://www.w3.org/graphics/svg/1.1/dtd/svg11-tiny.dtd",
})
_XML_ASSET_SUFFIXES: frozenset[str] = frozenset({
    ".xml",
    ".svg",
    ".svgz",
    ".mml",
    ".mathml",
    ".xsl",
    ".xslt",
    ".rdf",
    ".rss",
    ".atom",
    ".xul",
})
MACHINE_PATH_PREFIXES: tuple[str, ...] = ("/api/", "/webhooks/")
MACHINE_EXACT_PATHS: frozenset[str] = frozenset({"/healthz"})
SPA_CATCHALL_PATH = "/{spa_path:path}"
ASSETS_MOUNT_PATH = "/assets"
ASSETS_MOUNT_NAME = "console-assets"
SPA_ROUTE_NAME = "console_spa"

ALLOWED_MIDDLEWARE_CLASSES: tuple[type, ...] = (DoorPolicy,)
_ALLOWED_STOCK_CONVERTOR_TYPES: tuple[type, ...] = (
    StringConvertor,
    PathConvertor,
    IntegerConvertor,
    FloatConvertor,
    UUIDConvertor,
)
_ALLOWED_SAFE_THIRD_PARTY_DECORATORS: tuple[object, ...] = tuple(
    obj for obj in (getattr(_pydantic_dataclasses, "dataclass", None),) if obj is not None
)
_PYDANTIC_GENERIC_SYNTH_ATTRS: frozenset[str] = frozenset({
    "__module__",
    "__doc__",
    "__annotations__",
    "__annotate_func__",
    "__annotations_cache__",
    "__parameters__",
    "__orig_bases__",
    "__class_vars__",
    "__private_attributes__",
    "__signature__",
    "__abstractmethods__",
    "_abc_impl",
    "__dict__",
    "__weakref__",
    "model_config",
    "model_fields",
    "model_computed_fields",
    "__fields__",
})

ALLOWED_EXCEPTION_HANDLER_OBJECTS: tuple[object, ...] = (
    http_exception_handler,
    request_validation_exception_handler,
    websocket_request_validation_exception_handler,
    api.validation_refused,
)
# Optional #1378 member browser error handlers, verified strictly by exact
# object identity (`is`) and registration key in `_is_allowed_exception_handler`.
_ALLOWED_BROWSER_HTTP_ERROR_HANDLER: object | None = getattr(api, "browser_http_error", None)
_ALLOWED_BROWSER_SERVER_ERROR_HANDLER: object | None = getattr(api, "browser_server_error", None)

ALLOWED_APP_OPENAPI_OBJECTS: tuple[object, ...] = (api._openapi,)


def _build_stock_fastapi_snapshots():
    stock_app = FastAPI()
    stock_sub = APIRouter()

    class _StockBodyModel(pydantic.BaseModel):
        value: int = 1

    @stock_sub.post("/_census_stock_probe", response_model=_StockBodyModel)
    def _stock_probe(payload: _StockBodyModel) -> _StockBodyModel:
        return payload

    stock_app.include_router(stock_sub)
    stock_api_route = next(r for r in stock_sub.routes if type(r) is APIRoute)
    stock_builtin_routes = [r for r in stock_app.routes if type(r) is Route]
    stock_sf = StaticFiles(check_dir=False)
    stock_mount = Mount("/_census_stock_mount", app=stock_sf)
    inc_route = next(r for r in stock_app.routes if type(r) is _IncludedRouter)
    inc_ctx_fields = frozenset(getattr(inc_route.include_context, "__dict__", {}).keys())
    eff_ctx = next(
        ctx._route_context
        for ctx in iter_route_contexts(stock_app.routes)
        if ctx._route_context is not None
    )
    builtin_codes: dict[str, types.CodeType] = {}
    for br in stock_builtin_routes:
        br_code = getattr(br.endpoint, "__code__", None)
        if isinstance(br_code, types.CodeType):
            builtin_codes[br.path] = br_code
    builtin_app_code = getattr(stock_builtin_routes[0].app, "__code__", None)
    req_resp_code = getattr(stock_api_route.app, "__code__", None)
    inner_handler_code: types.CodeType | None = None
    if req_resp_code is not None and getattr(stock_api_route.app, "__closure__", None):
        for var_name, cell in zip(req_resp_code.co_freevars, stock_api_route.app.__closure__):
            if var_name in {"f", "func"}:
                inner_handler_code = getattr(cell.cell_contents, "__code__", None)
                break
    merged_ls = _fastapi_merge_lifespan_context(stock_app.router.lifespan_context, APIRouter().lifespan_context)
    merged_ls_wrapped = getattr(merged_ls, "__wrapped__", merged_ls)
    merged_ls_code = getattr(merged_ls_wrapped, "__code__", None)
    spa_code = next(
        (
            c
            for c in api.mount_console.__code__.co_consts
            if isinstance(c, types.CodeType) and c.co_name == SPA_ROUTE_NAME
        ),
        None,
    )
    stock_mw_stack = stock_app.build_middleware_stack()
    mw_fields_by_type: dict[type, frozenset[str]] = {}
    mw_cur: object = stock_mw_stack
    while mw_cur is not None and mw_cur is not stock_app.router:
        mw_fields_by_type[type(mw_cur)] = frozenset(getattr(mw_cur, "__dict__", {}).keys())
        mw_cur = getattr(mw_cur, "app", None)
    for allowed_mw_cls in ALLOWED_MIDDLEWARE_CLASSES:
        try:
            mw_inst = allowed_mw_cls(stock_app.router)
            mw_fields_by_type[allowed_mw_cls] = frozenset(getattr(mw_inst, "__dict__", {}).keys())
        except Exception:  # noqa: BLE001
            mw_fields_by_type[allowed_mw_cls] = frozenset({"app"})
    mf_fields: set[str] = set()
    for mf_sample in (stock_api_route.body_field, stock_api_route.response_field):
        if mf_sample is not None:
            mf_fields.update(getattr(mf_sample, "__dict__", {}).keys())
    ta_fields: set[str] = set(getattr(pydantic.TypeAdapter(int), "__dict__", {}).keys())
    for mf_sample in (stock_api_route.body_field, stock_api_route.response_field):
        if mf_sample is not None:
            ta_sample = getattr(mf_sample, "_type_adapter", None)
            if ta_sample is not None:
                ta_fields.update(getattr(ta_sample, "__dict__", {}).keys())
    return (
        frozenset(stock_app.__dict__.keys()),
        frozenset(stock_app.router.__dict__.keys()),
        frozenset(inc_route.__dict__.keys()),
        inc_ctx_fields,
        frozenset(eff_ctx.__dict__.keys()),
        frozenset(stock_api_route.__dict__.keys()),
        frozenset(stock_builtin_routes[0].__dict__.keys()),
        frozenset(stock_mount.__dict__.keys()),
        frozenset(stock_sf.__dict__.keys()),
        frozenset(mf_fields),
        frozenset(ta_fields),
        frozenset(StarletteMiddleware(ServerErrorMiddleware).__dict__.keys()),
        frozenset(stock_app.router.lifespan_context.__dict__.keys())
        | frozenset(Router().lifespan_context.__dict__.keys()),
        mw_fields_by_type,
        builtin_codes,
        builtin_app_code if isinstance(builtin_app_code, types.CodeType) else None,
        req_resp_code if isinstance(req_resp_code, types.CodeType) else None,
        inner_handler_code if isinstance(inner_handler_code, types.CodeType) else None,
        merged_ls_code if isinstance(merged_ls_code, types.CodeType) else None,
        spa_code,
    )


(
    _STOCK_FASTAPI_FIELDS,
    _STOCK_API_ROUTER_FIELDS,
    _STOCK_INCLUDED_ROUTER_FIELDS,
    _STOCK_ROUTER_INCLUDE_CONTEXT_FIELDS,
    _STOCK_EFFECTIVE_ROUTE_CONTEXT_FIELDS,
    _STOCK_API_ROUTE_FIELDS,
    _STOCK_ROUTE_FIELDS,
    _STOCK_MOUNT_FIELDS,
    _STOCK_STATIC_FILES_FIELDS,
    _STOCK_MODEL_FIELD_FIELDS,
    _STOCK_TYPE_ADAPTER_FIELDS,
    _STOCK_STARLETTE_MIDDLEWARE_FIELDS,
    _STOCK_DEFAULT_LIFESPAN_FIELDS,
    _STOCK_MIDDLEWARE_LAYER_FIELDS,
    _STOCK_BUILTIN_ROUTE_CODES,
    _STOCK_BUILTIN_ROUTE_APP_CODE,
    _STOCK_REQUEST_RESPONSE_CODE,
    _STOCK_GET_REQUEST_HANDLER_CODE,
    _STOCK_MERGED_LIFESPAN_CODE,
    _CONSOLE_SPA_CODE,
) = _build_stock_fastapi_snapshots()

_STOCK_LOGGER_FIELDS: frozenset[str] = frozenset({
    "filters",
    "name",
    "level",
    "parent",
    "propagate",
    "handlers",
    "disabled",
    "_cache",
    "manager",
})
_STOCK_LOGGER_DICT_KEYS: frozenset[str] = frozenset(f"dict:{k}" for k in _STOCK_LOGGER_FIELDS)
_CTYPES_CDATA_TYPES: tuple[type, ...] = tuple(
    dict.fromkeys(
        base
        for base in ctypes.py_object.__mro__
        if base.__name__ == "_CData"
    )
)
_LRU_CACHE_WRAPPER_TYPE: type = type(functools.lru_cache(maxsize=1)(lambda: None))
_ALLOWED_STDLIB_LRU_CACHE_IDS: frozenset[int] = frozenset(
    id(obj)
    for obj in (
        getattr(_urllib_parse, "urlsplit", None),
        getattr(_urllib_parse, "urlparse", None),
        getattr(_urllib_parse, "_byte_quoter_factory", None),
    )
    if isinstance(obj, _LRU_CACHE_WRAPPER_TYPE)
)
_PYDANTIC_TYPE_ADAPTER_TYPE: type = pydantic.TypeAdapter

_FORBIDDEN_REFLECTIVE_MODULE_PREFIXES: tuple[str, ...] = (
    "importlib",
    "runpy",
    "pydoc",
    "pkgutil",
    "pickle",
    "_pickle",
    "marshal",
    "gc",
    "ctypes",
    "_ctypes",
    "inspect",
    "code",
    "pdb",
    "bdb",
)
_FORBIDDEN_WRAPPER_DUNDER_NAMES: frozenset[str] = frozenset({
    "__getattribute__",
    "__setattr__",
    "__delattr__",
    "__getstate__",
    "__setstate__",
    "__reduce__",
    "__reduce_ex__",
    "__new__",
    "__init__",
    "__init_subclass__",
    "__setitem__",
    "__delitem__",
    "__ior__",
    "__iadd__",
    "__subclasses__",
})
_RESPONSE_HEADER_MUTATOR_ATTRS: frozenset[str] = frozenset({
    "init_headers",
    "__init__",
    "headers",
    "raw",
    "render",
    "__setitem__",
    "__delitem__",
    "append",
    "setdefault",
    "update",
    "add_vary_header",
    "mutablecopy",
    "__call__",
})


def _build_forbidden_response_header_accessor_ids() -> frozenset[int]:
    ids: set[int] = set()
    for cls in (
        Response,
        JSONResponse,
        HTMLResponse,
        PlainTextResponse,
        StreamingResponse,
        FileResponse,
        RedirectResponse,
        StarletteHTTPException,
        HTTPException,
        Headers,
        MutableHeaders,
    ):
        for attr_name, val in cls.__dict__.items():
            if attr_name not in _RESPONSE_HEADER_MUTATOR_ATTRS:
                continue
            ids.add(id(val))
            if isinstance(val, property):
                for acc in (val.fget, val.fset, val.fdel):
                    if acc is not None:
                        ids.add(id(acc))
    return frozenset(ids)


_FORBIDDEN_RESPONSE_HEADER_ACCESSOR_IDS: frozenset[int] = _build_forbidden_response_header_accessor_ids()
_SAFE_ANNOTATE_CALLABLE_MODULES: tuple[str, ...] = (
    "fastapi.param_functions",
    "fastapi.params",
    "pydantic.fields",
    "pydantic.functional_validators",
    "pydantic.functional_serializers",
    "pydantic.types",
    "annotated_types",
    "warnings",
    "typing_extensions",
)


_FORBIDDEN_REFLECTIVE_MODULE_EXACT: frozenset[str] = frozenset(_FORBIDDEN_REFLECTIVE_MODULE_PREFIXES)
_FORBIDDEN_REFLECTIVE_MODULE_DOT_PREFIXES: tuple[str, ...] = tuple(
    p + "." for p in _FORBIDDEN_REFLECTIVE_MODULE_PREFIXES
)
_FORBIDDEN_REFLECTIVE_TOP_MODULES: frozenset[str] = frozenset(
    p.split(".", 1)[0] for p in _FORBIDDEN_REFLECTIVE_MODULE_PREFIXES
)
_SAFE_ANNOTATE_CALLABLE_EXACT: frozenset[str] = frozenset(_SAFE_ANNOTATE_CALLABLE_MODULES)
_SAFE_ANNOTATE_CALLABLE_DOT_PREFIXES: tuple[str, ...] = tuple(
    p + "." for p in _SAFE_ANNOTATE_CALLABLE_MODULES
)


def _is_forbidden_reflective_module_name(mod_name: str | None) -> bool:
    if not isinstance(mod_name, str) or not mod_name:
        return False
    if mod_name in _FORBIDDEN_REFLECTIVE_MODULE_EXACT:
        return True
    dot = mod_name.find(".")
    if dot == -1 or mod_name[:dot] not in _FORBIDDEN_REFLECTIVE_TOP_MODULES:
        return False
    return mod_name.startswith(_FORBIDDEN_REFLECTIVE_MODULE_DOT_PREFIXES)


def _is_forbidden_method_or_wrapper(
    obj: object,
    *,
    allow_setattr_descriptor: bool = False,
    allow_super_init: bool = False,
) -> bool:
    if not isinstance(
        obj,
        (
            types.MethodWrapperType,
            types.BuiltinMethodType,
            types.WrapperDescriptorType,
            types.MethodDescriptorType,
        ),
    ):
        return False
    name = getattr(obj, "__name__", None)
    if name not in _FORBIDDEN_WRAPPER_DUNDER_NAMES:
        return False
    if allow_setattr_descriptor and obj is object.__setattr__:
        return False
    if allow_super_init and name == "__init__":
        return False
    return True


def _is_forbidden_response_or_header_accessor(obj: object) -> bool:
    if id(obj) in _FORBIDDEN_RESPONSE_HEADER_ACCESSOR_IDS:
        return True
    if isinstance(obj, (types.MethodType, types.MethodWrapperType, types.BuiltinMethodType)):
        bound_self = getattr(obj, "__self__", None)
        if isinstance(bound_self, (Response, StarletteHTTPException, Headers, MutableHeaders)):
            return True
        if isinstance(bound_self, property) and id(bound_self) in _FORBIDDEN_RESPONSE_HEADER_ACCESSOR_IDS:
            return True
        bound_func = getattr(obj, "__func__", None)
        if bound_func is not None and id(bound_func) in _FORBIDDEN_RESPONSE_HEADER_ACCESSOR_IDS:
            return True
    return False


def _is_safe_annotate_call_target(callee: object) -> bool:
    if callee is _MISSING or callee is None:
        return False
    if _is_forbidden_reflective_object(callee):
        return False
    mod = getattr(callee, "__module__", None) or ""
    return mod in _SAFE_ANNOTATE_CALLABLE_EXACT or mod.startswith(_SAFE_ANNOTATE_CALLABLE_DOT_PREFIXES)

_FORBIDDEN_REFLECTIVE_BUILTINS: frozenset[str] = frozenset({
    "eval",
    "exec",
    "compile",
    "globals",
    "locals",
    "__import__",
    "__builtins__",
    "vars",
    "setattr",
    "delattr",
    "breakpoint",
})
_FORBIDDEN_REFLECTIVE_CALLABLES: frozenset[object] = frozenset(
    obj
    for obj in (
        eval,
        exec,
        compile,
        globals,
        locals,
        __import__,
        vars,
        setattr,
        delattr,
        breakpoint,
        importlib.import_module,
        importlib.util.spec_from_file_location,
        importlib.util.module_from_spec,
        pkgutil.resolve_name,
        pydoc.locate,
        getattr(pydoc, "safeimport", None),
        getattr(pydoc, "resolve", None),
        runpy.run_module,
        runpy.run_path,
        getattr(operator, "call", None),
        pickle.loads,
        pickle.load,
        pickle.Unpickler,
        pickle.Unpickler.load,
        marshal.loads,
        marshal.load,
        string.Formatter,
        string.Formatter.get_field,
        string.Formatter.get_value,
        gc.get_referents,
        gc.get_objects,
        gc.get_referrers,
        inspect.currentframe,
        inspect.stack,
        inspect.trace,
        inspect.getmembers,
        getattr(inspect, "getmembers_static", None),
        inspect.getattr_static,
        getattr(inspect, "classify_class_attrs", None),
        getattr(sys, "_getframe", None),
        getattr(sys, "_current_frames", None),
        types.FunctionType,
        types.CodeType,
        object.__getattribute__,
        object.__delattr__,
        object.__getstate__,
        object.__reduce__,
        object.__reduce_ex__,
    )
    if obj is not None
)
_FORBIDDEN_REFLECTIVE_CALLABLE_IDS: frozenset[int] = frozenset(
    id(obj) for obj in _FORBIDDEN_REFLECTIVE_CALLABLES
)
_INDIRECTION_FORBIDDEN_CALLABLE_IDS: frozenset[int] = frozenset(
    id(obj)
    for obj in (
        getattr,
        type,
        operator.attrgetter,
        operator.methodcaller,
        operator.setitem,
        operator.delitem,
        object.__setattr__,
    )
)


_PASSIVE_INSPECT_TYPES: tuple[type, ...] = (
    inspect.Signature,
    inspect.Parameter,
    type(inspect.Parameter.POSITIONAL_OR_KEYWORD),
)
_PASSIVE_INSPECT_TYPE_IDS: frozenset[int] = frozenset(
    id(t) for t in (*_PASSIVE_INSPECT_TYPES, inspect.Parameter.empty)
)


def _is_forbidden_reflective_object(
    obj: object,
    *,
    allow_setattr_descriptor: bool = False,
    allow_super_init: bool = False,
    memos: _CensusMemos | None = None,
) -> bool:
    if obj is None or obj is _LOCAL_SHADOW_SENTINEL:
        return False
    obj_type = type(obj)
    if obj_type in _EXACT_INERT_PRIMITIVE_TYPES or obj_type in _EXACT_BASIC_SEQ_TYPES:
        return False
    if obj_type is dict:
        return obj is sys.modules or obj is builtins.__dict__
    if obj_type is type or isinstance(obj, type):
        oid = id(obj)
        if oid in _FORBIDDEN_REFLECTIVE_CALLABLE_IDS:
            return True
        if oid in _PASSIVE_INSPECT_TYPE_IDS:
            return False
        return _is_forbidden_reflective_module_name(getattr(obj, "__module__", None))
    if obj_type is types.FunctionType:
        oid = id(obj)
        return (
            oid in _FORBIDDEN_REFLECTIVE_CALLABLE_IDS
            or oid in _FORBIDDEN_RESPONSE_HEADER_ACCESSOR_IDS
            or _is_forbidden_reflective_module_name(obj.__module__)
        )
    if obj_type is re.Pattern or obj_type is _PYDANTIC_UNDEFINED_TYPE:
        return False
    if memos is not None:
        fk = (id(obj), allow_setattr_descriptor, allow_super_init)
        cached = memos.forbidden_obj_memo.get(fk)
        if cached is not None:
            return cached
    res = _is_forbidden_reflective_object_slow(
        obj,
        obj_type,
        allow_setattr_descriptor=allow_setattr_descriptor,
        allow_super_init=allow_super_init,
    )
    if memos is not None:
        memos.forbidden_obj_memo[fk] = res
        memos._pinned.append(obj)
    return res


def _is_forbidden_reflective_object_slow(
    obj: object,
    obj_type: type,
    *,
    allow_setattr_descriptor: bool = False,
    allow_super_init: bool = False,
) -> bool:
    if (
        obj is sys.modules
        or obj is builtins
        or obj is builtins.__dict__
        or id(obj) in _FORBIDDEN_REFLECTIVE_CALLABLE_IDS
        or isinstance(obj, (string.Formatter, pickle.Unpickler))
    ):
        return True
    if _CTYPES_CDATA_TYPES and isinstance(obj, _CTYPES_CDATA_TYPES):
        return True
    if (
        obj is inspect.Parameter.empty
        or id(obj) in _PASSIVE_INSPECT_TYPE_IDS
        or (not isinstance(obj, type) and isinstance(obj, _PASSIVE_INSPECT_TYPES))
    ):
        return False
    if isinstance(obj, types.ModuleType) and _is_forbidden_reflective_module_name(getattr(obj, "__name__", None)):
        return True
    if _is_forbidden_reflective_module_name(getattr(obj, "__module__", None)):
        return True
    if not isinstance(obj, type) and _is_forbidden_reflective_module_name(getattr(obj_type, "__module__", None)):
        return True
    if _is_forbidden_method_or_wrapper(
        obj,
        allow_setattr_descriptor=allow_setattr_descriptor,
        allow_super_init=allow_super_init,
    ):
        return True
    if _is_forbidden_response_or_header_accessor(obj):
        return True
    return False
_LOCAL_SHADOW_SENTINEL = object()
_FORBIDDEN_REFLECTIVE_ATTRS: frozenset[str] = frozenset({
    "__getattribute__",
    "__getstate__",
    "__reduce__",
    "__reduce_ex__",
    "__base__",
    "__bases__",
    "__mro__",
    "__subclasses__",
    "__globals__",
    "__code__",
    "__closure__",
    "__builtins__",
    "__dict__",
    "__new__",
    "__delattr__",
})
_ALLOWED_DATACLASS_SYNTH_NAMES: frozenset[str] = frozenset({
    "__init__",
    "__repr__",
    "__eq__",
    "__ne__",
    "__lt__",
    "__le__",
    "__gt__",
    "__ge__",
    "__hash__",
    "__setattr__",
    "__delattr__",
    "__replace__",
})
_ALLOWED_DATACLASS_CODE_NAMES: frozenset[str] = frozenset({
    "__class__",
    "__qualname__",
    "__setattr__",
    "__delattr__",
    "__post_init__",
    "NotImplemented",
    "hash",
    "type",
    "super",
    "object",
    "repr",
    "join",
    "format",
    "isinstance",
    "ValueError",
    "TypeError",
    "AttributeError",
    "FrozenInstanceError",
    "MISSING",
    "_HAS_DEFAULT_FACTORY",
    "_replace",
})
_ALLOWED_DATACLASS_GLOBALS_BY_DUNDER: dict[str, frozenset[str]] = {
    "__init__": frozenset(),
    "__repr__": frozenset(),
    "__eq__": frozenset({"NotImplemented"}),
    "__ne__": frozenset({"NotImplemented"}),
    "__lt__": frozenset({"NotImplemented"}),
    "__le__": frozenset({"NotImplemented"}),
    "__gt__": frozenset({"NotImplemented"}),
    "__ge__": frozenset({"NotImplemented"}),
    "__hash__": frozenset({"hash"}),
    "__setattr__": frozenset({"type", "super"}),
    "__delattr__": frozenset({"type", "super"}),
    "__replace__": frozenset(),
}
_FORBIDDEN_SYNTH_OPCODES: frozenset[str] = frozenset({
    "IMPORT_NAME",
    "IMPORT_FROM",
    "LOAD_NAME",
    "LOAD_FROM_DICT_OR_GLOBALS",
    "LOAD_FROM_DICT_OR_DEREF",
    "STORE_GLOBAL",
    "DELETE_GLOBAL",
    "STORE_NAME",
    "DELETE_NAME",
    "BINARY_SUBSCR",
})
_REFLECTIVE_SYNTH_DUNDERS: frozenset[str] = frozenset({
    "__globals__",
    "__builtins__",
    "__import__",
    "__code__",
    "__closure__",
    "__dict__",
    "__subclasses__",
    "__mro__",
    "__bases__",
    "__base__",
    "__getattribute__",
    "__reduce__",
    "__reduce_ex__",
    "__getstate__",
    "__new__",
})
_ALLOWED_DATACLASS_FREEVAR_NAMES: frozenset[str] = frozenset({
    "__dataclass_builtins_object__",
    "__dataclass_HAS_DEFAULT_FACTORY__",
    "__dataclass_MISSING__",
    "FrozenInstanceError",
    "__class__",
    "MISSING",
    "_HAS_DEFAULT_FACTORY",
    "HAS_DEFAULT_FACTORY",
    "__dataclass_type_cls__",
    "cls",
})
_STOCK_RECURSIVE_REPR_WRAPPERS: tuple[tuple[types.CodeType, dict[str, object]], ...] = tuple(
    pair
    for pair in (
        (reprlib.recursive_repr()(lambda self: "").__code__, reprlib.__dict__),
        (
            (dataclasses._recursive_repr(lambda self: "").__code__, dataclasses.__dict__)
            if hasattr(dataclasses, "_recursive_repr")
            else None
        ),
    )
    if pair is not None
)
_EXACT_INERT_PRIMITIVE_TYPES: frozenset[type] = frozenset({
    type(None),
    bool,
    int,
    float,
    str,
    bytes,
})
_EXACT_BASIC_SEQ_TYPES: frozenset[type] = frozenset({
    list,
    tuple,
    set,
    frozenset,
})
_PYDANTIC_UNDEFINED_TYPE: type | None = (
    type(getattr(pydantic.fields, "PydanticUndefined", None))
    if getattr(pydantic.fields, "PydanticUndefined", None) is not None
    else None
)
_EXACT_LEAF_TYPES: frozenset[type] = frozenset(
    t
    for t in (
        re.Pattern,
        types.GetSetDescriptorType,
        types.MemberDescriptorType,
        types.WrapperDescriptorType,
        types.MethodDescriptorType,
        _PYDANTIC_UNDEFINED_TYPE,
    )
    if t is not None
)
_SAFE_STATE_PRIMITIVE_TYPES: frozenset[type] = frozenset({
    *_EXACT_INERT_PRIMITIVE_TYPES,
    pathlib.PurePath,
    pathlib.PurePosixPath,
    pathlib.PureWindowsPath,
    pathlib.Path,
    pathlib.PosixPath,
    pathlib.WindowsPath,
    re.Pattern,
})
_ASYNCIO_FUTURE_TYPES: tuple[type, ...] = tuple(
    dict.fromkeys(
        t
        for t in (
            asyncio.Future,
            getattr(getattr(asyncio, "futures", None), "_PyFuture", None),
        )
        if isinstance(t, type)
    )
)
_SAFE_STATE_CONTAINER_TYPES: frozenset[type] = frozenset({
    dict,
    list,
    tuple,
    set,
    frozenset,
    collections.deque,
})
_OPAQUE_HOLDER_FORBIDDEN = object()
_HTTP_TOKEN_RE = re.compile(r"^[!#$%&'*+\-.^_`|~0-9a-zA-Z]+$")
_VALID_MIME_ESSENCE_RE = re.compile(r"^[!#$%&'*+\-.^_`|~0-9a-zA-Z]+/[!#$%&'*+\-.^_`|~0-9a-zA-Z]+$")

FIXTURE_SPA_INDEX = (
    "<!doctype html><html lang='en'><head><title>Fictional Console Shell</title></head>"
    "<body><main><h1>Fictional Console Shell</h1><div id='root'></div></main></body></html>"
)


class _FictionalXhtmlResponse(Response):
    media_type = "application/xhtml+xml"


_FictionalXhtmlAlias = typing.TypeAliasType("_FictionalXhtmlAlias", _FictionalXhtmlResponse)


class _UnsafeXmlDetected(Exception):
    """Sentinel raised inside expat callbacks to abort immediately on XHTML or unsafe XML constructs."""


def _extract_valid_mime_essence(media_type: object) -> str | None:
    """Return normalized `type/subtype` essence if `media_type` is an exact `str` without RFC 9110 CTLs."""
    if type(media_type) is not str or any((ord(ch) < 0x20 and ch != "\t") or ord(ch) == 0x7F for ch in media_type):
        return None
    essence = media_type.split(";", 1)[0].strip(" \t").lower()
    if not _VALID_MIME_ESSENCE_RE.fullmatch(essence):
        return None
    return essence


def _is_xml_media(media_type: object) -> bool:
    """Return True for RFC 7303 / WHATWG XML MIME types (`application/xml`, `text/xml`, `*/*+xml`)."""
    essence = _extract_valid_mime_essence(media_type)
    if essence is None:
        return False
    if essence in XML_MEDIA_TYPES:
        return True
    _top, subtype = essence.split("/", 1)
    return subtype.endswith("+xml")


def _extract_charset_from_media_type(media_type: str) -> tuple[bool, str | None]:
    """Parse RFC 9110 media-type parameters and return `(ok, normalized_charset)`.

    Fails closed (`(False, None)`) on malformed parameters, unterminated quotes, empty or duplicate `charset`.
    """
    if ";" not in media_type:
        return (True, None)
    params = media_type.split(";", 1)[1]
    n = len(params)
    i = 0
    charset: str | None = None
    while i < n:
        while i < n and params[i] in " \t":
            i += 1
        if i >= n:
            break
        if params[i] == ";":
            i += 1
            continue
        eq = params.find("=", i)
        semi = params.find(";", i)
        if eq == -1 or (semi != -1 and semi < eq):
            return (False, None)
        param_name = params[i:eq].strip(" \t")
        if not _HTTP_TOKEN_RE.fullmatch(param_name):
            return (False, None)
        i = eq + 1
        while i < n and params[i] in " \t":
            i += 1
        if i >= n:
            return (False, None)
        if params[i] == '"':
            i += 1
            chars: list[str] = []
            closed = False
            while i < n:
                ch = params[i]
                if ch == "\\":
                    i += 1
                    if i >= n:
                        return (False, None)
                    chars.append(params[i])
                    i += 1
                elif ch == '"':
                    closed = True
                    i += 1
                    break
                else:
                    chars.append(ch)
                    i += 1
            if not closed:
                return (False, None)
            param_val = "".join(chars)
            while i < n and params[i] in " \t":
                i += 1
            if i < n:
                if params[i] != ";":
                    return (False, None)
                i += 1
        else:
            next_semi = params.find(";", i)
            if next_semi == -1:
                raw_val = params[i:]
                i = n
            else:
                raw_val = params[i:next_semi]
                i = next_semi + 1
            param_val = raw_val.strip(" \t")
            if not _HTTP_TOKEN_RE.fullmatch(param_val):
                return (False, None)
        if param_name.lower() == "charset":
            norm_cs = param_val.strip().lower()
            if not norm_cs or charset is not None:
                return (False, None)
            charset = norm_cs
    return (True, charset)


def _xml_body_may_contain_xhtml(body: object, *, media_type: str | None = None) -> bool:
    """Parse XML with namespace awareness and fail closed on XHTML namespace, XSLT PI, unsafe DTD, or malformed XML."""
    if type(body) not in (str, bytes):
        return True
    charset: str | None = None
    if media_type is not None:
        if type(media_type) is not str:
            return True
        ok_cs, charset = _extract_charset_from_media_type(media_type)
        if not ok_cs:
            return True
    try:
        raw = body.encode("utf-8") if type(body) is str else body
    except UnicodeEncodeError:
        return True
    if not raw:
        return True

    saw_element = False

    def _is_forbidden_xml_ns(ns: str | None) -> bool:
        return isinstance(ns, str) and ns.strip().lower() in _XML_FORBIDDEN_NAMESPACES

    def _on_namespace(_prefix: str | None, uri: str | None) -> None:
        if _is_forbidden_xml_ns(uri):
            raise _UnsafeXmlDetected("forbidden-xml-namespace")

    def _on_element(name: str, attrs: dict[str, str]) -> None:
        nonlocal saw_element
        saw_element = True
        if _XML_NS_SEP in name:
            ns, local = name.split(_XML_NS_SEP, 1)
        else:
            ns, local = "", name
        ns_norm = ns.strip().lower()
        local_norm = local.strip().lower()
        if ns_norm in _XML_FORBIDDEN_NAMESPACES:
            raise _UnsafeXmlDetected("forbidden-xml-element")
        if local_norm in _XML_INTERACTIVE_LOCAL_NAMES:
            raise _UnsafeXmlDetected(f"interactive-element:{local_norm}")
        if ns_norm == SVG_NAMESPACE.lower() and local_norm == "a":
            raise _UnsafeXmlDetected("svg-anchor")
        for attr_name, attr_val in attrs.items():
            if _XML_NS_SEP in attr_name:
                attr_ns, attr_local = attr_name.split(_XML_NS_SEP, 1)
            else:
                attr_ns, attr_local = "", attr_name
            attr_ns_norm = attr_ns.strip().lower()
            attr_local_norm = attr_local.strip().lower()
            if attr_ns_norm in _XML_FORBIDDEN_NAMESPACES:
                raise _UnsafeXmlDetected("forbidden-xml-attribute")
            if attr_local_norm.startswith("on") or attr_local_norm in _XML_INTERACTIVE_ATTR_NAMES:
                raise _UnsafeXmlDetected(f"interactive-attr:{attr_local_norm}")
            if attr_ns_norm == XLINK_NAMESPACE.lower() and attr_local_norm in {"href", "type"}:
                raise _UnsafeXmlDetected(f"xlink-attr:{attr_local_norm}")
            if attr_local_norm == "href" and ns_norm in _XML_INTERACTIVE_HREF_NAMESPACES:
                raise _UnsafeXmlDetected("interactive-href")
            if isinstance(attr_val, str):
                cleaned_val = "".join(ch for ch in attr_val if ord(ch) > 0x20 and ord(ch) != 0x7F).lower()
                if cleaned_val.startswith(_XML_FORBIDDEN_URI_SCHEMES):
                    raise _UnsafeXmlDetected("forbidden-uri-scheme")

    def _on_pi(target: str, _data: str) -> None:
        if target.strip().lower() == "xml-stylesheet":
            raise _UnsafeXmlDetected("xml-stylesheet")

    def _on_doctype(
        doctype_name: str,
        system_id: str | None,
        public_id: str | None,
        has_internal_subset: int,
    ) -> None:
        if has_internal_subset:
            raise _UnsafeXmlDetected("internal-dtd-subset")
        dt_norm = (doctype_name or "").strip().lower()
        if "html" in dt_norm:
            raise _UnsafeXmlDetected("html-doctype")
        if public_id is not None or system_id is not None:
            pub_ok = public_id is None or public_id.strip().lower() in _SAFE_XML_PUBLIC_IDS
            sys_ok = system_id is None or system_id.strip().lower() in _SAFE_XML_SYSTEM_IDS
            if not (pub_ok and sys_ok) or dt_norm != "svg":
                raise _UnsafeXmlDetected("unallowlisted-external-dtd")

    def _on_forbidden_dtd(*_args: object) -> None:
        raise _UnsafeXmlDetected("dtd-declaration")

    try:
        parser = _xml_expat.ParserCreate(encoding=charset, namespace_separator=_XML_NS_SEP)
        parser.StartNamespaceDeclHandler = _on_namespace
        parser.StartElementHandler = _on_element
        parser.ProcessingInstructionHandler = _on_pi
        parser.StartDoctypeDeclHandler = _on_doctype
        parser.EntityDeclHandler = _on_forbidden_dtd
        parser.UnparsedEntityDeclHandler = _on_forbidden_dtd
        parser.AttlistDeclHandler = _on_forbidden_dtd
        parser.ExternalEntityRefHandler = _on_forbidden_dtd
        parser.Parse(raw, True)
    except (_UnsafeXmlDetected, _xml_expat.ExpatError, ValueError, LookupError, UnicodeError):
        return True
    return not saw_element


def is_html(media_type: str | None, body: str | bytes | None = None) -> bool:
    if not media_type:
        return False
    essence = media_type.split(";", 1)[0].strip(" \t").lower()
    if essence in HTML_MEDIA_TYPES:
        return True
    if body is not None and _is_xml_media(media_type):
        return _xml_body_may_contain_xhtml(body, media_type=media_type)
    return False


def _is_broad_or_html_media(media_type: str | None) -> bool:
    if not media_type:
        return False
    essence = media_type.split(";", 1)[0].strip(" \t").lower()
    return (
        essence in HTML_MEDIA_TYPES
        or essence.startswith("text/")
        or essence == "*/*"
        or essence.endswith("/*")
        or _is_xml_media(media_type)
    )


def _is_unsafe_or_empty_media(media_type: str | None) -> bool:
    """Fail closed when `media_type` is empty, not exact `str`, contains RFC 9110 forbidden CTLs, lacks a valid RFC 9110/WHATWG HTTP-token `type/subtype` essence before `;`, or is broad/HTML/XML."""
    if _extract_valid_mime_essence(media_type) is None:
        return True
    return _is_broad_or_html_media(media_type)


def _is_unsafe_media_for_content(
    media_type: object,
    *,
    has_static_body: bool = False,
    static_body: object = None,
) -> bool:
    """Fail closed on invalid/HTML/broad media, inspecting static XML bodies for XHTML namespaces."""
    if not _is_unsafe_or_empty_media(media_type):
        return False
    essence = _extract_valid_mime_essence(media_type)
    if essence is None or essence in HTML_MEDIA_TYPES or essence.startswith("text/"):
        return True
    if _is_xml_media(media_type):
        if not has_static_body:
            return True
        return _xml_body_may_contain_xhtml(static_body, media_type=media_type)
    return True


def _callable_ident(obj: object) -> tuple[str | None, str | None]:
    return (getattr(obj, "__module__", None), getattr(obj, "__qualname__", None))


def _schema_objects(schema: dict, node: object) -> Iterator[dict]:
    """Follow local `#/` JSON pointers within the already-built OpenAPI schema."""
    seen: set[str] = set()
    while isinstance(node, dict):
        yield node
        ref = node.get("$ref")
        if not isinstance(ref, str) or not ref.startswith("#/") or ref in seen:
            return
        seen.add(ref)
        target: object = schema
        for part in unquote(ref[2:]).split("/"):
            if not isinstance(target, dict):
                return
            target = target.get(part.replace("~1", "/").replace("~0", "~"))
        node = target


def _content_has_html_or_broad(content: object) -> bool:
    return isinstance(content, dict) and any(_is_unsafe_or_empty_media(mt) for mt in content)


def _schema_declares_html(schema: dict, path: str | None, method: str) -> bool:
    path_item = (schema.get("paths") or {}).get(path)
    for item in _schema_objects(schema, path_item):
        operation = item.get(method.lower())
        if not isinstance(operation, dict):
            continue
        for response in (operation.get("responses") or {}).values():
            for resolved in _schema_objects(schema, response):
                if _content_has_html_or_broad(resolved.get("content")):
                    return True
    return False


_ALLOWED_BUILTIN_RESPONSE_CLASSES: frozenset[type[Response]] = frozenset({
    Response,
    JSONResponse,
    RedirectResponse,
    StreamingResponse,
    FileResponse,
})

_UNPINNED_RESPONSE_VALUE_CLASSES: frozenset[type[Response]] = frozenset({
    Response,
    StreamingResponse,
    FileResponse,
})

_ALLOWED_BUILTIN_HTTP_EXCEPTION_CLASSES: frozenset[type[StarletteHTTPException]] = frozenset({
    HTTPException,
    StarletteHTTPException,
})


def _runtime_instance_implies_html(obj: object) -> bool:
    """Return True if a pre-constructed runtime Response or HTTPException instance can emit HTML/broad media."""
    if isinstance(obj, Response):
        if type(obj) not in _ALLOWED_BUILTIN_RESPONSE_CLASSES:
            return True
        media_type = getattr(obj, "media_type", None)
        obj_body = getattr(obj, "body", None) if type(obj) is Response else None
        has_static_body = type(obj) is Response and type(obj_body) in (bytes, str)
        if media_type is not None and _is_unsafe_media_for_content(
            media_type, has_static_body=has_static_body, static_body=obj_body
        ):
            return True
        if type(obj) is FileResponse and _is_unsafe_or_empty_media(media_type):
            return True
        if type(obj) in (Response, StreamingResponse) and _is_unsafe_media_for_content(
            media_type, has_static_body=has_static_body, static_body=obj_body
        ):
            if type(obj) is StreamingResponse or bool(getattr(obj, "body", None)):
                return True
        raw_hdrs = getattr(obj, "raw_headers", None)
        if raw_hdrs is not None and _runtime_headers_imply_html(
            raw_hdrs, has_static_body=has_static_body, static_body=obj_body
        ):
            return True
        hdrs = getattr(obj, "headers", None)
        if hdrs is not None and _runtime_headers_imply_html(
            hdrs, has_static_body=has_static_body, static_body=obj_body
        ):
            return True
        return False
    if isinstance(obj, StarletteHTTPException):
        if type(obj) not in _ALLOWED_BUILTIN_HTTP_EXCEPTION_CLASSES:
            return True
        hdrs = getattr(obj, "headers", None)
        if hdrs is not None and _runtime_headers_imply_html(hdrs):
            return True
        return False
    return False


def _partial_bindings_imply_html(p_args: tuple[object, ...], p_kw: dict[str, object]) -> bool:
    """Return True if any bound `functools.partial` positional/keyword argument is an HTML-capable Response/HTTPException."""
    for val in (*p_args, *p_kw.values()):
        if (
            (isinstance(val, type) and issubclass(val, HTMLResponse))
            or _response_class_is_html_capable(val)
            or (
                isinstance(val, type)
                and issubclass(val, StarletteHTTPException)
                and val not in _ALLOWED_BUILTIN_HTTP_EXCEPTION_CLASSES
            )
            or _runtime_instance_implies_html(val)
        ):
            return True
    return False


def _response_class_is_html_capable(response_cls: object) -> bool:
    if not isinstance(response_cls, type) or not issubclass(response_cls, Response):
        return False
    # Fail closed on any custom Response/JSONResponse subclass (e.g. overriding
    # __init__, init_headers, or __call__); live api.app uses only exact built-ins.
    if response_cls not in _ALLOWED_BUILTIN_RESPONSE_CLASSES:
        return True
    if response_cls is RedirectResponse:
        return False
    media_type = getattr(response_cls, "media_type", None)
    if _is_unsafe_or_empty_media(media_type):
        return True
    return False


def _dict_contains_ref(obj: object) -> bool:
    if isinstance(obj, dict):
        if "$ref" in obj:
            return True
        return any(_dict_contains_ref(v) for v in obj.values())
    if isinstance(obj, (list, tuple)):
        return any(_dict_contains_ref(v) for v in obj)
    return False


def _live_declares_html(route_ctx, schema: dict, orig: object | None = None) -> bool:
    for src in (route_ctx, orig) if orig is not None else (route_ctx,):
        response_cls = getattr(src, "response_class", None)
        if isinstance(response_cls, DefaultPlaceholder):
            response_cls = response_cls.value
        if response_cls is not None and (
            not isinstance(response_cls, type)
            or _response_class_is_html_capable(response_cls)
            or _is_broad_or_html_media(getattr(response_cls, "media_type", None))
        ):
            return True
        responses = getattr(src, "responses", None) or {}
        if isinstance(responses, dict):
            for details in responses.values():
                for resolved in _schema_objects(schema, details):
                    if _content_has_html_or_broad(resolved.get("content")):
                        return True
        extra = getattr(src, "openapi_extra", None) or {}
        if isinstance(extra, dict):
            for response in (extra.get("responses") or {}).values():
                for resolved in _schema_objects(schema, response):
                    if _content_has_html_or_broad(resolved.get("content")):
                        return True
    return False


_HTML_ANN_STR_RE = re.compile(
    r"\b(?:HTMLResponse|PlainTextResponse|Response|StreamingResponse|FileResponse)\b"
)


def _safe_signature(target: object, *, memos: _CensusMemos | None = None) -> inspect.Signature | None:
    """Inspect `target`'s signature without raising `NameError` under PEP 649 forward refs."""
    if memos is not None:
        tid = id(target)
        cached = memos.sig_memo.get(tid, _MISSING)
        if cached is not _MISSING:
            return cached
    try:
        if _annotationlib is not None:
            sig = inspect.signature(target, annotation_format=_annotationlib.Format.FORWARDREF)
        else:
            sig = inspect.signature(target)
    except (TypeError, ValueError, NameError):
        sig = None
    if memos is not None:
        memos.sig_memo[tid] = sig
        memos._pinned.append(target)
    return sig


def _type_contains_html_response(annotation: object, *, seen: set[int] | None = None) -> bool:
    if annotation is None or annotation is inspect.Parameter.empty:
        return False
    if type(annotation) is type and (
        annotation in _NON_FIRST_PARTY_BUILTIN_TYPES or annotation in _SAFE_STDLIB_ANN_TYPES
    ):
        return False
    if seen is None:
        seen = set()
    ann_id = id(annotation)
    if ann_id in seen:
        return False
    seen.add(ann_id)
    if _TYPE_ALIAS_TYPES and isinstance(annotation, _TYPE_ALIAS_TYPES):
        try:
            ta_val = annotation.__value__
        except Exception:  # noqa: BLE001 — fail closed on lazy PEP 695 TypeAliasType evaluation error
            return True
        return _type_contains_html_response(ta_val, seen=seen)
    if _NEW_TYPE_TYPES and isinstance(annotation, _NEW_TYPE_TYPES):
        return _type_contains_html_response(annotation.__supertype__, seen=seen)
    if _TYPE_VAR_TYPES and isinstance(annotation, _TYPE_VAR_TYPES):
        return any(_type_contains_html_response(sub, seen=seen) for sub in _typevar_targets(annotation))
    if isinstance(annotation, dataclasses.InitVar):
        return _type_contains_html_response(annotation.type, seen=seen)
    if isinstance(annotation, typing.ForwardRef):
        return _type_contains_html_response(annotation.__forward_arg__, seen=seen)
    if isinstance(annotation, str):
        return bool(_HTML_ANN_STR_RE.search(annotation))
    if isinstance(annotation, type):
        return _response_class_is_html_capable(annotation)
    origin = typing.get_origin(annotation)
    if origin is not None:
        if _type_contains_html_response(origin, seen=seen):
            return True
        return any(_type_contains_html_response(arg, seen=seen) for arg in typing.get_args(annotation))
    return False


@functools.lru_cache(maxsize=512)
def _module_type_checking_html_aliases(mod_file: str) -> frozenset[str]:
    """Extract names imported or aliased to HTML-capable responses inside `if TYPE_CHECKING:` blocks."""
    try:
        src = pathlib.Path(mod_file).read_text(encoding="utf-8")
        tree = ast.parse(src)
    except Exception:  # noqa: BLE001
        return frozenset()
    html_names: set[str] = set(_RESPONSE_CLASS_NAMES_HTML_CAPABLE)
    aliases: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.If):
            test = node.test
            is_tc = (
                (isinstance(test, ast.Name) and test.id == "TYPE_CHECKING")
                or (isinstance(test, ast.Attribute) and test.attr == "TYPE_CHECKING")
            )
            if not is_tc:
                continue
            for sub in ast.walk(node):
                if isinstance(sub, ast.ImportFrom):
                    for a in sub.names:
                        if a.name in html_names:
                            aliases.add(a.asname or a.name)
                elif isinstance(sub, ast.Assign):
                    if isinstance(sub.value, ast.Name) and (sub.value.id in html_names or sub.value.id in aliases):
                        for t in sub.targets:
                            if isinstance(t, ast.Name):
                                aliases.add(t.id)
                elif isinstance(sub, ast.TypeAlias):
                    if any(
                        isinstance(n, ast.Name) and (n.id in html_names or n.id in aliases)
                        for n in ast.walk(sub.value)
                    ):
                        aliases.add(sub.name.id)
    return frozenset(aliases)


def _collect_closure_ns(fn_obj: object) -> dict[str, object] | None:
    """Extract closure freevars from `fn_obj`, its `__wrapped__` chain, and callable `__call__`."""
    if fn_obj is None:
        return None
    if (
        type(fn_obj) is types.FunctionType
        and not fn_obj.__closure__
        and "__wrapped__" not in fn_obj.__dict__
    ):
        return None
    ns: dict[str, object] = {}
    pending: collections.deque[object] = collections.deque((fn_obj,))
    seen: set[int] = set()
    while pending and len(seen) < 64:
        cur = pending.popleft()
        if cur is None:
            continue
        cur_id = id(cur)
        if cur_id in seen:
            continue
        seen.add(cur_id)
        if isinstance(cur, _C_BUILTIN_CALLABLE_TYPES) or isinstance(cur, types.MethodWrapperType):
            continue
        if isinstance(cur, functools.partial):
            pending.append(cur.func)
            continue
        if type(cur) is types.MethodType or inspect.ismethod(cur):
            pending.append(cur.__func__)
            continue
        code = getattr(cur, "__code__", None)
        closure = getattr(cur, "__closure__", None)
        if code is not None and closure:
            for var_name, cell in zip(code.co_freevars, closure):
                if var_name not in ns:
                    try:
                        ns[var_name] = cell.cell_contents
                    except ValueError:
                        pass
        try:
            wrapped = getattr(cur, "__wrapped__", None)
        except Exception:  # noqa: BLE001
            wrapped = None
        if wrapped is not None and wrapped is not cur:
            pending.append(wrapped)
        if (
            not inspect.isfunction(cur)
            and not inspect.ismethod(cur)
            and not isinstance(cur, type)
            and not inspect.isbuiltin(cur)
            and callable(cur)
        ):
            try:
                cls_call = getattr(type(cur), "__call__", None)
            except Exception:  # noqa: BLE001
                cls_call = None
            if (
                cls_call is not None
                and cls_call is not object.__call__
                and not isinstance(cls_call, _C_BUILTIN_CALLABLE_TYPES)
                and not isinstance(cls_call, types.MethodWrapperType)
            ):
                pending.append(cls_call)
            try:
                cur_dict = getattr(cur, "__dict__", None)
            except Exception:  # noqa: BLE001
                cur_dict = None
            if isinstance(cur_dict, dict) and "__call__" in cur_dict:
                inst_call = cur_dict["__call__"]
                if inst_call is not None and inst_call is not cur:
                    pending.append(inst_call)
    return ns or None


def _resolve_return_annotation_against_globals(
    ret_ann: object,
    target: object,
    *,
    seen: set[int] | None = None,
    seen_strs: set[str] | None = None,
    fail_closed_unresolved: bool = False,
    localns: Mapping[str, object] | None = None,
) -> bool:
    """Evaluate/resolve a return annotation in isolation against `target`'s globals/closure."""
    if ret_ann is None or ret_ann is inspect.Parameter.empty:
        return False
    if _type_contains_html_response(ret_ann):
        return True
    if seen is None:
        seen = set()
    if seen_strs is None:
        seen_strs = set()
    ann_id = id(ret_ann)
    if ann_id in seen:
        return False
    seen.add(ann_id)
    if isinstance(ret_ann, str):
        norm_str = ret_ann.strip()
        if norm_str in seen_strs:
            return False
        seen_strs.add(norm_str)
    gdict = getattr(target, "__globals__", None)
    if not isinstance(gdict, dict):
        call_fn = getattr(type(target), "__call__", None)
        gdict = getattr(call_fn, "__globals__", None)
    ns: dict[str, object] = dict(gdict) if isinstance(gdict, dict) else {}
    eff_localns = _collect_closure_ns(target) if localns is None else localns
    if eff_localns:
        ns.update(eff_localns)
    rec_localns: Mapping[str, object] = eff_localns if eff_localns is not None else {}
    if _TYPE_ALIAS_TYPES and isinstance(ret_ann, _TYPE_ALIAS_TYPES):
        try:
            ta_val = ret_ann.__value__
        except Exception:  # noqa: BLE001 — fail closed on lazy PEP 695 TypeAliasType evaluation error
            return True
        return _resolve_return_annotation_against_globals(
            ta_val,
            target,
            seen=seen,
            seen_strs=seen_strs,
            fail_closed_unresolved=fail_closed_unresolved,
            localns=rec_localns,
        )
    if _NEW_TYPE_TYPES and isinstance(ret_ann, _NEW_TYPE_TYPES):
        return _resolve_return_annotation_against_globals(
            ret_ann.__supertype__,
            target,
            seen=seen,
            seen_strs=seen_strs,
            fail_closed_unresolved=fail_closed_unresolved,
            localns=rec_localns,
        )
    if _TYPE_VAR_TYPES and isinstance(ret_ann, _TYPE_VAR_TYPES):
        return any(
            _resolve_return_annotation_against_globals(
                sub,
                target,
                seen=seen,
                seen_strs=seen_strs,
                fail_closed_unresolved=fail_closed_unresolved,
                localns=rec_localns,
            )
            for sub in _typevar_targets(ret_ann)
        )
    if isinstance(ret_ann, dataclasses.InitVar):
        return _resolve_return_annotation_against_globals(
            ret_ann.type,
            target,
            seen=seen,
            seen_strs=seen_strs,
            fail_closed_unresolved=fail_closed_unresolved,
            localns=rec_localns,
        )
    if isinstance(ret_ann, typing.ForwardRef):
        return _resolve_return_annotation_against_globals(
            ret_ann.__forward_arg__,
            target,
            seen=seen,
            seen_strs=seen_strs,
            fail_closed_unresolved=fail_closed_unresolved,
            localns=rec_localns,
        )
    if isinstance(ret_ann, str):
        try:
            evaluated = eval(ret_ann, ns, ns)  # noqa: S307 — trusted local annotation namespace only
            if _type_contains_html_response(evaluated):
                return True
            if _annotation_needs_eval(evaluated):
                return _resolve_return_annotation_against_globals(
                    evaluated,
                    target,
                    seen=seen,
                    seen_strs=seen_strs,
                    fail_closed_unresolved=fail_closed_unresolved,
                    localns=rec_localns,
                )
        except Exception:  # noqa: BLE001
            # Partial resolution when return annotation mixes an in-scope alias with a TYPE_CHECKING name.
            mod = sys.modules.get(getattr(target, "__module__", "") or "")
            mod_file = getattr(mod, "__file__", None) if mod is not None else None
            tc_html = _module_type_checking_html_aliases(mod_file) if isinstance(mod_file, str) else frozenset()
            try:
                expr_tree = ast.parse(ret_ann, mode="eval")
            except SyntaxError:
                expr_tree = None
            if expr_tree is not None:
                for sub in ast.walk(expr_tree):
                    if isinstance(sub, ast.Name) and sub.id in tc_html:
                        return True
                    if isinstance(sub, (ast.Name, ast.Attribute)):
                        sym = _resolve_ast_target(sub, ns)
                        if sym is not None and (
                            _type_contains_html_response(sym)
                            or (
                                _annotation_needs_eval(sym)
                                and _resolve_return_annotation_against_globals(
                                    sym,
                                    target,
                                    seen=seen,
                                    seen_strs=seen_strs,
                                    fail_closed_unresolved=False,
                                    localns=rec_localns,
                                )
                            )
                        ):
                            return True
            if fail_closed_unresolved:
                return True
        return False
    origin = typing.get_origin(ret_ann)
    if origin is not None:
        if _resolve_return_annotation_against_globals(
            origin,
            target,
            seen=seen,
            seen_strs=seen_strs,
            fail_closed_unresolved=fail_closed_unresolved,
            localns=rec_localns,
        ):
            return True
        return any(
            _resolve_return_annotation_against_globals(
                arg,
                target,
                seen=seen,
                seen_strs=seen_strs,
                fail_closed_unresolved=fail_closed_unresolved,
                localns=rec_localns,
            )
            for arg in typing.get_args(ret_ann)
        )
    return False


def _raw_annotations(target: object, *, memos: _CensusMemos | None = None) -> dict[str, object] | None:
    """Read raw annotations safely on Python 3.12 and 3.14 (PEP 649) without raising on forward refs."""
    if memos is not None:
        tid = id(target)
        cached = memos.raw_ann_memo.get(tid, _MISSING)
        if cached is not _MISSING:
            return cached
    res: dict[str, object] | None = None
    if _annotationlib is not None:
        try:
            ann = _annotationlib.get_annotations(target, format=_annotationlib.Format.FORWARDREF)
            if isinstance(ann, dict):
                res = ann
        except Exception:  # noqa: BLE001
            pass
    if res is None:
        try:
            ann = inspect.get_annotations(target)
            if isinstance(ann, dict):
                res = ann
        except Exception:  # noqa: BLE001
            pass
    if res is None:
        try:
            ann = getattr(target, "__annotations__", None)
        except Exception:  # noqa: BLE001
            ann = None
        res = ann if isinstance(ann, dict) else None
    if memos is not None:
        memos.raw_ann_memo[tid] = res
        memos._pinned.append(target)
    return res


def _annotation_needs_eval(annotation: object, *, seen: set[int] | None = None) -> bool:
    """Return True if `annotation` contains an unevaluated string or ForwardRef."""
    if annotation is None or annotation is inspect.Parameter.empty:
        return False
    if type(annotation) is type and (
        annotation in _NON_FIRST_PARTY_BUILTIN_TYPES or annotation in _SAFE_STDLIB_ANN_TYPES
    ):
        return False
    if isinstance(annotation, (str, typing.ForwardRef)):
        return True
    if seen is None:
        seen = set()
    ann_id = id(annotation)
    if ann_id in seen:
        return False
    seen.add(ann_id)
    if _TYPE_ALIAS_TYPES and isinstance(annotation, _TYPE_ALIAS_TYPES):
        try:
            ta_val = annotation.__value__
        except Exception:  # noqa: BLE001 — fail closed on lazy PEP 695 TypeAliasType evaluation error
            return True
        return _annotation_needs_eval(ta_val, seen=seen)
    if _NEW_TYPE_TYPES and isinstance(annotation, _NEW_TYPE_TYPES):
        return _annotation_needs_eval(annotation.__supertype__, seen=seen)
    if _TYPE_VAR_TYPES and isinstance(annotation, _TYPE_VAR_TYPES):
        return any(_annotation_needs_eval(sub, seen=seen) for sub in _typevar_targets(annotation))
    if isinstance(annotation, dataclasses.InitVar):
        return _annotation_needs_eval(annotation.type, seen=seen)
    origin = typing.get_origin(annotation)
    if origin is not None:
        if _annotation_needs_eval(origin, seen=seen):
            return True
        return any(_annotation_needs_eval(arg, seen=seen) for arg in typing.get_args(annotation))
    return False


_SAFE_PRIMITIVE_ANN_STRS: frozenset[str] = frozenset({
    "None", "bool", "int", "float", "str", "bytes", "dict", "list", "tuple", "set",
    "str | None", "int | None", "bool | None", "float | None", "dict | None",
    "dict[str, Any]", "dict[str, str]", "list[str]", "list[dict]", "list[dict[str, Any]]",
    "UUID", "uuid.UUID", "datetime", "date",
})


_C_BUILTIN_CALLABLE_TYPES: tuple[type, ...] = (
    types.BuiltinFunctionType,
    types.BuiltinMethodType,
    types.MethodDescriptorType,
    types.WrapperDescriptorType,
    types.ClassMethodDescriptorType,
)


def _endpoint_annotation_declares_html(
    endpoint,
    *,
    memo: dict[tuple[int, bool], bool] | None = None,
    fail_closed_unresolved: bool = False,
    memos: _CensusMemos | None = None,
) -> bool:
    if endpoint is None:
        return False
    ep_key = (id(endpoint), fail_closed_unresolved)
    if memo is not None and ep_key in memo:
        return memo[ep_key]
    ep_type = type(endpoint)
    if ep_type in _C_BUILTIN_CALLABLE_TYPES and getattr(endpoint, "__annotations__", None) is None:
        if memo is not None:
            memo[ep_key] = False
        return False
    if ep_type is types.FunctionType and "__wrapped__" not in endpoint.__dict__:
        targets: list[object] = [endpoint]
    else:
        targets = [endpoint]
        for layer, _ in _iter_callable_layers(endpoint):
            if all(layer is not existing for existing in targets):
                targets.append(layer)
        if (
            not inspect.isfunction(endpoint)
            and not inspect.ismethod(endpoint)
            and not isinstance(endpoint, type)
            and callable(endpoint)
        ):
            call_method = getattr(ep_type, "__call__", None)
            if call_method is not None and all(call_method is not existing for existing in targets):
                targets.append(call_method)
    result = False
    for target in targets:
        t_type = type(target)
        if t_type in _C_BUILTIN_CALLABLE_TYPES and getattr(target, "__annotations__", None) is None:
            continue
        if t_type is types.FunctionType or t_type is types.MethodType or inspect.isfunction(target) or inspect.ismethod(target):
            fn_obj = target.__func__ if (t_type is types.MethodType or inspect.ismethod(target)) else target
            ann = _raw_annotations(fn_obj, memos=memos)
            if ann is not None:
                if "return" not in ann:
                    continue
                ret_ann = ann["return"]
                if ret_ann is None or (
                    type(ret_ann) is type
                    and (ret_ann in _NON_FIRST_PARTY_BUILTIN_TYPES or ret_ann in _SAFE_STDLIB_ANN_TYPES)
                ):
                    continue
                closure_ns = _collect_closure_ns(fn_obj)
                if (
                    isinstance(ret_ann, str)
                    and ret_ann in _SAFE_PRIMITIVE_ANN_STRS
                    and not closure_ns
                    and ret_ann.split("[", 1)[0].split(" ", 1)[0].split(".", 1)[0]
                    not in (getattr(fn_obj, "__globals__", None) or {})
                ):
                    continue
                if _type_contains_html_response(ret_ann):
                    result = True
                    break
                if _annotation_needs_eval(ret_ann):
                    resolved_ret: object = _MISSING
                    if isinstance(ret_ann, str) and not closure_ns:
                        gdict = getattr(fn_obj, "__globals__", None)
                        if isinstance(gdict, dict):
                            rs = ret_ann.strip()
                            if rs in gdict:
                                resolved_ret = gdict[rs]
                            elif rs in _SAFE_BUILTIN_ANN_TYPES:
                                resolved_ret = _SAFE_BUILTIN_ANN_TYPES[rs]
                            elif memos is not None:
                                ev_key = (id(gdict), rs)
                                cached_ev = memos.str_ann_eval_memo.get(ev_key, _MISSING)
                                if cached_ev is not _MISSING:
                                    if cached_ev is not _STR_ANN_EVAL_FAILED:
                                        resolved_ret = cached_ev
                                else:
                                    try:
                                        resolved_ret = eval(rs, gdict, gdict)  # noqa: S307
                                    except Exception:  # noqa: BLE001
                                        resolved_ret = _MISSING
                                        memos.str_ann_eval_memo[ev_key] = _STR_ANN_EVAL_FAILED
                                        memos._pinned.append(gdict)
                                    else:
                                        memos.str_ann_eval_memo[ev_key] = resolved_ret
                                        memos._pinned.append(gdict)
                    if resolved_ret is not _MISSING and _type_contains_html_response(resolved_ret):
                        result = True
                        break
                    if resolved_ret is _MISSING or _annotation_needs_eval(resolved_ret):
                        try:
                            hints = typing.get_type_hints(fn_obj, localns=closure_ns, include_extras=True)
                            hint_ret = hints.get("return")
                            if _type_contains_html_response(hint_ret):
                                result = True
                                break
                            if _annotation_needs_eval(hint_ret) and _resolve_return_annotation_against_globals(
                                hint_ret,
                                fn_obj,
                                fail_closed_unresolved=fail_closed_unresolved,
                                localns=closure_ns,
                            ):
                                result = True
                                break
                        except Exception:  # noqa: BLE001
                            if _resolve_return_annotation_against_globals(
                                ret_ann,
                                fn_obj,
                                fail_closed_unresolved=fail_closed_unresolved,
                                localns=closure_ns,
                            ):
                                result = True
                                break
                continue
        sig = _safe_signature(target, memos=memos)
        if sig is not None and _type_contains_html_response(sig.return_annotation):
            result = True
            break
        closure_ns = _collect_closure_ns(target)
        try:
            hints = typing.get_type_hints(target, localns=closure_ns, include_extras=True)
            hint_ret = hints.get("return")
            if _type_contains_html_response(hint_ret):
                result = True
                break
            if _annotation_needs_eval(hint_ret) and _resolve_return_annotation_against_globals(
                hint_ret,
                target,
                fail_closed_unresolved=fail_closed_unresolved,
                localns=closure_ns,
            ):
                result = True
                break
        except Exception:  # noqa: BLE001
            if sig is not None and _resolve_return_annotation_against_globals(
                sig.return_annotation,
                target,
                fail_closed_unresolved=fail_closed_unresolved,
                localns=closure_ns,
            ):
                result = True
                break
    if memo is not None:
        memo[ep_key] = result
    return result


_MISSING = object()


def _resolve_ast_target(
    node: ast.AST,
    env: dict,
    *,
    attr_log: list[tuple[object, str, object]] | None = None,
):
    node_type = type(node)
    if node_type is ast.Name:
        val = env.get(node.id, _MISSING)
        if val is _MISSING:
            return getattr(builtins, node.id, None)
        return None if val is _LOCAL_SHADOW_SENTINEL else val
    if node_type is ast.Attribute:
        nv = node.value
        if type(nv) is ast.Name:
            base = env.get(nv.id, _MISSING)
            if base is _MISSING:
                base = getattr(builtins, nv.id, None)
            elif base is _LOCAL_SHADOW_SENTINEL:
                base = None
        else:
            base = _resolve_ast_target(nv, env, attr_log=attr_log)
        if base is not None:
            val = getattr(base, node.attr, _MISSING)
            if attr_log is not None:
                attr_log.append((base, node.attr, val))
            return None if val is _MISSING else val
        return None
    if node_type is ast.Call:
        callee = _resolve_ast_target(node.func, env, attr_log=attr_log)
        if callee is importlib.import_module and node.args:
            ok_m, m_str = _resolve_const_str(node.args[0], env, {})
            if ok_m and isinstance(m_str, str) and m_str:
                pkg_str: str | None = None
                if len(node.args) >= 2:
                    ok_p, pv = _resolve_const_str(node.args[1], env, {})
                    if ok_p and isinstance(pv, str):
                        pkg_str = pv
                else:
                    for kw in node.keywords:
                        if kw.arg == "package":
                            ok_p, pv = _resolve_const_str(kw.value, env, {})
                            if ok_p and isinstance(pv, str):
                                pkg_str = pv
                try:
                    return importlib.import_module(m_str, package=pkg_str)
                except Exception:  # noqa: BLE001
                    return None
    return None


_HEADER_MUTATION_METHODS: frozenset[str] = frozenset({
    "append",
    "setdefault",
    "update",
    "extend",
    "insert",
    "pop",
    "popitem",
    "clear",
    "remove",
    "__setitem__",
    "__delitem__",
    "__ior__",
    "__iadd__",
})
_CONTAINER_MUTATION_METHODS: frozenset[str] = _HEADER_MUTATION_METHODS
_STATIC_RESPONSE_MUTATION_ATTRS: frozenset[str] = frozenset({
    "media_type",
    "headers",
    "raw_headers",
    "body",
    "body_iterator",
})
_DYNAMIC_RESPONSE_MUTATION_ATTRS: frozenset[str] = _STATIC_RESPONSE_MUTATION_ATTRS | frozenset({
    "raw",
    "_list",
})
_RESPONSE_CLASS_NAMES_HTML_CAPABLE: frozenset[str] = frozenset({
    "HTMLResponse",
    "PlainTextResponse",
    "Response",
    "StreamingResponse",
    "FileResponse",
})
_RESPONSE_CLASS_NAMES_ALL: frozenset[str] = _RESPONSE_CLASS_NAMES_HTML_CAPABLE | frozenset({
    "JSONResponse",
    "RedirectResponse",
})


def _unwrap_runtime_partial(obj: functools.partial) -> tuple[object, tuple[object, ...], dict[str, object]]:
    """Collapse nested `functools.partial` objects into `(base_func, args, keywords)`."""
    chain: list[functools.partial] = []
    cur: object = obj
    seen: set[int] = set()
    while isinstance(cur, functools.partial) and id(cur) not in seen:
        seen.add(id(cur))
        chain.append(cur)
        cur = cur.func
    args: list[object] = []
    keywords: dict[str, object] = {}
    for part in reversed(chain):
        args.extend(part.args)
        keywords.update(part.keywords)
    return cur, tuple(args), keywords


def _iter_callable_layers(fn: object) -> list[tuple[object, object | None]]:
    """Walk EVERY decorator/wrapper layer along `__wrapped__`, unwrapping partials, bound methods, and `__call__`."""
    if type(fn) is types.FunctionType and "__wrapped__" not in fn.__dict__:
        return [(fn, None)]
    layers: list[tuple[object, object | None]] = []
    pending: list[tuple[object, object | None]] = [(fn, None)]
    seen: set[tuple[int, int]] = set()
    while pending:
        cur, bound_self = pending.pop()
        while cur is not None:
            state_key = (id(cur), id(bound_self) if bound_self is not None else 0)
            if state_key in seen:
                break
            seen.add(state_key)
            if isinstance(cur, functools.partial):
                cur = cur.func
                continue
            if inspect.ismethod(cur):
                if bound_self is None:
                    bound_self = cur.__self__
                cur = cur.__func__
                continue
            if (
                not inspect.isfunction(cur)
                and not inspect.ismethod(cur)
                and not inspect.isbuiltin(cur)
                and not isinstance(cur, type)
                and callable(cur)
            ):
                inst_wrapped = getattr(cur, "__wrapped__", None)
                if inst_wrapped is not None and inst_wrapped is not cur:
                    pending.append((inst_wrapped, None))
                call_fn = getattr(type(cur), "__call__", None)
                if call_fn is not None and call_fn is not object.__call__:
                    if bound_self is None:
                        bound_self = cur
                    cur = call_fn
                    continue
            layers.append((cur, bound_self))
            next_wrapped = getattr(cur, "__wrapped__", None)
            if next_wrapped is not None and next_wrapped is not cur:
                cur = next_wrapped
                bound_self = None
                continue
            break
    return layers


def _unwrap_inspectable_callable_with_self(fn: object) -> tuple[object, object | None]:
    """Return the innermost unwrapped `(target, bound_self)` for module/closure attribution."""
    layers = _iter_callable_layers(fn)
    if layers:
        return layers[-1]
    return fn, None


def _unwrap_inspectable_callable(fn: object) -> object:
    """Unwrap functools.partial, bound methods, __wrapped__ decorators, and callable object __call__."""
    target, _ = _unwrap_inspectable_callable_with_self(fn)
    return target


@dataclass(frozen=True, slots=True)
class _ParsedCallableSyntax:
    """Immutable syntactic facts extracted ONCE per unique code object (no runtime globals/closures)."""

    tree: ast.AST
    all_param_names: tuple[str, ...]
    first_pos_param: str | None
    imports: tuple[ast.Import | ast.ImportFrom, ...]
    assign_counts: tuple[tuple[str, int], ...]
    mutated_names: frozenset[str]
    local_bound_names: frozenset[str]
    raw_assignments: tuple[tuple[str, ast.AST], ...]
    class_defs: tuple[ast.ClassDef, ...]
    header_alias_names: frozenset[str]
    dict_alias_names: frozenset[str]
    mutator_alias_names: frozenset[str]
    has_static_header_mutation: bool
    name_and_attr_nodes: tuple[ast.Name | ast.Attribute, ...]
    call_nodes: tuple[ast.Call, ...]
    subscript_nodes: tuple[ast.Subscript, ...]
    return_nodes: tuple[ast.Return, ...]
    yield_nodes: tuple[ast.Yield, ...]
    yield_from_nodes: tuple[ast.YieldFrom, ...]
    referenced_root_names: frozenset[str]
    has_attr_nodes: bool
    param_ann_node_ids: frozenset[int]
    return_ann_node_ids: frozenset[int]
    except_type_node_ids: frozenset[int]
    call_func_node_ids: frozenset[int]
    has_forbidden_reflective_attr: bool = False
    has_header_or_dict_ref: bool = False
    global_or_nonlocal_names: frozenset[str] = frozenset()
    nested_imports: tuple[ast.Import | ast.ImportFrom, ...] = ()
    nested_assignments: tuple[tuple[str, ast.AST], ...] = ()
    attr_value_node_ids: frozenset[int] = frozenset()
    super_init_call_func_ids: frozenset[int] = frozenset()
    has_forbidden_setattr_attr: bool = False
    invalidated_names: frozenset[str] = frozenset()
    dedup_name_refs: tuple[tuple[str, bool, bool, bool], ...] = ()
    attr_refs: tuple[tuple[ast.Attribute, str, bool, bool, bool], ...] = ()
    call_specs: tuple[tuple[ast.Call, int, str | None, bool, bool], ...] = ()
    attr_mutation_targets: tuple[ast.Attribute, ...] = ()
    name_load_counts: tuple[tuple[str, int], ...] = ()


def _collect_own_scope_node_ids(
    top_node: ast.AST,
) -> tuple[set[int], set[int], set[str], set[str]]:
    """Return `(own_scope_node_ids, own_scope_nested_def_ids, global_or_nonlocal_names, nested_nonlocal_names)`."""
    own_ids: set[int] = set()
    nested_def_ids: set[int] = set()
    global_or_nonlocal: set[str] = set()
    nested_nonlocal: set[str] = set()

    def _collect_nested_scope_mutations(body_nodes: list[ast.stmt]) -> None:
        for stmt in body_nodes:
            for sub in ast.walk(stmt):
                if isinstance(sub, ast.Nonlocal):
                    nested_nonlocal.update(sub.names)
                elif isinstance(sub, ast.Global):
                    global_or_nonlocal.update(sub.names)
                elif isinstance(
                    sub,
                    (
                        ast.Assign,
                        ast.AnnAssign,
                        ast.AugAssign,
                        ast.Delete,
                        ast.For,
                        ast.AsyncFor,
                        ast.With,
                        ast.AsyncWith,
                        ast.comprehension,
                        ast.NamedExpr,
                    ),
                ):
                    for tgt in _iter_all_mutation_targets(sub):
                        if isinstance(tgt, ast.Subscript):
                            cur_ns: ast.AST = tgt.value
                            while isinstance(cur_ns, ast.Subscript):
                                cur_ns = cur_ns.value
                            if isinstance(cur_ns, ast.Name):
                                nested_nonlocal.add(cur_ns.id)
                elif isinstance(sub, ast.Call):
                    if isinstance(sub.func, ast.Attribute) and sub.func.attr in _MUTATING_CONTAINER_METHODS:
                        cur_nc: ast.AST = sub.func.value
                        while isinstance(cur_nc, ast.Subscript):
                            cur_nc = cur_nc.value
                        if isinstance(cur_nc, ast.Name):
                            nested_nonlocal.add(cur_nc.id)

    def _walk_comp_walrus(comp_node: ast.AST) -> None:
        """Walrus (`:=`) targets inside comprehensions bind in the enclosing function scope (PEP 572)."""
        for child in ast.iter_child_nodes(comp_node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
                continue
            if isinstance(child, ast.NamedExpr):
                own_ids.add(id(child))
            _walk_comp_walrus(child)

    def _visit(node: ast.AST) -> None:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            nested_def_ids.add(id(node))
            for dec in node.decorator_list:
                _visit(dec)
            for d in node.args.defaults:
                _visit(d)
            for d in node.args.kw_defaults:
                if d is not None:
                    _visit(d)
            _collect_nested_scope_mutations(node.body)
            return
        if isinstance(node, ast.ClassDef):
            nested_def_ids.add(id(node))
            for base in node.bases:
                _visit(base)
            for kw in node.keywords:
                _visit(kw.value)
            for dec in node.decorator_list:
                _visit(dec)
            _collect_nested_scope_mutations(node.body)
            return
        if isinstance(node, ast.Lambda):
            for d in node.args.defaults:
                _visit(d)
            for d in node.args.kw_defaults:
                if d is not None:
                    _visit(d)
            return
        if isinstance(node, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)):
            if node.generators:
                _visit(node.generators[0].iter)
            _walk_comp_walrus(node)
            return
        own_ids.add(id(node))
        if isinstance(node, (ast.Global, ast.Nonlocal)):
            global_or_nonlocal.update(node.names)
            return
        for child in ast.iter_child_nodes(node):
            _visit(child)

    if isinstance(top_node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Module)):
        for stmt in top_node.body:
            _visit(stmt)
    elif isinstance(top_node, ast.Lambda):
        _visit(top_node.body)
    else:
        for child in ast.iter_child_nodes(top_node):
            _visit(child)
    return own_ids, nested_def_ids, global_or_nonlocal, nested_nonlocal


def _iter_all_mutation_targets(node: ast.AST) -> Iterator[ast.AST]:
    """Yield every atomic target node bound or deleted by `Assign`, `AnnAssign`, `AugAssign`, `Delete`, `For`, `AsyncFor`, `With`, `AsyncWith`, `comprehension`, or `NamedExpr`."""
    if isinstance(node, (ast.Assign, ast.Delete)):
        for lhs in node.targets:
            yield from _iter_target_nodes(lhs)
    elif isinstance(node, (ast.AnnAssign, ast.AugAssign, ast.For, ast.AsyncFor, ast.comprehension, ast.NamedExpr)):
        yield from _iter_target_nodes(node.target)
    elif isinstance(node, (ast.With, ast.AsyncWith)):
        for item in node.items:
            if item.optional_vars is not None:
                yield from _iter_target_nodes(item.optional_vars)


def _build_callable_syntax(tree: ast.AST) -> _ParsedCallableSyntax:
    all_param_names: list[str] = []
    first_pos_param: str | None = None
    fn_args_node: ast.arguments | None = None
    if isinstance(tree, ast.Module) and tree.body:
        first_stmt = tree.body[0]
        if isinstance(first_stmt, (ast.FunctionDef, ast.AsyncFunctionDef)):
            fn_args_node = first_stmt.args
        elif isinstance(first_stmt, ast.Expr) and isinstance(first_stmt.value, ast.Lambda):
            fn_args_node = first_stmt.value.args
    if fn_args_node is not None:
        all_param_names = [
            *(a.arg for a in fn_args_node.posonlyargs),
            *(a.arg for a in fn_args_node.args),
            *(a.arg for a in fn_args_node.kwonlyargs),
        ]
        if fn_args_node.vararg is not None:
            all_param_names.append(fn_args_node.vararg.arg)
        if fn_args_node.kwarg is not None:
            all_param_names.append(fn_args_node.kwarg.arg)
        pos_params = list(fn_args_node.posonlyargs) + list(fn_args_node.args)
        if pos_params:
            first_pos_param = pos_params[0].arg

    imports: list[ast.Import | ast.ImportFrom] = []
    nested_imports: list[ast.Import | ast.ImportFrom] = []
    # Seed every parameter with count=1 so any reassignment (e.g. `if not doc: doc = PURE_XML`)
    # increments count to >=2 and invalidates constant folding while keeping `bound_self` intact.
    assign_counts: dict[str, int] = {p: 1 for p in all_param_names}
    mutated_names: set[str] = set()
    local_bound_names: set[str] = set(all_param_names)
    top_node: ast.AST = tree.body[0] if isinstance(tree, ast.Module) and len(tree.body) == 1 else tree
    (
        own_scope_node_ids,
        own_scope_nested_def_ids,
        global_or_nonlocal_names,
        nested_nonlocal_names,
    ) = _collect_own_scope_node_ids(top_node)
    mutated_names.update(nested_nonlocal_names)
    raw_assignments: list[tuple[str, ast.AST]] = []
    nested_assignments: list[tuple[str, ast.AST]] = []
    all_taint_assignments: list[tuple[str, ast.AST]] = []
    unpaired_unpacks: list[tuple[list[str], ast.AST]] = []
    class_defs: list[ast.ClassDef] = []
    name_and_attr_nodes: list[ast.Name | ast.Attribute] = []
    call_nodes: list[ast.Call] = []
    subscript_nodes: list[ast.Subscript] = []
    taint_bindings: list[tuple[list[str], ast.AST]] = []
    return_nodes: list[ast.Return] = []
    yield_nodes: list[ast.Yield] = []
    yield_from_nodes: list[ast.YieldFrom] = []
    assign_stmt_nodes: list[ast.Assign | ast.AnnAssign | ast.AugAssign] = []
    delete_stmt_nodes: list[ast.Delete] = []
    extra_target_nodes: list[ast.AST] = []
    has_wildcard_import = False
    name_load_counts_map: dict[str, int] = {}
    referenced_root_names: set[str] = set()
    has_attr_nodes = False
    param_ann_node_ids: set[int] = set()
    return_ann_node_ids: set[int] = set()
    except_type_node_ids: set[int] = set()
    call_func_node_ids: set[int] = set()
    attr_value_node_ids: set[int] = set()
    super_init_call_func_ids: set[int] = set()

    for node in ast.walk(tree):
        in_own_scope = id(node) in own_scope_node_ids
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if id(node) in own_scope_nested_def_ids:
                local_bound_names.add(node.name)
                assign_counts[node.name] = assign_counts.get(node.name, 0) + 1
            fn_a = node.args
            for arg_node in (
                *fn_a.posonlyargs,
                *fn_a.args,
                *fn_a.kwonlyargs,
                *((fn_a.vararg,) if fn_a.vararg is not None else ()),
                *((fn_a.kwarg,) if fn_a.kwarg is not None else ()),
            ):
                if arg_node.annotation is not None:
                    for sub_ann in ast.walk(arg_node.annotation):
                        param_ann_node_ids.add(id(sub_ann))
            if node.returns is not None:
                for sub_ret in ast.walk(node.returns):
                    return_ann_node_ids.add(id(sub_ret))
            for dec in node.decorator_list:
                if isinstance(dec, ast.Call):
                    for kw in dec.keywords:
                        if kw.arg == "response_class":
                            for sub_rc in ast.walk(kw.value):
                                return_ann_node_ids.add(id(sub_rc))
        if isinstance(node, ast.Name):
            name_and_attr_nodes.append(node)
            referenced_root_names.add(node.id)
            if isinstance(node.ctx, ast.Load):
                name_load_counts_map[node.id] = name_load_counts_map.get(node.id, 0) + 1
        elif isinstance(node, ast.Attribute):
            name_and_attr_nodes.append(node)
            has_attr_nodes = True
            attr_value_node_ids.add(id(node.value))
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            if in_own_scope:
                imports.append(node)
                for alias in node.names:
                    if alias.name == "*":
                        has_wildcard_import = True
                    else:
                        bound = alias.asname or alias.name.split(".", 1)[0]
                        assign_counts[bound] = assign_counts.get(bound, 0) + 1
                        local_bound_names.add(bound)
            else:
                nested_imports.append(node)
        elif isinstance(node, ast.Assign):
            assign_stmt_nodes.append(node)
            for lhs in node.targets:
                paired = list(_extract_assignment_pairs(lhs, node.value))
                paired_names = {p_name for p_name, _ in paired}
                all_taint_assignments.extend(paired)
                if in_own_scope:
                    raw_assignments.extend(paired)
                else:
                    nested_assignments.extend(paired)
                unpaired_names: list[str] = []
                for sub_tgt in _iter_target_nodes(lhs):
                    if isinstance(sub_tgt, ast.Name):
                        if in_own_scope:
                            assign_counts[sub_tgt.id] = assign_counts.get(sub_tgt.id, 0) + 1
                            local_bound_names.add(sub_tgt.id)
                        if sub_tgt.id not in paired_names:
                            if in_own_scope:
                                mutated_names.add(sub_tgt.id)
                            unpaired_names.append(sub_tgt.id)
                    elif isinstance(sub_tgt, ast.Subscript):
                        cur_s = sub_tgt.value
                        while isinstance(cur_s, ast.Subscript):
                            cur_s = cur_s.value
                        if in_own_scope and isinstance(cur_s, ast.Name):
                            mutated_names.add(cur_s.id)
                if unpaired_names:
                    unpaired_unpacks.append((unpaired_names, node.value))
        elif isinstance(node, ast.AnnAssign):
            assign_stmt_nodes.append(node)
            if node.value is not None:
                if isinstance(node.target, ast.Name):
                    all_taint_assignments.append((node.target.id, node.value))
                    if in_own_scope:
                        assign_counts[node.target.id] = assign_counts.get(node.target.id, 0) + 1
                        local_bound_names.add(node.target.id)
                        raw_assignments.append((node.target.id, node.value))
                    else:
                        nested_assignments.append((node.target.id, node.value))
                elif isinstance(node.target, ast.Subscript):
                    cur_s = node.target.value
                    while isinstance(cur_s, ast.Subscript):
                        cur_s = cur_s.value
                    if in_own_scope and isinstance(cur_s, ast.Name):
                        mutated_names.add(cur_s.id)
        elif isinstance(node, ast.AugAssign):
            assign_stmt_nodes.append(node)
            if in_own_scope:
                if isinstance(node.target, ast.Name):
                    mutated_names.add(node.target.id)
                    local_bound_names.add(node.target.id)
                elif isinstance(node.target, ast.Subscript):
                    cur_s = node.target.value
                    while isinstance(cur_s, ast.Subscript):
                        cur_s = cur_s.value
                    if isinstance(cur_s, ast.Name):
                        mutated_names.add(cur_s.id)
        elif isinstance(node, ast.NamedExpr):
            if isinstance(node.target, ast.Name):
                all_taint_assignments.append((node.target.id, node.value))
                if in_own_scope:
                    assign_counts[node.target.id] = assign_counts.get(node.target.id, 0) + 1
                    local_bound_names.add(node.target.id)
                    raw_assignments.append((node.target.id, node.value))
                    mutated_names.add(node.target.id)
                else:
                    nested_assignments.append((node.target.id, node.value))
        elif isinstance(node, (ast.For, ast.AsyncFor)):
            extra_target_nodes.append(node)
            loop_names: list[str] = []
            for sub_tgt in _iter_target_nodes(node.target):
                if isinstance(sub_tgt, ast.Name):
                    if in_own_scope:
                        mutated_names.add(sub_tgt.id)
                        local_bound_names.add(sub_tgt.id)
                    loop_names.append(sub_tgt.id)
                elif isinstance(sub_tgt, ast.Subscript):
                    cur_s: ast.AST = sub_tgt.value
                    while isinstance(cur_s, ast.Subscript):
                        cur_s = cur_s.value
                    if in_own_scope and isinstance(cur_s, ast.Name):
                        mutated_names.add(cur_s.id)
            if loop_names:
                taint_bindings.append((loop_names, node.iter))
        elif isinstance(node, (ast.With, ast.AsyncWith)):
            extra_target_nodes.append(node)
            for item in node.items:
                if item.optional_vars is not None:
                    with_names: list[str] = []
                    for sub_tgt in _iter_target_nodes(item.optional_vars):
                        if isinstance(sub_tgt, ast.Name):
                            if in_own_scope:
                                mutated_names.add(sub_tgt.id)
                                local_bound_names.add(sub_tgt.id)
                            with_names.append(sub_tgt.id)
                        elif isinstance(sub_tgt, ast.Subscript):
                            cur_s = sub_tgt.value
                            while isinstance(cur_s, ast.Subscript):
                                cur_s = cur_s.value
                            if in_own_scope and isinstance(cur_s, ast.Name):
                                mutated_names.add(cur_s.id)
                    if with_names:
                        taint_bindings.append((with_names, item.context_expr))
        elif isinstance(node, ast.comprehension):
            extra_target_nodes.append(node)
            comp_names: list[str] = []
            for sub_tgt in _iter_target_nodes(node.target):
                if isinstance(sub_tgt, ast.Name):
                    comp_names.append(sub_tgt.id)
                elif isinstance(sub_tgt, ast.Subscript):
                    cur_s = sub_tgt.value
                    while isinstance(cur_s, ast.Subscript):
                        cur_s = cur_s.value
                    if isinstance(cur_s, ast.Name):
                        mutated_names.add(cur_s.id)
            if comp_names:
                taint_bindings.append((comp_names, node.iter))
        elif isinstance(node, ast.Subscript):
            subscript_nodes.append(node)
        elif isinstance(node, ast.ExceptHandler):
            if node.name and in_own_scope:
                mutated_names.add(node.name)
                local_bound_names.add(node.name)
            if node.type is not None:
                def _mark_bare_exc_type(exc_node: ast.AST) -> None:
                    if isinstance(exc_node, (ast.Name, ast.Attribute)):
                        except_type_node_ids.add(id(exc_node))
                        if isinstance(exc_node, ast.Attribute):
                            _mark_bare_exc_type(exc_node.value)
                    elif isinstance(exc_node, ast.Tuple):
                        for elt in exc_node.elts:
                            _mark_bare_exc_type(elt)

                _mark_bare_exc_type(node.type)
        elif isinstance(node, ast.Delete):
            delete_stmt_nodes.append(node)
            if in_own_scope:
                for tgt in node.targets:
                    if isinstance(tgt, ast.Name):
                        mutated_names.add(tgt.id)
                        local_bound_names.add(tgt.id)
                    elif isinstance(tgt, ast.Subscript):
                        cur_s = tgt.value
                        while isinstance(cur_s, ast.Subscript):
                            cur_s = cur_s.value
                        if isinstance(cur_s, ast.Name):
                            mutated_names.add(cur_s.id)
        elif isinstance(node, ast.Call):
            call_nodes.append(node)
            call_func_node_ids.add(id(node.func))
            if (
                isinstance(node.func, ast.Attribute)
                and node.func.attr == "__init__"
                and isinstance(node.func.value, ast.Call)
                and isinstance(node.func.value.func, ast.Name)
                and node.func.value.func.id == "super"
                and not node.func.value.args
                and not node.func.value.keywords
            ):
                super_init_call_func_ids.add(id(node.func))
            if (
                in_own_scope
                and isinstance(node.func, ast.Attribute)
                and node.func.attr in _CONTAINER_MUTATION_METHODS
            ):
                cur_c: ast.AST = node.func.value
                while isinstance(cur_c, ast.Subscript):
                    cur_c = cur_c.value
                if isinstance(cur_c, ast.Name):
                    mutated_names.add(cur_c.id)
        elif isinstance(node, ast.Match):
            for case in node.cases:
                for pat in ast.walk(case.pattern):
                    if isinstance(pat, ast.MatchAs) and pat.name:
                        rhs_m = pat.pattern.cls if isinstance(pat.pattern, ast.MatchClass) else node.subject
                        all_taint_assignments.append((pat.name, rhs_m))
                        if in_own_scope:
                            mutated_names.add(pat.name)
                            local_bound_names.add(pat.name)
                            assign_counts[pat.name] = assign_counts.get(pat.name, 0) + 1
                            raw_assignments.append((pat.name, rhs_m))
                        else:
                            nested_assignments.append((pat.name, rhs_m))
                    elif isinstance(pat, ast.MatchStar) and pat.name:
                        if in_own_scope:
                            mutated_names.add(pat.name)
                            local_bound_names.add(pat.name)
                    elif isinstance(pat, ast.MatchMapping) and pat.rest:
                        if in_own_scope:
                            mutated_names.add(pat.rest)
                            local_bound_names.add(pat.rest)
        elif isinstance(node, ast.ClassDef):
            class_defs.append(node)
            if id(node) in own_scope_nested_def_ids:
                local_bound_names.add(node.name)
                assign_counts[node.name] = assign_counts.get(node.name, 0) + 1
        elif isinstance(node, ast.Return):
            return_nodes.append(node)
        elif isinstance(node, ast.Yield):
            yield_nodes.append(node)
        elif isinstance(node, ast.YieldFrom):
            yield_from_nodes.append(node)

    local_bound_names -= global_or_nonlocal_names

    def _is_vars_call_expr(expr: ast.AST) -> bool:
        if not isinstance(expr, ast.Call):
            return False
        if isinstance(expr.func, ast.Name) and expr.func.id == "vars":
            return True
        if isinstance(expr.func, ast.Attribute) and expr.func.attr == "vars":
            return True
        return False

    def _is_dunder_dict_expr(expr: ast.AST, dict_aliases: set[str] | frozenset[str]) -> bool:
        if isinstance(expr, ast.Name) and expr.id in dict_aliases:
            return True
        if isinstance(expr, ast.Attribute) and expr.attr == "__dict__":
            return True
        if _is_vars_call_expr(expr):
            return True
        if isinstance(expr, ast.Subscript) and _is_dunder_dict_expr(expr.value, dict_aliases):
            return True
        return False

    header_alias_names: set[str] = set()
    dict_alias_names: set[str] = set()
    mutator_alias_names: set[str] = set()

    def _is_bound_mutator_expr(expr: ast.AST) -> bool:
        if isinstance(expr, ast.Name) and expr.id in mutator_alias_names:
            return True
        if isinstance(expr, ast.Attribute):
            if expr.attr in {"__setattr__", "__delattr__", "init_headers"}:
                return True
            if expr.attr in _HEADER_MUTATION_METHODS and (
                _is_header_container_expr(expr.value, header_alias_names)
                or _is_dunder_dict_expr(expr.value, dict_alias_names)
            ):
                return True
        return False

    changed = True
    while changed:
        changed = False
        for name, val_expr in all_taint_assignments:
            if name not in header_alias_names and (
                _is_header_container_expr(val_expr, header_alias_names)
                or _expr_contains_header_container(val_expr, header_alias_names)
            ):
                header_alias_names.add(name)
                changed = True
            if name not in dict_alias_names and any(
                _is_dunder_dict_expr(sub, dict_alias_names) for sub in ast.walk(val_expr)
            ):
                dict_alias_names.add(name)
                changed = True
            if name not in mutator_alias_names and any(
                _is_bound_mutator_expr(sub) for sub in ast.walk(val_expr)
            ):
                mutator_alias_names.add(name)
                changed = True
        for names_group, rhs_expr in (*unpaired_unpacks, *taint_bindings):
            if _expr_contains_header_container(rhs_expr, header_alias_names):
                for name in names_group:
                    if name not in header_alias_names:
                        header_alias_names.add(name)
                        changed = True
            if any(_is_dunder_dict_expr(sub, dict_alias_names) for sub in ast.walk(rhs_expr)):
                for name in names_group:
                    if name not in dict_alias_names:
                        dict_alias_names.add(name)
                        changed = True
            if any(_is_bound_mutator_expr(sub) for sub in ast.walk(rhs_expr)):
                for name in names_group:
                    if name not in mutator_alias_names:
                        mutator_alias_names.add(name)
                        changed = True

    has_static_header_mutation = has_wildcard_import
    for ref_node in name_and_attr_nodes:
        if isinstance(ref_node, ast.Attribute) and ref_node.attr in {"__dict__", "init_headers"}:
            has_static_header_mutation = True
            break
    if not has_static_header_mutation:
        for stmt in assign_stmt_nodes:
            if isinstance(stmt, ast.AugAssign) and (
                _is_header_container_expr(stmt.target, header_alias_names)
                or _is_dunder_dict_expr(stmt.target, dict_alias_names)
            ):
                has_static_header_mutation = True
                break
            targets = stmt.targets if isinstance(stmt, ast.Assign) else [stmt.target]
            for lhs in targets:
                for tgt in _iter_target_nodes(lhs):
                    if isinstance(tgt, ast.Attribute):
                        if tgt.attr in _STATIC_RESPONSE_MUTATION_ATTRS:
                            has_static_header_mutation = True
                            break
                        if tgt.attr in {"raw", "_list"} and _is_header_container_expr(tgt.value, header_alias_names):
                            has_static_header_mutation = True
                            break
                    if isinstance(tgt, ast.Subscript) and (
                        _is_header_container_expr(tgt.value, header_alias_names)
                        or _is_dunder_dict_expr(tgt.value, dict_alias_names)
                    ):
                        has_static_header_mutation = True
                        break
                if has_static_header_mutation:
                    break
            if has_static_header_mutation:
                break
    if not has_static_header_mutation:
        for del_stmt in delete_stmt_nodes:
            for del_lhs in del_stmt.targets:
                for tgt in _iter_target_nodes(del_lhs):
                    if isinstance(tgt, ast.Attribute):
                        if tgt.attr in _STATIC_RESPONSE_MUTATION_ATTRS:
                            has_static_header_mutation = True
                            break
                        if tgt.attr in {"raw", "_list"} and _is_header_container_expr(tgt.value, header_alias_names):
                            has_static_header_mutation = True
                            break
                    if isinstance(tgt, ast.Subscript) and (
                        _is_header_container_expr(tgt.value, header_alias_names)
                        or _is_dunder_dict_expr(tgt.value, dict_alias_names)
                    ):
                        has_static_header_mutation = True
                        break
                if has_static_header_mutation:
                    break
            if has_static_header_mutation:
                break
    if not has_static_header_mutation:
        for extra_stmt in extra_target_nodes:
            for tgt in _iter_all_mutation_targets(extra_stmt):
                if isinstance(tgt, ast.Attribute):
                    if tgt.attr in _STATIC_RESPONSE_MUTATION_ATTRS:
                        has_static_header_mutation = True
                        break
                    if tgt.attr in {"raw", "_list"} and _is_header_container_expr(tgt.value, header_alias_names):
                        has_static_header_mutation = True
                        break
                if isinstance(tgt, ast.Subscript) and (
                    _is_header_container_expr(tgt.value, header_alias_names)
                    or _is_dunder_dict_expr(tgt.value, dict_alias_names)
                ):
                    has_static_header_mutation = True
                    break
            if has_static_header_mutation:
                break
    if not has_static_header_mutation:
        for call in call_nodes:
            if isinstance(call.func, ast.Name) and call.func.id in mutator_alias_names:
                has_static_header_mutation = True
                break
            if isinstance(call.func, ast.Attribute):
                if call.func.attr == "init_headers":
                    has_static_header_mutation = True
                    break
                if call.func.attr in _HEADER_MUTATION_METHODS and (
                    _is_header_container_expr(call.func.value, header_alias_names)
                    or _is_dunder_dict_expr(call.func.value, dict_alias_names)
                ):
                    has_static_header_mutation = True
                    break

    safe_class_name_node_ids: set[int] = set()
    for ref_node in name_and_attr_nodes:
        if (
            isinstance(ref_node, ast.Attribute)
            and ref_node.attr == "__name__"
            and isinstance(ref_node.ctx, ast.Load)
            and isinstance(ref_node.value, ast.Attribute)
            and ref_node.value.attr == "__class__"
            and isinstance(ref_node.value.ctx, ast.Load)
        ):
            safe_class_name_node_ids.add(id(ref_node.value))

    has_forbidden_reflective_attr = False
    for ref_node in name_and_attr_nodes:
        if not isinstance(ref_node, ast.Attribute):
            continue
        if ref_node.attr in _FORBIDDEN_REFLECTIVE_ATTRS:
            has_forbidden_reflective_attr = True
            break
        if ref_node.attr == "__init__":
            is_super_init = (
                isinstance(ref_node.value, ast.Call)
                and isinstance(ref_node.value.func, ast.Name)
                and ref_node.value.func.id == "super"
                and not ref_node.value.args
                and not ref_node.value.keywords
            )
            if not is_super_init:
                has_forbidden_reflective_attr = True
                break
        if ref_node.attr == "__class__" and id(ref_node) not in safe_class_name_node_ids:
            has_forbidden_reflective_attr = True
            break

    has_header_or_dict_ref = bool(header_alias_names or dict_alias_names) or any(
        isinstance(ref_node, ast.Attribute) and ref_node.attr in {"headers", "raw_headers", "__dict__"}
        for ref_node in name_and_attr_nodes
    )

    non_value_ids = (
        frozenset(param_ann_node_ids)
        | frozenset(return_ann_node_ids)
        | frozenset(call_func_node_ids)
        | frozenset(except_type_node_ids)
    )
    has_forbidden_setattr_attr = False
    dedup_name_refs_list: list[tuple[str, bool, bool, bool]] = []
    seen_name_refs: set[tuple[str, bool, bool, bool]] = set()
    attr_refs_list: list[tuple[ast.Attribute, str, bool, bool, bool]] = []
    for ref_node in name_and_attr_nodes:
        nid = id(ref_node)
        is_val = nid not in non_value_ids
        is_recv = nid in attr_value_node_ids
        is_sup_init = nid in super_init_call_func_ids
        if isinstance(ref_node, ast.Name):
            n_tup = (ref_node.id, is_val, is_recv, is_sup_init)
            if n_tup not in seen_name_refs:
                seen_name_refs.add(n_tup)
                dedup_name_refs_list.append(n_tup)
        else:
            if ref_node.attr in {"__setattr__", "__delattr__"} and nid not in call_func_node_ids:
                has_forbidden_setattr_attr = True
            attr_refs_list.append((ref_node, ref_node.attr, is_val, is_recv, is_sup_init))

    # Propagate in-place mutations backwards through local aliases (including compound RHS like `h or {}`, `IfExp`, `[h]`).
    mut_alias_changed = True
    while mut_alias_changed:
        mut_alias_changed = False
        for lhs_name, rhs_expr in raw_assignments:
            if lhs_name in mutated_names:
                for sub_n in ast.walk(rhs_expr):
                    if isinstance(sub_n, ast.Name) and sub_n.id not in mutated_names:
                        mutated_names.add(sub_n.id)
                        mut_alias_changed = True

    invalidated_names = frozenset(mutated_names) | frozenset(n for n, c in assign_counts.items() if c > 1)
    assigned_names = frozenset(lhs for lhs, _ in raw_assignments)
    call_specs_list: list[tuple[ast.Call, int, str | None, bool, bool]] = []
    for c_node in call_nodes:
        f_expr = c_node.func
        if isinstance(f_expr, ast.Name):
            c_kind = 0
            c_raw: str | None = f_expr.id
            c_needs = f_expr.id in assigned_names
        elif isinstance(f_expr, ast.Attribute):
            c_kind = 1
            c_raw = f_expr.attr
            c_needs = False
        elif isinstance(f_expr, ast.Call):
            c_kind = 2
            c_raw = None
            c_needs = True
        else:
            c_kind = 3
            c_raw = None
            c_needs = False
        call_specs_list.append((c_node, c_kind, c_raw, id(f_expr) in super_init_call_func_ids, c_needs))

    attr_mutation_targets_list: list[ast.Attribute] = []
    for stmt in (*assign_stmt_nodes, *delete_stmt_nodes, *extra_target_nodes):
        for tgt in _iter_all_mutation_targets(stmt):
            if isinstance(tgt, ast.Attribute):
                attr_mutation_targets_list.append(tgt)

    return _ParsedCallableSyntax(
        tree=tree,
        all_param_names=tuple(all_param_names),
        first_pos_param=first_pos_param,
        imports=tuple(imports),
        assign_counts=tuple(assign_counts.items()),
        mutated_names=frozenset(mutated_names),
        local_bound_names=frozenset(local_bound_names),
        raw_assignments=tuple(raw_assignments),
        class_defs=tuple(class_defs),
        header_alias_names=frozenset(header_alias_names),
        dict_alias_names=frozenset(dict_alias_names),
        mutator_alias_names=frozenset(mutator_alias_names),
        has_static_header_mutation=has_static_header_mutation,
        name_and_attr_nodes=tuple(name_and_attr_nodes),
        call_nodes=tuple(call_nodes),
        subscript_nodes=tuple(subscript_nodes),
        return_nodes=tuple(return_nodes),
        yield_nodes=tuple(yield_nodes),
        yield_from_nodes=tuple(yield_from_nodes),
        referenced_root_names=frozenset(referenced_root_names),
        has_attr_nodes=has_attr_nodes,
        param_ann_node_ids=frozenset(param_ann_node_ids),
        return_ann_node_ids=frozenset(return_ann_node_ids),
        except_type_node_ids=frozenset(except_type_node_ids),
        call_func_node_ids=frozenset(call_func_node_ids),
        has_forbidden_reflective_attr=has_forbidden_reflective_attr,
        has_header_or_dict_ref=has_header_or_dict_ref,
        global_or_nonlocal_names=frozenset(global_or_nonlocal_names),
        nested_imports=tuple(nested_imports),
        nested_assignments=tuple(nested_assignments),
        attr_value_node_ids=frozenset(attr_value_node_ids),
        super_init_call_func_ids=frozenset(super_init_call_func_ids),
        has_forbidden_setattr_attr=has_forbidden_setattr_attr,
        invalidated_names=invalidated_names,
        dedup_name_refs=tuple(dedup_name_refs_list),
        attr_refs=tuple(attr_refs_list),
        call_specs=tuple(call_specs_list),
        attr_mutation_targets=tuple(attr_mutation_targets_list),
        name_load_counts=tuple(name_load_counts_map.items()),
    )


@functools.lru_cache(maxsize=256)
def _parse_source_file_ast(filename: str) -> ast.Module | None:
    try:
        src = pathlib.Path(filename).read_text(encoding="utf-8")
        return ast.parse(src, filename=filename)
    except (OSError, SyntaxError, ValueError):
        return None


_MUTATING_CONTAINER_METHODS: frozenset[str] = frozenset({
    "update",
    "setdefault",
    "pop",
    "popitem",
    "clear",
    "append",
    "extend",
    "insert",
    "__setitem__",
    "__delitem__",
})


@functools.lru_cache(maxsize=256)
def _cached_module_mutated_globals(filename: str, mtime_ns: int, size: int) -> frozenset[str] | None:
    """Return global names targeted by `global`, module-attr, or in-place container mutation anywhere in `filename`."""
    try:
        src = pathlib.Path(filename).read_text(encoding="utf-8")
        mod_tree = ast.parse(src, filename=filename)
    except (OSError, SyntaxError, ValueError):
        return None
    mutated: set[str] = set()
    imported_mod_aliases: set[str] = set()
    for node in ast.walk(mod_tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imported_mod_aliases.add(alias.asname or alias.name.split(".", 1)[0])
        elif isinstance(node, ast.ImportFrom):
            for alias in node.names:
                if alias.name != "*":
                    imported_mod_aliases.add(alias.asname or alias.name)
    for node in ast.walk(mod_tree):
        if isinstance(node, (ast.Global, ast.Nonlocal)):
            mutated.update(node.names)
        elif isinstance(
            node,
            (
                ast.Assign,
                ast.AnnAssign,
                ast.AugAssign,
                ast.Delete,
                ast.For,
                ast.AsyncFor,
                ast.With,
                ast.AsyncWith,
                ast.comprehension,
                ast.NamedExpr,
            ),
        ):
            for t in _iter_all_mutation_targets(node):
                if isinstance(t, ast.Attribute):
                    if isinstance(t.value, ast.Name) and t.value.id in imported_mod_aliases:
                        mutated.add(t.attr)
                    elif isinstance(t.value, ast.Subscript):
                        mutated.add(t.attr)
                elif isinstance(t, ast.Subscript):
                    cur: ast.AST = t.value
                    while isinstance(cur, ast.Subscript):
                        cur = cur.value
                    if isinstance(cur, ast.Name):
                        mutated.add(cur.id)
        elif isinstance(node, ast.Call):
            if isinstance(node.func, ast.Attribute) and node.func.attr in _MUTATING_CONTAINER_METHODS:
                cur = node.func.value
                while isinstance(cur, ast.Subscript):
                    cur = cur.value
                if isinstance(cur, ast.Name):
                    mutated.add(cur.id)
    return frozenset(mutated)


def _get_module_mutated_globals(target: object, fn_module: str | None) -> frozenset[str] | None:
    """Return module-mutated global names for `target`'s defining source file, or `None` if unreadable."""
    code_obj = getattr(target, "__code__", None)
    filename = getattr(code_obj, "co_filename", None) if isinstance(code_obj, types.CodeType) else None
    if not filename or filename.startswith("<"):
        mod = sys.modules.get(fn_module or "")
        filename = getattr(mod, "__file__", None) if isinstance(mod, types.ModuleType) else None
    if not filename or not isinstance(filename, str) or filename.startswith("<"):
        return None
    try:
        st = os.stat(filename)
    except OSError:
        return None
    return _cached_module_mutated_globals(filename, st.st_mtime_ns, st.st_size)


def _parse_inline_lambda_syntax(code_obj: types.CodeType) -> _ParsedCallableSyntax | None:
    """Recover AST for inline `lambda` expressions whose enclosing line has unbalanced delimiters."""
    if code_obj.co_name != "<lambda>":
        return None
    filename = code_obj.co_filename
    if not filename or filename.startswith("<"):
        return None
    mod_tree = _parse_source_file_ast(filename)
    if mod_tree is None:
        return None
    matches = [
        node
        for node in ast.walk(mod_tree)
        if isinstance(node, ast.Lambda) and getattr(node, "lineno", None) == code_obj.co_firstlineno
    ]
    if not matches:
        return None
    synth_mod = ast.Module(body=[ast.Expr(value=lam) for lam in matches], type_ignores=[])
    return _build_callable_syntax(synth_mod)


def _is_inert_dataclass_const(val: object) -> bool:
    if val is None or isinstance(val, (bool, int)):
        return True
    if isinstance(val, str):
        low = val.lower()
        return "<" not in val and "text/html" not in low and "xhtml" not in low
    if isinstance(val, (frozenset, tuple)):
        return all(_is_inert_dataclass_const(elt) for elt in val)
    return False


def _is_genuine_frozen_stdlib_callable(target: object, co_file: str) -> bool:
    if not (co_file.startswith("<frozen ") and co_file.endswith(">")):
        return False
    mod_name = co_file[len("<frozen "):-1]
    mod = sys.modules.get(mod_name)
    if not isinstance(mod, types.ModuleType):
        return False
    spec = getattr(mod, "__spec__", None)
    loader = getattr(spec, "loader", None)
    loader_cls = loader if isinstance(loader, type) else type(loader)
    if (
        spec is None
        or getattr(spec, "origin", None) != "frozen"
        or loader is None
        or getattr(loader_cls, "__name__", None) != "FrozenImporter"
        or getattr(loader_cls, "__module__", None) not in {"_frozen_importlib", "_frozen_importlib_external"}
    ):
        return False
    return getattr(target, "__globals__", None) is mod.__dict__


@functools.lru_cache(maxsize=4096)
def _cached_code_instructions(code: types.CodeType) -> tuple[dis.Instruction, ...]:
    """Pure immutable cache of disassembled instructions keyed strictly by immutable `types.CodeType`."""
    return tuple(dis.get_instructions(code))


@functools.lru_cache(maxsize=4096)
def _code_synth_scan(code: types.CodeType) -> tuple[bool, frozenset[str]]:
    """Pure immutable bytecode scan for synthesized dataclass/NamedTuple methods."""
    load_globals: set[str] = set()
    for instr in _cached_code_instructions(code):
        if _is_forbidden_synth_instr(instr):
            return (True, frozenset())
        if instr.opname == "LOAD_GLOBAL" and isinstance(instr.argval, str):
            load_globals.add(instr.argval)
    return (False, frozenset(load_globals))


def _is_forbidden_synth_instr(instr: dis.Instruction) -> bool:
    """Reject forbidden bytecode ops in synthesized methods, incl. Python 3.14 `BINARY_OP '[]'` subscript."""
    return instr.opname in _FORBIDDEN_SYNTH_OPCODES or (
        instr.opname == "BINARY_OP" and instr.argrepr == "[]"
    )


def _is_genuine_namedtuple_new(target: object, code: types.CodeType, owner_cls: type) -> bool:
    if getattr(target, "__name__", None) != "__new__":
        return False
    defining_cls: type | None = None
    for base in owner_cls.__mro__:
        own = base.__dict__.get("__new__")
        if own is target or (isinstance(own, staticmethod) and own.__func__ is target):
            defining_cls = base
            break
    if defining_cls is None:
        return False
    nt_fields = defining_cls.__dict__.get("_fields")
    if not isinstance(nt_fields, tuple) or not all(isinstance(f, str) for f in nt_fields):
        return False
    if code.co_filename != "<string>" or code.co_names != ("_tuple_new",) or code.co_freevars != ():
        return False
    if set(code.co_names) & _REFLECTIVE_SYNTH_DUNDERS:
        return False
    if (
        code.co_argcount != 1 + len(nt_fields)
        or code.co_kwonlyargcount != 0
        or (code.co_flags & (inspect.CO_VARARGS | inspect.CO_VARKEYWORDS)) != 0
        or code.co_varnames[: 1 + len(nt_fields)] != ("_cls", *nt_fields)
    ):
        return False
    if not all(_is_inert_dataclass_const(c) for c in code.co_consts):
        return False
    if getattr(target, "__kwdefaults__", None) is not None:
        return False
    t_defaults = getattr(target, "__defaults__", None)
    if t_defaults is not None:
        if not isinstance(t_defaults, tuple) or len(t_defaults) > len(nt_fields):
            return False
        if t_defaults:
            field_defaults = defining_cls.__dict__.get("_field_defaults")
            if type(field_defaults) is not dict:
                return False
            for fname, dval in zip(nt_fields[len(nt_fields) - len(t_defaults):], t_defaults):
                if fname not in field_defaults or field_defaults[fname] is not dval:
                    return False
    fn_globals = getattr(target, "__globals__", None)
    if type(fn_globals) is not dict:
        return False
    if "__builtins__" in fn_globals:
        bval = fn_globals["__builtins__"]
        if not (
            bval is None
            or bval is builtins
            or bval is builtins.__dict__
            or (type(bval) is dict and len(bval) == 0)
        ):
            return False
    if not (
        fn_globals.get("_tuple_new") is tuple.__new__
        and set(fn_globals.keys()) <= {"__builtins__", "__name__", "_tuple_new"}
    ):
        return False
    has_forbidden, load_globals = _code_synth_scan(code)
    if has_forbidden:
        return False
    return load_globals <= {"_tuple_new"}


def _resolve_dataclass_defining_cls(owner_cls: type, target: object, t_name: str) -> type | None:
    """Locate the class in `owner_cls.__mro__` whose own `__dict__` defines synthesized dunder `target`."""
    for base in owner_cls.__mro__:
        own = base.__dict__.get(t_name)
        if own is target:
            return base
        if t_name == "__repr__" and getattr(own, "__wrapped__", None) is target:
            return base
    return None


def _slot_dict_key(cls_name: str, slot_name: str) -> str:
    if slot_name.startswith("__") and not slot_name.endswith("__"):
        stripped = cls_name.lstrip("_")
        if stripped:
            return f"_{stripped}{slot_name}"
    return slot_name


def _is_pre_slots_dataclass_twin(
    candidate: object,
    defining_cls: type,
    target: object,
    code: types.CodeType,
    attr_name: str,
) -> bool:
    """Return True iff `candidate` is CPython 3.12's pre-`_add_slots` class captured by frozen `__setattr__`/`__delattr__`.

    On Python 3.12, `dataclasses._frozen_get_del_attr` synthesizes `__setattr__` and `__delattr__`
    closing over `cls = pre_slots_cls` before `_add_slots` copies `cls.__dict__` into a new
    slotted class without rewriting those `cls` closure cells (Python 3.13+ switched to `__class__`
    and rewrites cells). Verify exact shared dataclass provenance, slot descriptors, target shape,
    and every `candidate.__dict__` value before accepting `candidate`.
    """
    if attr_name not in {"__setattr__", "__delattr__"}:
        return False
    if not (frozenset(code.co_freevars) <= {"cls", "__class__", "FrozenInstanceError"}):
        return False
    if not (set(code.co_names) <= {"type", "super", attr_name}):
        return False
    if getattr(target, "__defaults__", None) is not None or getattr(target, "__kwdefaults__", None) is not None:
        return False
    if not isinstance(candidate, type) or candidate is defining_cls or type(candidate) is not type(defining_cls):
        return False
    if "__slots__" not in defining_cls.__dict__ or "__slots__" in candidate.__dict__:
        return False
    if "__dict__" in defining_cls.__dict__:
        if not (
            isinstance(defining_cls.__dict__["__dict__"], types.GetSetDescriptorType)
            and any("__dict__" in b.__dict__ for b in defining_cls.__mro__[1:])
        ):
            return False
    raw_slots = defining_cls.__dict__.get("__slots__")
    if not isinstance(raw_slots, tuple):
        return False
    for slot_name in raw_slots:
        if not isinstance(slot_name, str) or not slot_name:
            return False
        desc = defining_cls.__dict__.get(_slot_dict_key(defining_cls.__name__, slot_name))
        if slot_name == "__weakref__":
            if not isinstance(desc, types.GetSetDescriptorType):
                return False
        elif not isinstance(desc, types.MemberDescriptorType):
            return False
    if not dataclasses.is_dataclass(candidate):
        return False
    defining_params = defining_cls.__dict__.get("__dataclass_params__")
    if (
        type(defining_params) is not dataclasses._DataclassParams
        or defining_params.frozen is not True
        or defining_params.slots is not True
        or candidate.__dict__.get("__dataclass_params__") is not defining_params
    ):
        return False
    defining_fields = defining_cls.__dict__.get("__dataclass_fields__")
    if type(defining_fields) is not dict or candidate.__dict__.get("__dataclass_fields__") is not defining_fields:
        return False
    if (
        candidate.__name__ != defining_cls.__name__
        or candidate.__qualname__ != defining_cls.__qualname__
        or candidate.__module__ != defining_cls.__module__
        or candidate.__bases__ != defining_cls.__bases__
    ):
        return False
    if candidate.__dict__.get(attr_name) is not target or defining_cls.__dict__.get(attr_name) is not target:
        return False
    for key, val in candidate.__dict__.items():
        if key in {"__dict__", "__weakref__", "_abc_impl"}:
            continue
        if key == "__abstractmethods__":
            def_abs = defining_cls.__dict__.get(key)
            if type(val) is frozenset and type(def_abs) is frozenset and val == def_abs:
                continue
            return False
        if key == "__protocol_attrs__":
            def_pa = defining_cls.__dict__.get(key)
            if (
                type(val) is set
                and type(def_pa) is set
                and val <= def_pa
                and all(isinstance(attr, str) for attr in val)
                and all(isinstance(attr, str) for attr in def_pa)
            ):
                continue
            return False
        if key in defining_fields:
            if key in defining_cls.__dict__ and defining_cls.__dict__[key] is val:
                continue
            def_entry = defining_cls.__dict__.get(key, _MISSING)
            field_obj = defining_fields[key]
            if (
                (def_entry is _MISSING or isinstance(def_entry, types.MemberDescriptorType))
                and field_obj.default is not dataclasses.MISSING
                and val is field_obj.default
            ):
                continue
            return False
        if key not in defining_cls.__dict__ or defining_cls.__dict__[key] is not val:
            return False
    return True


def _is_genuine_dataclass_synth(target: object, code: types.CodeType, owner_cls: type) -> bool:
    t_name = getattr(target, "__name__", None)
    if code.co_filename != "<string>" or t_name not in _ALLOWED_DATACLASS_SYNTH_NAMES:
        return False
    defining_cls = _resolve_dataclass_defining_cls(owner_cls, target, t_name)
    if defining_cls is None:
        return False
    raw_dc_fields = defining_cls.__dict__.get("__dataclass_fields__")
    if type(raw_dc_fields) is not dict or "__dataclass_params__" not in defining_cls.__dict__:
        return False
    dc_fields = tuple(
        f for f in raw_dc_fields.values()
        if isinstance(f, dataclasses.Field) and getattr(f, "_field_type", None) is dataclasses._FIELD
    )
    initvar_fields = tuple(
        f for f in raw_dc_fields.values()
        if isinstance(f, dataclasses.Field) and getattr(f, "_field_type", None) is dataclasses._FIELD_INITVAR
    )
    field_names = {f.name for f in dc_fields}
    if set(code.co_names) & _REFLECTIVE_SYNTH_DUNDERS:
        return False
    if not (set(code.co_names) <= (field_names | _ALLOWED_DATACLASS_CODE_NAMES)):
        return False
    if not all(_is_inert_dataclass_const(c) for c in code.co_consts):
        return False
    allowed_field_defaults = [f.default for f in dc_fields if f.default is not dataclasses.MISSING]
    allowed_field_defaults.extend(
        f.default_factory for f in dc_fields if f.default_factory is not dataclasses.MISSING
    )
    allowed_field_defaults.extend(
        f.default for f in initvar_fields if f.default is not dataclasses.MISSING
    )
    allowed_sentinels = (
        object,
        dataclasses.FrozenInstanceError,
        dataclasses.MISSING,
        getattr(dataclasses, "_HAS_DEFAULT_FACTORY", None),
        defining_cls,
        type(defining_cls),
    )
    t_defaults = getattr(target, "__defaults__", None)
    t_kwdefaults = getattr(target, "__kwdefaults__", None)
    if t_name != "__init__":
        if t_defaults is not None or t_kwdefaults is not None:
            return False
    else:
        default_vals = list(t_defaults or ())
        if isinstance(t_kwdefaults, dict):
            default_vals.extend(t_kwdefaults.values())
        for dval in default_vals:
            if not (
                any(dval is d for d in allowed_field_defaults)
                or any(dval is s for s in allowed_sentinels if s is not None)
            ):
                return False
    closure = getattr(target, "__closure__", None) or ()
    if len(closure) != len(code.co_freevars):
        return False
    for fv_name, cell in zip(code.co_freevars, closure):
        try:
            cval = cell.cell_contents
        except ValueError:
            return False
        if fv_name in _ALLOWED_DATACLASS_FREEVAR_NAMES:
            if not any(cval is s for s in allowed_sentinels if s is not None):
                if not (fv_name == "cls" and _is_pre_slots_dataclass_twin(cval, defining_cls, target, code, t_name)):
                    return False
        elif fv_name.startswith(("_dflt_", "__dataclass_dflt_")):
            if not any(cval is d for d in allowed_field_defaults):
                return False
        elif t_name == "__init__" and fv_name.startswith(("_type_", "__dataclass_type_")):
            if not any(cval is f.type for f in (*dc_fields, *initvar_fields)):
                return False
        else:
            return False
    fn_globals = getattr(target, "__globals__", None)
    if type(fn_globals) is not dict:
        return False
    if "__builtins__" in fn_globals:
        bval = fn_globals["__builtins__"]
        if not (
            bval is None
            or bval is builtins
            or bval is builtins.__dict__
            or (type(bval) is dict and len(bval) == 0)
        ):
            return False
    allowed_globals = _ALLOWED_DATACLASS_GLOBALS_BY_DUNDER.get(t_name, frozenset())
    has_forbidden, load_globals = _code_synth_scan(code)
    if has_forbidden:
        return False
    for name in load_globals:
        if name not in allowed_globals:
            return False
        if name not in fn_globals:
            continue
        gval = fn_globals[name]
        builtin_val = getattr(builtins, name, _MISSING)
        if gval is builtin_val:
            continue
        if not any(gval is s for s in allowed_sentinels if s is not None):
            return False
    return True


def _is_genuine_dataclass_repr_wrapper(target: object, owner_cls: type) -> bool:
    """Return True iff `target` is a genuine stdlib recursive-repr wrapper around a synthesized dataclass `__repr__`.

    Python 3.12 wraps dataclass `__repr__` with `dataclasses._recursive_repr`
    (`dataclasses.py`); Python 3.13+ delegates to `reprlib.recursive_repr`
    (`reprlib.py`). Matching exact `(wrapper_code, module_globals)` identity
    plus closure and inner-synth provenance handles both versions without
    relying on spoofable filename suffixes.
    """
    if not dataclasses.is_dataclass(owner_cls) or not isinstance(target, types.FunctionType):
        return False
    wrapper_code = getattr(target, "__code__", None)
    wrapper_globals = getattr(target, "__globals__", None)
    if not any(
        wrapper_code is stock_code and wrapper_globals is stock_globals
        for stock_code, stock_globals in _STOCK_RECURSIVE_REPR_WRAPPERS
    ):
        return False
    dc_inner = getattr(target, "__wrapped__", None)
    dc_inner_code = getattr(dc_inner, "__code__", None)
    if not isinstance(dc_inner, types.FunctionType) or not isinstance(dc_inner_code, types.CodeType):
        return False
    if getattr(dc_inner, "__qualname__", None) != "__create_fn__.<locals>.__repr__":
        return False
    closure = getattr(target, "__closure__", None) or ()
    if len(closure) != len(wrapper_code.co_freevars):
        return False
    saw_user_function = False
    for fv_name, cell in zip(wrapper_code.co_freevars, closure):
        try:
            cval = cell.cell_contents
        except ValueError:
            return False
        if fv_name == "user_function":
            if cval is not dc_inner:
                return False
            saw_user_function = True
        elif fv_name == "repr_running":
            if type(cval) is not set:
                return False
        elif fv_name == "fillvalue":
            if not isinstance(cval, str) or not _is_inert_dataclass_const(cval):
                return False
        else:
            return False
    if not saw_user_function:
        return False
    return _is_genuine_dataclass_synth(dc_inner, dc_inner_code, owner_cls)


_BUILTIN_OR_DESC_TYPES: frozenset[type] = frozenset({
    types.BuiltinFunctionType,
    types.BuiltinMethodType,
    types.MethodDescriptorType,
    types.WrapperDescriptorType,
    types.GetSetDescriptorType,
    types.MemberDescriptorType,
})
_BUILTIN_OR_DESC_TYPE_NAMES: frozenset[str] = frozenset({
    "builtin_function_or_method",
    "builtin_method",
    "method_descriptor",
    "wrapper_descriptor",
    "getset_descriptor",
    "member_descriptor",
})


def _is_allowed_synthesized_callable(
    target: object,
    bound_self: object | None,
    *,
    memos: _CensusMemos | None = None,
) -> bool:
    """Bounded allowlist of uninspectable callables with verified stdlib/dataclass/NamedTuple provenance."""
    t_type = type(target)
    if t_type in _BUILTIN_OR_DESC_TYPES or t_type.__name__ in _BUILTIN_OR_DESC_TYPE_NAMES:
        return True
    if memos is not None:
        s_key = (id(target), id(bound_self) if bound_self is not None else 0)
        cached = memos.synth_allowed.get(s_key)
        if cached is not None:
            return cached
    code = getattr(target, "__code__", None)
    if not isinstance(code, types.CodeType):
        res = False
    else:
        co_file = code.co_filename or ""
        if _is_genuine_frozen_stdlib_callable(target, co_file):
            res = True
        else:
            owner_cls = (
                bound_self
                if isinstance(bound_self, type)
                else (type(bound_self) if bound_self is not None else None)
            )
            if (
                owner_cls is not None
                and dataclasses.is_dataclass(owner_cls)
                and (
                    _is_genuine_dataclass_synth(target, code, owner_cls)
                    or _is_genuine_dataclass_repr_wrapper(target, owner_cls)
                )
            ):
                res = True
            elif (
                owner_cls is not None
                and issubclass(owner_cls, tuple)
                and hasattr(owner_cls, "_fields")
                and _is_genuine_namedtuple_new(target, code, owner_cls)
            ):
                res = True
            else:
                res = False
    if memos is not None:
        memos.synth_allowed[s_key] = res
        memos._pinned.append(target)
        if bound_self is not None:
            memos._pinned.append(bound_self)
    return res


def _is_dynamic_exec_callable(
    fn: object,
    owner: object | None = None,
    *,
    memos: _CensusMemos | None = None,
) -> bool:
    """Return True for `exec`/`eval`/`compile`-synthesized functions outside the provenance-verified allowlist."""
    ft = type(fn)
    if ft is types.FunctionType:
        raw = fn
    elif ft is types.MethodType:
        raw = fn.__func__
    elif inspect.isfunction(fn):
        raw = fn
    elif inspect.ismethod(fn):
        raw = fn.__func__
    else:
        return False
    code = getattr(raw, "__code__", None)
    co_file = getattr(code, "co_filename", None)
    if not co_file or co_file[0] != "<":
        return False
    return not _is_allowed_synthesized_callable(raw, owner, memos=memos)


@functools.lru_cache(maxsize=4096)
def _parse_callable_syntax_cached(src_obj: object) -> tuple[_ParsedCallableSyntax | None, str | None]:
    try:
        source = textwrap.dedent(inspect.getsource(src_obj))
        tree = ast.parse(source)
        return _build_callable_syntax(tree), None
    except SyntaxError as exc:
        if isinstance(src_obj, types.CodeType):
            lam_syntax = _parse_inline_lambda_syntax(src_obj)
            if lam_syntax is not None:
                return lam_syntax, None
        return None, f"{type(exc).__name__}: {exc}"
    except (OSError, TypeError) as exc:
        return None, f"{type(exc).__name__}: {exc}"


def _parse_callable_syntax(target: object) -> tuple[_ParsedCallableSyntax | None, str | None]:
    # Pass `target.__code__` when present so `inspect.getsource()` does NOT call
    # `inspect.unwrap()` and discard `@functools.wraps(fn)` decorator wrapper source,
    # and so closures/instances sharing one immutable code object share one parse.
    src_obj = getattr(target, "__code__", target)
    try:
        hash(src_obj)
    except TypeError:
        try:
            source = textwrap.dedent(inspect.getsource(src_obj))
            return _build_callable_syntax(ast.parse(source)), None
        except (OSError, TypeError, SyntaxError) as exc:
            return None, f"{type(exc).__name__}: {exc}"
    return _parse_callable_syntax_cached(src_obj)


def _parse_callable_ast(target: object) -> tuple[ast.AST | None, str | None]:
    syntax, err = _parse_callable_syntax(target)
    return (syntax.tree if syntax is not None else None), err


def _iter_target_nodes(node: ast.AST) -> Iterator[ast.AST]:
    if isinstance(node, (ast.Tuple, ast.List)):
        for elt in node.elts:
            yield from _iter_target_nodes(elt)
    elif isinstance(node, ast.Starred):
        yield from _iter_target_nodes(node.value)
    else:
        yield node


def _extract_possible_targets(expr: ast.AST, env: dict[str, object]) -> list[object]:
    if isinstance(expr, ast.IfExp):
        return _extract_possible_targets(expr.body, env) + _extract_possible_targets(expr.orelse, env)
    resolved = _resolve_ast_target(expr, env)
    return [resolved] if resolved is not None else []


def _extract_assignment_pairs(lhs: ast.AST, rhs: ast.AST) -> Iterator[tuple[str, ast.AST]]:
    """Pair simple, chained, and statically unpacked assignment targets with their RHS expressions."""
    if isinstance(lhs, ast.Name):
        yield (lhs.id, rhs)
        return
    if (
        isinstance(lhs, (ast.Tuple, ast.List))
        and isinstance(rhs, (ast.Tuple, ast.List))
        and len(lhs.elts) == len(rhs.elts)
        and not any(isinstance(elt, ast.Starred) for elt in lhs.elts)
        and not any(isinstance(elt, ast.Starred) for elt in rhs.elts)
    ):
        for l_elt, r_elt in zip(lhs.elts, rhs.elts):
            yield from _extract_assignment_pairs(l_elt, r_elt)


def _is_header_container_expr(expr: ast.AST, header_alias_names: set[str] | frozenset[str]) -> bool:
    if isinstance(expr, ast.Name) and expr.id in header_alias_names:
        return True
    if isinstance(expr, ast.Subscript) and _is_header_container_expr(expr.value, header_alias_names):
        return True
    if isinstance(expr, ast.Attribute):
        if expr.attr in {"headers", "raw_headers"}:
            return True
        if expr.attr in {"raw", "_list"} and _is_header_container_expr(expr.value, header_alias_names):
            return True
    return False


def _expr_contains_header_container(expr: ast.AST, header_alias_names: set[str] | frozenset[str]) -> bool:
    return any(_is_header_container_expr(sub, header_alias_names) for sub in ast.walk(expr))


def _collect_symbol_env(
    target: object,
    tree: ast.AST,
    *,
    bound_self: object | None = None,
    syntax: _ParsedCallableSyntax | None = None,
    attr_log: list[tuple[object, str, object]] | None = None,
) -> tuple[
    dict[str, object],
    dict[str, str],
    dict[str, ast.AST],
    dict[str, list[object]],
    dict[str, bool],
    frozenset[str],
]:
    """Collect globals, closure cells, bound `self`/`cls`, local imports, single-assigned locals, and local classes."""
    if syntax is None:
        syntax = _build_callable_syntax(tree)

    raw_globals = getattr(target, "__globals__", None)
    if not isinstance(raw_globals, dict) and isinstance(target, type):
        t_mod = sys.modules.get(getattr(target, "__module__", "") or "")
        if t_mod is not None:
            raw_globals = getattr(t_mod, "__dict__", None)
    base_globals: dict[str, object] = raw_globals if isinstance(raw_globals, dict) else {}
    env: dict[str, object] = dict(base_globals)
    local_import_names: dict[str, str] = {}
    local_ast_bindings: dict[str, ast.AST] = {}
    possible_values: dict[str, list[object]] = {}
    local_response_classes: dict[str, bool] = {}

    code = getattr(target, "__code__", None)
    closure = getattr(target, "__closure__", None)
    closure_map: dict[str, object] = {}
    if code is not None and closure is not None:
        for var_name, cell in zip(code.co_freevars, closure):
            try:
                cval = cell.cell_contents
            except ValueError:
                pass
            else:
                env[var_name] = cval
                closure_map[var_name] = cval

    def _get_initial(name: str) -> object:
        if name in closure_map:
            return closure_map[name]
        return base_globals.get(name, _MISSING)

    # Shadow top-level function parameter names in `env` with `_LOCAL_SHADOW_SENTINEL` so
    # parameters never spoof a module global or builtin, then bind `self`/`cls` when unwrapping.
    for p_name in syntax.all_param_names:
        env[p_name] = _LOCAL_SHADOW_SENTINEL
    if bound_self is not None and syntax.first_pos_param is not None:
        env[syntax.first_pos_param] = bound_self

    def _apply_import_nodes(import_nodes: tuple[ast.Import | ast.ImportFrom, ...], *, is_nested: bool) -> None:
        fn_module = getattr(target, "__module__", None) or ""
        gdict_pkg = (getattr(target, "__globals__", None) or {}).get("__package__")
        package = gdict_pkg if isinstance(gdict_pkg, str) and gdict_pkg else (
            fn_module.rsplit(".", 1)[0] if "." in fn_module else fn_module
        )
        for node in import_nodes:
            if isinstance(node, ast.Import):
                for alias in node.names:
                    bound = alias.asname or alias.name.split(".", 1)[0]
                    if not is_nested:
                        local_import_names[bound] = alias.name
                    try:
                        if "." in alias.name:
                            try:
                                importlib.import_module(alias.name)
                            except Exception:  # noqa: BLE001
                                pass
                        mod_name = alias.name if alias.asname else alias.name.split(".", 1)[0]
                        imp_mod = importlib.import_module(mod_name)
                    except Exception:  # noqa: BLE001 — fall back to symbolic name tracking
                        imp_mod = _LOCAL_SHADOW_SENTINEL
                    if is_nested or bound in syntax.global_or_nonlocal_names or bound in syntax.invalidated_names:
                        if imp_mod is not _LOCAL_SHADOW_SENTINEL and imp_mod is not None:
                            bucket = possible_values.setdefault(bound, [])
                            if all(imp_mod is not existing for existing in bucket):
                                bucket.append(imp_mod)
                    if not is_nested and bound not in syntax.global_or_nonlocal_names:
                        env[bound] = imp_mod
            elif isinstance(node, ast.ImportFrom):
                mod_name = node.module or ""
                if node.level:
                    rel_prefix = "." * node.level + mod_name
                    try:
                        resolved_mod = importlib.import_module(rel_prefix, package=package)
                    except Exception:  # noqa: BLE001
                        resolved_mod = None
                else:
                    try:
                        resolved_mod = importlib.import_module(mod_name) if mod_name else None
                    except Exception:  # noqa: BLE001
                        resolved_mod = None
                for alias in node.names:
                    if alias.name == "*":
                        continue
                    bound = alias.asname or alias.name
                    if not is_nested:
                        local_import_names[bound] = alias.name
                    imp_val: object = _LOCAL_SHADOW_SENTINEL
                    if resolved_mod is not None:
                        got = getattr(resolved_mod, alias.name, _MISSING)
                        if got is _MISSING:
                            got = sys.modules.get(f"{resolved_mod.__name__}.{alias.name}", _MISSING)
                        if attr_log is not None:
                            attr_log.append((resolved_mod, alias.name, got))
                        imp_val = got if got is not _MISSING else _LOCAL_SHADOW_SENTINEL
                    if is_nested or bound in syntax.global_or_nonlocal_names or bound in syntax.invalidated_names:
                        if imp_val is not _LOCAL_SHADOW_SENTINEL and imp_val is not None:
                            bucket = possible_values.setdefault(bound, [])
                            if all(imp_val is not existing for existing in bucket):
                                bucket.append(imp_val)
                    if not is_nested and bound not in syntax.global_or_nonlocal_names:
                        env[bound] = imp_val

    if syntax.imports:
        _apply_import_nodes(syntax.imports, is_nested=False)
    if syntax.nested_imports:
        _apply_import_nodes(syntax.nested_imports, is_nested=True)

    # Populate single-assigned, non-mutated local bindings via a fixed-point loop so BFS order
    # in `ast.walk` never leaves chained aliases unresolved, and accumulate `possible_values`
    # across all assignments (including chained/walrus/multiply-assigned/nested targets).
    # Bind `_LOCAL_SHADOW_SENTINEL` ONLY for names bound in the function's own lexical scope
    # (never nested def/class/comprehension scopes or `global`/`nonlocal` declarations).
    invalidated = syntax.invalidated_names
    if syntax.raw_assignments or syntax.nested_assignments or syntax.class_defs:
        alias_env: dict[str, object] = dict(env)
        for local_name in syntax.local_bound_names:
            if bound_self is not None and local_name == syntax.first_pos_param:
                continue
            if local_name in local_import_names and local_name not in invalidated:
                continue
            alias_env[local_name] = _LOCAL_SHADOW_SENTINEL
    else:
        alias_env = env
    if syntax.raw_assignments:
        fp_changed = True
        while fp_changed:
            fp_changed = False
            for name, val_expr in syntax.raw_assignments:
                for cand in _extract_possible_targets(val_expr, alias_env):
                    bucket = possible_values.setdefault(name, [])
                    if all(cand is not existing for existing in bucket):
                        bucket.append(cand)
                        fp_changed = True
                if name in invalidated or name in syntax.global_or_nonlocal_names:
                    continue
                resolved_rhs = _resolve_ast_target(val_expr, alias_env, attr_log=attr_log)
                if resolved_rhs is not None and (name not in alias_env or alias_env[name] is not resolved_rhs):
                    alias_env[name] = resolved_rhs
                    fp_changed = True
                elif isinstance(val_expr, ast.Constant) and (
                    name not in alias_env or alias_env[name] is _LOCAL_SHADOW_SENTINEL
                ):
                    alias_env[name] = val_expr.value
                    fp_changed = True
        for name, val_expr in syntax.raw_assignments:
            if name in invalidated or name in syntax.global_or_nonlocal_names:
                continue
            local_ast_bindings[name] = val_expr
            env[name] = alias_env.get(name, _LOCAL_SHADOW_SENTINEL)
    if syntax.nested_assignments:
        for name, val_expr in syntax.nested_assignments:
            for cand in _extract_possible_targets(val_expr, alias_env):
                bucket = possible_values.setdefault(name, [])
                if all(cand is not existing for existing in bucket):
                    bucket.append(cand)
    for name in invalidated:
        outer_val = _get_initial(name)
        if name in syntax.global_or_nonlocal_names:
            if outer_val is not _MISSING and outer_val is not None and outer_val is not _LOCAL_SHADOW_SENTINEL:
                bucket = possible_values.setdefault(name, [])
                if all(outer_val is not existing for existing in bucket):
                    bucket.append(outer_val)
            continue
        if (
            outer_val is not _MISSING
            and name not in syntax.all_param_names
            and outer_val is not _LOCAL_SHADOW_SENTINEL
            and outer_val is not None
        ):
            bucket = possible_values.setdefault(name, [])
            if all(outer_val is not existing for existing in bucket):
                bucket.append(outer_val)
        local_ast_bindings.pop(name, None)
        env[name] = _LOCAL_SHADOW_SENTINEL
    for local_name in syntax.local_bound_names:
        if bound_self is not None and local_name == syntax.first_pos_param:
            continue
        if local_name not in local_ast_bindings and local_name not in local_import_names:
            outer_val = _get_initial(local_name)
            if (
                outer_val is not _MISSING
                and local_name not in syntax.all_param_names
                and outer_val is not _LOCAL_SHADOW_SENTINEL
                and outer_val is not None
            ):
                bucket = possible_values.setdefault(local_name, [])
                if all(outer_val is not existing for existing in bucket):
                    bucket.append(outer_val)
            env[local_name] = _LOCAL_SHADOW_SENTINEL

    # Inspect local `class` definitions for any subclass of `Response` (fail closed on all
    # custom/local Response subclasses, matching `_ALLOWED_BUILTIN_RESPONSE_CLASSES`).
    if syntax.class_defs:
        cls_changed = True
        while cls_changed:
            cls_changed = False
            for cls_node in syntax.class_defs:
                if cls_node.name in local_response_classes:
                    continue
                is_resp_sub = False
                for base in cls_node.bases:
                    base_raw = base.attr if isinstance(base, ast.Attribute) else (
                        base.id if isinstance(base, ast.Name) else None
                    )
                    base_canon = local_import_names.get(base_raw, base_raw) if base_raw else None
                    base_obj = _resolve_ast_target(base, alias_env, attr_log=attr_log)
                    if (
                        (isinstance(base_obj, type) and issubclass(base_obj, (Response, StarletteHTTPException)))
                        or base_canon in _RESPONSE_CLASS_NAMES_ALL
                        or base_canon in {"HTTPException", "StarletteHTTPException"}
                        or (isinstance(base, ast.Name) and base.id in local_response_classes)
                    ):
                        is_resp_sub = True
                        break
                if not is_resp_sub:
                    continue
                local_response_classes[cls_node.name] = True
                cls_changed = True

    return env, local_import_names, local_ast_bindings, possible_values, local_response_classes, syntax.header_alias_names


def _resolve_const_str(
    expr: ast.AST | None,
    env: dict[str, object],
    local_ast: dict[str, ast.AST],
    *,
    seen_names: frozenset[str] = frozenset(),
    mutated_globals: frozenset[str] = frozenset(),
) -> tuple[bool, str | None]:
    """Return `(is_literal_or_none, value)` for a media_type or header value expression."""
    if expr is None:
        return (True, None)
    if isinstance(expr, ast.Constant):
        if expr.value is None or type(expr.value) is str:
            return (True, expr.value)
        return (False, None)
    if isinstance(expr, ast.Name):
        if expr.id in seen_names:
            return (False, None)
        if expr.id in local_ast and local_ast[expr.id] is not expr:
            return _resolve_const_str(
                local_ast[expr.id],
                env,
                local_ast,
                seen_names=seen_names | {expr.id},
                mutated_globals=mutated_globals,
            )
        if expr.id in mutated_globals:
            return (False, None)
        if expr.id in env:
            val = env[expr.id]
            if val is None or type(val) is str:
                return (True, val)
    return (False, None)


def _resolve_const_body(
    expr: ast.AST | None,
    env: dict[str, object],
    local_ast: dict[str, ast.AST],
    *,
    seen_names: frozenset[str] = frozenset(),
    mutated_globals: frozenset[str] = frozenset(),
) -> tuple[bool, str | bytes | None]:
    """Return `(is_static_body, value)` only when `expr` resolves statically to exact `str` or `bytes`."""
    if expr is None:
        return (False, None)
    if isinstance(expr, ast.Constant):
        if type(expr.value) in (str, bytes):
            return (True, expr.value)
        return (False, None)
    if isinstance(expr, ast.Name):
        if expr.id in seen_names:
            return (False, None)
        if expr.id in local_ast and local_ast[expr.id] is not expr:
            return _resolve_const_body(
                local_ast[expr.id],
                env,
                local_ast,
                seen_names=seen_names | {expr.id},
                mutated_globals=mutated_globals,
            )
        if expr.id in mutated_globals:
            return (False, None)
        if expr.id in env:
            val = env[expr.id]
            if type(val) in (str, bytes):
                return (True, val)
    return (False, None)


def _extract_static_response_body(
    call_args: list[ast.AST],
    call_keywords: list[ast.keyword],
    env: dict[str, object],
    local_ast: dict[str, ast.AST],
    *,
    partial_args: tuple[object, ...] = (),
    partial_keywords: dict[str, object] | None = None,
    mutated_globals: frozenset[str] = frozenset(),
) -> tuple[bool, str | bytes | None]:
    """Return `(True, body)` only when exact `Response` content resolves statically to exact `str` or `bytes`."""
    p_kw = partial_keywords or {}
    has_kw_content = any(kw.arg == "content" for kw in call_keywords)
    if partial_args:
        if has_kw_content:
            return (False, None)
        val = partial_args[0]
        if type(val) in (str, bytes):
            return (True, val)
        return (False, None)
    for kw in reversed(call_keywords):
        if kw.arg == "content":
            if call_args and not isinstance(call_args[0], ast.Starred):
                return (False, None)
            return _resolve_const_body(kw.value, env, local_ast, mutated_globals=mutated_globals)
    if "content" in p_kw:
        if call_args:
            return (False, None)
        val = p_kw["content"]
        if type(val) in (str, bytes):
            return (True, val)
        return (False, None)
    content_present, content_expr = _extract_call_arg(call_args, [], "content", 0)
    if not content_present or content_expr is None:
        return (False, None)
    return _resolve_const_body(content_expr, env, local_ast, mutated_globals=mutated_globals)


def _runtime_headers_imply_html(
    val: object,
    *,
    has_static_body: bool = False,
    static_body: object = None,
    allow_mutable: bool = True,
) -> bool:
    """Return True unless runtime `val` is proven free of HTML/broad/empty/XHTML-XML `content-type`."""
    if val is None:
        return False
    val_type = type(val)
    if allow_mutable and val_type in (Headers, MutableHeaders):
        for k, v in val.items():
            if type(k) is not str or type(v) is not str:
                return True
            if k.strip().lower() == "content-type" and _is_unsafe_media_for_content(
                v, has_static_body=has_static_body, static_body=static_body
            ):
                return True
        return False
    if allow_mutable and val_type is dict:
        for k, v in val.items():
            if type(k) is not str:
                return True
            if k.strip().lower() == "content-type":
                if type(v) is not str or _is_unsafe_media_for_content(
                    v, has_static_body=has_static_body, static_body=static_body
                ):
                    return True
        return False
    if val_type is tuple or (allow_mutable and val_type is list):
        allowed_pair_types = (list, tuple) if allow_mutable else (tuple,)
        for item in val:
            if not (type(item) in allowed_pair_types and len(item) == 2):
                return True
            k, v = item
            if type(k) is bytes:
                k = k.decode("latin-1", errors="replace")
            if type(v) is bytes:
                v = v.decode("latin-1", errors="replace")
            if type(k) is not str:
                return True
            if k.strip().lower() == "content-type":
                if type(v) is not str or _is_unsafe_media_for_content(
                    v, has_static_body=has_static_body, static_body=static_body
                ):
                    return True
        return False
    return True


def _is_immutable_header_ast(expr: ast.AST) -> bool:
    """Return True only for `None` or a `tuple` of 2-`tuple` `str`/`bytes` literal pairs."""
    if isinstance(expr, ast.Constant) and expr.value is None:
        return True
    if isinstance(expr, ast.Tuple):
        return all(
            isinstance(elt, ast.Tuple)
            and len(elt.elts) == 2
            and all(isinstance(p, ast.Constant) and type(p.value) in (str, bytes) for p in elt.elts)
            for elt in expr.elts
        )
    return False


def _headers_ast_implies_html(
    expr: ast.AST | None,
    env: dict[str, object],
    local_ast: dict[str, ast.AST],
    *,
    seen_names: frozenset[str] = frozenset(),
    has_static_body: bool = False,
    static_body: object = None,
    mutated_globals: frozenset[str] = frozenset(),
    name_load_counts: Mapping[str, int] | None = None,
) -> bool:
    """Fail closed: return True whenever non-None `headers` is not statically proven free of HTML/broad/XHTML-XML content-type."""
    if expr is None:
        return False
    if isinstance(expr, ast.Constant) and expr.value is None:
        return False
    if isinstance(expr, ast.Name):
        if expr.id in seen_names:
            return True
        if expr.id in local_ast and local_ast[expr.id] is not expr:
            rhs_hdr = local_ast[expr.id]
            # Structural invariant: any local mutable header variable with >1 `ast.Load` anywhere in
            # the callable AST can be aliased or mutated (via helper, lambda, loop, closure, etc.) -> fail closed.
            if (
                name_load_counts is not None
                and name_load_counts.get(expr.id, 0) > 1
                and not _is_immutable_header_ast(rhs_hdr)
            ):
                return True
            return _headers_ast_implies_html(
                rhs_hdr,
                env,
                local_ast,
                seen_names=seen_names | {expr.id},
                has_static_body=has_static_body,
                static_body=static_body,
                mutated_globals=mutated_globals,
                name_load_counts=name_load_counts,
            )
        if expr.id in mutated_globals:
            return True
        if expr.id in env:
            return _runtime_headers_imply_html(
                env[expr.id],
                has_static_body=has_static_body,
                static_body=static_body,
                allow_mutable=False,
            )
        return True
    if isinstance(expr, ast.Dict):
        for key_node, val_node in zip(expr.keys, expr.values):
            if key_node is None:
                if _headers_ast_implies_html(
                    val_node,
                    env,
                    local_ast,
                    seen_names=seen_names,
                    has_static_body=has_static_body,
                    static_body=static_body,
                    mutated_globals=mutated_globals,
                    name_load_counts=name_load_counts,
                ):
                    return True
                continue
            ok_k, k_val = _resolve_const_str(key_node, env, local_ast, mutated_globals=mutated_globals)
            if not ok_k or not isinstance(k_val, str):
                return True
            if k_val.strip().lower() == "content-type":
                ok_v, v_val = _resolve_const_str(val_node, env, local_ast, mutated_globals=mutated_globals)
                if not ok_v or not isinstance(v_val, str) or _is_unsafe_media_for_content(
                    v_val, has_static_body=has_static_body, static_body=static_body
                ):
                    return True
        return False
    if isinstance(expr, (ast.List, ast.Tuple)):
        for elt in expr.elts:
            if not (isinstance(elt, (ast.List, ast.Tuple)) and len(elt.elts) == 2):
                return True
            ok_k, k_val = _resolve_const_str(elt.elts[0], env, local_ast, mutated_globals=mutated_globals)
            if not ok_k or not isinstance(k_val, str):
                return True
            if k_val.strip().lower() == "content-type":
                ok_v, v_val = _resolve_const_str(elt.elts[1], env, local_ast, mutated_globals=mutated_globals)
                if not ok_v or not isinstance(v_val, str) or _is_unsafe_media_for_content(
                    v_val, has_static_body=has_static_body, static_body=static_body
                ):
                    return True
        return False
    if isinstance(expr, ast.IfExp):
        return (
            _headers_ast_implies_html(
                expr.body,
                env,
                local_ast,
                seen_names=seen_names,
                has_static_body=has_static_body,
                static_body=static_body,
                mutated_globals=mutated_globals,
                name_load_counts=name_load_counts,
            )
            or _headers_ast_implies_html(
                expr.orelse,
                env,
                local_ast,
                seen_names=seen_names,
                has_static_body=has_static_body,
                static_body=static_body,
                mutated_globals=mutated_globals,
                name_load_counts=name_load_counts,
            )
        )
    if isinstance(expr, ast.BinOp) and isinstance(expr.op, ast.BitOr):
        return _headers_ast_implies_html(
            expr.left,
            env,
            local_ast,
            seen_names=seen_names,
            has_static_body=has_static_body,
            static_body=static_body,
            mutated_globals=mutated_globals,
            name_load_counts=name_load_counts,
        ) or _headers_ast_implies_html(
            expr.right,
            env,
            local_ast,
            seen_names=seen_names,
            has_static_body=has_static_body,
            static_body=static_body,
            mutated_globals=mutated_globals,
            name_load_counts=name_load_counts,
        )
    if isinstance(expr, ast.Call):
        call_target = _resolve_ast_target(expr.func, env)
        if call_target is dict:
            for arg in expr.args:
                if isinstance(arg, ast.Starred):
                    return True
                if _headers_ast_implies_html(
                    arg,
                    env,
                    local_ast,
                    seen_names=seen_names,
                    has_static_body=has_static_body,
                    static_body=static_body,
                    mutated_globals=mutated_globals,
                    name_load_counts=name_load_counts,
                ):
                    return True
            for kw in expr.keywords:
                if kw.arg is None:
                    if _headers_ast_implies_html(
                        kw.value,
                        env,
                        local_ast,
                        seen_names=seen_names,
                        has_static_body=has_static_body,
                        static_body=static_body,
                        mutated_globals=mutated_globals,
                        name_load_counts=name_load_counts,
                    ):
                        return True
                elif kw.arg.replace("_", "-").lower() == "content-type":
                    ok_v, v_val = _resolve_const_str(kw.value, env, local_ast, mutated_globals=mutated_globals)
                    if not ok_v or not isinstance(v_val, str) or _is_unsafe_media_for_content(
                        v_val, has_static_body=has_static_body, static_body=static_body
                    ):
                        return True
            return False
        if call_target in (Headers, MutableHeaders):
            if any(isinstance(a, ast.Starred) for a in expr.args) or any(kw.arg is None for kw in expr.keywords):
                return True
            # Starlette Headers(headers=None, raw=None, scope=None)
            if len(expr.args) > 1:
                for extra_arg in expr.args[1:]:
                    if not (isinstance(extra_arg, ast.Constant) and extra_arg.value is None):
                        return True
            if expr.args:
                if _headers_ast_implies_html(
                    expr.args[0],
                    env,
                    local_ast,
                    seen_names=seen_names,
                    has_static_body=has_static_body,
                    static_body=static_body,
                    mutated_globals=mutated_globals,
                    name_load_counts=name_load_counts,
                ):
                    return True
            for kw in expr.keywords:
                if kw.arg == "headers":
                    if _headers_ast_implies_html(
                        kw.value,
                        env,
                        local_ast,
                        seen_names=seen_names,
                        has_static_body=has_static_body,
                        static_body=static_body,
                        mutated_globals=mutated_globals,
                        name_load_counts=name_load_counts,
                    ):
                        return True
                elif kw.arg in {"raw", "scope"}:
                    if not (isinstance(kw.value, ast.Constant) and kw.value.value is None):
                        return True
                else:
                    return True
            return False
        return True
    return True


def _response_param_positions(
    resolved: object,
    func_name: str | None,
    *,
    force_response_check: bool = False,
) -> tuple[int | None, int | None]:
    """Return `(headers_pos, media_type_pos)` (0-based excluding `self`) for a Response constructor."""
    if isinstance(resolved, type) and issubclass(resolved, Response):
        sig = _safe_signature(resolved)
        if sig is not None:
            params = [
                p for p in sig.parameters.values()
                if p.kind in (inspect.Parameter.POSITIONAL_ONLY, inspect.Parameter.POSITIONAL_OR_KEYWORD)
            ]
            names = [p.name for p in params]
            return (
                names.index("headers") if "headers" in names else None,
                names.index("media_type") if "media_type" in names else None,
            )
    if force_response_check or func_name in {"Response", "JSONResponse", "StreamingResponse", "FileResponse"}:
        return (2, 3)
    return (None, None)


def _extract_call_arg(
    call_args: list[ast.AST],
    call_keywords: list[ast.keyword],
    kw_name: str,
    pos_index: int | None,
) -> tuple[bool, ast.AST | None]:
    """Return `(present, expr)` from keyword or positional arguments."""
    for kw in reversed(call_keywords):
        if kw.arg == kw_name:
            return (True, kw.value)
    if pos_index is not None and pos_index >= 0:
        # Stop positional mapping before any starred argument.
        pos_args: list[ast.AST] = []
        for arg in call_args:
            if isinstance(arg, ast.Starred):
                break
            pos_args.append(arg)
        if pos_index < len(pos_args):
            return (True, pos_args[pos_index])
    return (False, None)


def _is_partial_call_expr(
    expr: ast.AST,
    env: dict[str, object],
    local_import_names: dict[str, str],
) -> bool:
    if not isinstance(expr, ast.Call):
        return False
    raw = expr.func.attr if isinstance(expr.func, ast.Attribute) else (
        expr.func.id if isinstance(expr.func, ast.Name) else None
    )
    canon = local_import_names.get(raw, raw) if raw else None
    resolved = _resolve_ast_target(expr.func, env)
    return resolved is functools.partial or canon == "partial"


def _unwrap_ast_partial_call(
    node: ast.Call,
    env: dict[str, object],
    local_ast: dict[str, ast.AST],
    local_import_names: dict[str, str],
) -> tuple[ast.AST, list[ast.AST], list[ast.keyword]]:
    """Unwrap inline or local-aliased `functools.partial(...)` call chains."""
    func_expr: ast.AST = node.func
    if type(func_expr) is ast.Attribute or (type(func_expr) is ast.Name and func_expr.id not in local_ast):
        return func_expr, node.args, node.keywords
    combined_args: list[ast.AST] = list(node.args)
    combined_keywords: list[ast.keyword] = list(node.keywords)
    seen_ids: set[int] = set()
    while id(func_expr) not in seen_ids:
        seen_ids.add(id(func_expr))
        candidate = func_expr
        if isinstance(candidate, ast.Name) and candidate.id in local_ast:
            bound = local_ast[candidate.id]
            if _is_partial_call_expr(bound, env, local_import_names):
                candidate = bound
        if _is_partial_call_expr(candidate, env, local_import_names):
            assert isinstance(candidate, ast.Call)
            if not candidate.args or isinstance(candidate.args[0], ast.Starred):
                break
            func_expr = candidate.args[0]
            combined_args = list(candidate.args[1:]) + combined_args
            combined_keywords = list(candidate.keywords) + combined_keywords
            continue
        break
    return func_expr, combined_args, combined_keywords


def _check_http_exception_call(
    resolved: object,
    canonical_name: str | None,
    call_args: list[ast.AST],
    call_keywords: list[ast.keyword],
    env: dict[str, object],
    local_ast: dict[str, ast.AST],
    *,
    partial_args: tuple[object, ...] = (),
    partial_keywords: dict[str, object] | None = None,
    mutated_globals: frozenset[str] = frozenset(),
    name_load_counts: Mapping[str, int] | None = None,
) -> bool:
    """Return True if an `HTTPException` call can carry HTML/broad `content-type` headers."""
    is_http_exc_cls = isinstance(resolved, type) and issubclass(resolved, StarletteHTTPException)
    # Fail closed on custom HTTPException subclasses outside exact built-ins (mirroring Response).
    if is_http_exc_cls and resolved not in _ALLOWED_BUILTIN_HTTP_EXCEPTION_CLASSES:
        return True
    is_http_exc = is_http_exc_cls or canonical_name in {"HTTPException", "StarletteHTTPException"}
    if not is_http_exc:
        return False
    p_kw = partial_keywords or {}
    has_starred = any(isinstance(a, ast.Starred) for a in call_args) or any(
        kw.arg is None for kw in call_keywords
    )
    if has_starred:
        return True
    headers_pos: int | None = 2
    if isinstance(resolved, type) and issubclass(resolved, StarletteHTTPException):
        sig = _safe_signature(resolved)
        if sig is not None:
            params = [
                p for p in sig.parameters.values()
                if p.kind in (inspect.Parameter.POSITIONAL_ONLY, inspect.Parameter.POSITIONAL_OR_KEYWORD)
            ]
            names = [p.name for p in params]
            headers_pos = names.index("headers") if "headers" in names else None
    shifted_hdr_pos = (headers_pos - len(partial_args)) if headers_pos is not None else None
    hdr_present, hdr_expr = _extract_call_arg(call_args, call_keywords, "headers", shifted_hdr_pos)
    if hdr_present and _headers_ast_implies_html(
        hdr_expr, env, local_ast, mutated_globals=mutated_globals, name_load_counts=name_load_counts
    ):
        return True
    if "headers" in p_kw and _runtime_headers_imply_html(p_kw["headers"], allow_mutable=False):
        return True
    if headers_pos is not None and headers_pos < len(partial_args):
        if _runtime_headers_imply_html(partial_args[headers_pos], allow_mutable=False):
            return True
    return False


def _is_static_empty_content(
    expr: ast.AST,
    env: dict[str, object],
    local_ast: dict[str, ast.AST],
    *,
    mutated_globals: frozenset[str] = frozenset(),
) -> bool:
    if isinstance(expr, ast.Constant) and expr.value in (None, "", b""):
        return True
    ok, val = _resolve_const_str(expr, env, local_ast, mutated_globals=mutated_globals)
    if ok and val in (None, ""):
        return True
    if (
        isinstance(expr, ast.Name)
        and expr.id not in local_ast
        and expr.id not in mutated_globals
        and expr.id in env
        and env[expr.id] in (None, "", b"")
    ):
        return True
    return False


def _call_carries_nonempty_content(
    call_args: list[ast.AST],
    call_keywords: list[ast.keyword],
    env: dict[str, object],
    local_ast: dict[str, ast.AST],
    *,
    partial_args: tuple[object, ...] = (),
    partial_keywords: dict[str, object] | None = None,
    mutated_globals: frozenset[str] = frozenset(),
) -> bool:
    p_kw = partial_keywords or {}
    if partial_args:
        return partial_args[0] not in (None, "", b"")
    # Call-site keyword `content=...` overrides `partial_keywords["content"]` in Python.
    for kw in reversed(call_keywords):
        if kw.arg == "content":
            return not _is_static_empty_content(kw.value, env, local_ast, mutated_globals=mutated_globals)
    if "content" in p_kw:
        return p_kw["content"] not in (None, "", b"")
    content_present, content_expr = _extract_call_arg(call_args, [], "content", 0)
    if not content_present or content_expr is None:
        return False
    return not _is_static_empty_content(content_expr, env, local_ast, mutated_globals=mutated_globals)


def _partial_wraps_unpinned_response(
    p_base: object,
    p_args: tuple[object, ...],
    p_kw: dict[str, object],
) -> bool:
    """Fail closed on referenced `functools.partial` wrapping HTML-capable or unpinned `Response` classes."""
    if not (isinstance(p_base, type) and issubclass(p_base, (Response, StarletteHTTPException))):
        return False
    if issubclass(p_base, Response) and p_base not in _ALLOWED_BUILTIN_RESPONSE_CLASSES:
        return True
    if issubclass(p_base, StarletteHTTPException) and p_base not in _ALLOWED_BUILTIN_HTTP_EXCEPTION_CLASSES:
        return True
    if p_base in _UNPINNED_RESPONSE_VALUE_CLASSES:
        _, media_pos = _response_param_positions(p_base, p_base.__name__)
        p_mt_present = False
        p_mt_val: object = None
        if "media_type" in p_kw:
            p_mt_present = True
            p_mt_val = p_kw["media_type"]
        elif media_pos is not None and media_pos < len(p_args):
            p_mt_present = True
            p_mt_val = p_args[media_pos]
        if not p_mt_present or _is_unsafe_or_empty_media(p_mt_val):
            return True
    return False


def _check_response_call(
    resolved: object,
    canonical_name: str | None,
    call_args: list[ast.AST],
    call_keywords: list[ast.keyword],
    env: dict[str, object],
    local_ast: dict[str, ast.AST],
    *,
    partial_args: tuple[object, ...] = (),
    partial_keywords: dict[str, object] | None = None,
    force_response_check: bool = False,
    mutated_globals: frozenset[str] = frozenset(),
    name_load_counts: Mapping[str, int] | None = None,
) -> bool:
    """Return True if a Response/subclass or HTTPException call can produce HTML, XHTML-bearing XML, or broad media."""
    if _check_http_exception_call(
        resolved,
        canonical_name,
        call_args,
        call_keywords,
        env,
        local_ast,
        partial_args=partial_args,
        partial_keywords=partial_keywords,
        mutated_globals=mutated_globals,
        name_load_counts=name_load_counts,
    ):
        return True
    p_kw = partial_keywords or {}
    if canonical_name == "HTMLResponse" or (isinstance(resolved, type) and issubclass(resolved, HTMLResponse)):
        return True
    is_response_cls = isinstance(resolved, type) and issubclass(resolved, Response)
    # Fail closed on any custom Response/JSONResponse subclass outside exact built-ins.
    if is_response_cls and resolved not in _ALLOWED_BUILTIN_RESPONSE_CLASSES:
        return True
    is_file_response = (
        resolved is FileResponse
        or canonical_name == "FileResponse"
    )
    if is_response_cls and not is_file_response:
        if _is_broad_or_html_media(getattr(resolved, "media_type", None)):
            return True
    if not (
        is_response_cls
        or force_response_check
        or canonical_name in {"Response", "JSONResponse", "StreamingResponse", "PlainTextResponse", "FileResponse"}
    ):
        return False
    if canonical_name == "PlainTextResponse":
        return True

    headers_pos, media_pos = _response_param_positions(
        resolved, canonical_name, force_response_check=force_response_check
    )
    has_starred = any(isinstance(a, ast.Starred) for a in call_args) or any(
        kw.arg is None for kw in call_keywords
    )
    if has_starred:
        return True

    is_exact_response = (
        resolved is Response
        or (resolved is None and canonical_name == "Response" and not force_response_check)
    )
    has_static_body = False
    static_body: str | bytes | None = None
    if is_exact_response:
        has_static_body, static_body = _extract_static_response_body(
            call_args,
            call_keywords,
            env,
            local_ast,
            partial_args=partial_args,
            partial_keywords=p_kw,
            mutated_globals=mutated_globals,
        )

    # Check headers from both call-site AST and runtime partial bindings.
    shifted_hdr_pos = (headers_pos - len(partial_args)) if headers_pos is not None else None
    hdr_present, hdr_expr = _extract_call_arg(call_args, call_keywords, "headers", shifted_hdr_pos)
    if hdr_present:
        if _headers_ast_implies_html(
            hdr_expr,
            env,
            local_ast,
            has_static_body=has_static_body,
            static_body=static_body,
            mutated_globals=mutated_globals,
            name_load_counts=name_load_counts,
        ):
            return True
    if "headers" in p_kw and _runtime_headers_imply_html(
        p_kw["headers"], has_static_body=has_static_body, static_body=static_body, allow_mutable=False
    ):
        return True
    if headers_pos is not None and headers_pos < len(partial_args):
        if _runtime_headers_imply_html(
            partial_args[headers_pos], has_static_body=has_static_body, static_body=static_body, allow_mutable=False
        ):
            return True

    # Check media_type from both call-site AST and runtime partial bindings.
    shifted_mt_pos = (media_pos - len(partial_args)) if media_pos is not None else None
    mt_present, mt_expr = _extract_call_arg(call_args, call_keywords, "media_type", shifted_mt_pos)
    p_mt_present = False
    p_mt_val: object = None
    if "media_type" in p_kw:
        p_mt_present = True
        p_mt_val = p_kw["media_type"]
    elif media_pos is not None and media_pos < len(partial_args):
        p_mt_present = True
        p_mt_val = partial_args[media_pos]

    if is_file_response:
        cls_mt = getattr(resolved, "media_type", None) if isinstance(resolved, type) else None
        if mt_present:
            ok_mt, mt_val = _resolve_const_str(mt_expr, env, local_ast, mutated_globals=mutated_globals)
            if not ok_mt or _is_unsafe_or_empty_media(mt_val):
                return True
        elif p_mt_present:
            if _is_unsafe_or_empty_media(p_mt_val):
                return True
        elif isinstance(cls_mt, str) and not _is_unsafe_or_empty_media(cls_mt):
            pass
        else:
            return True
    else:
        is_redirect_response = (
            resolved is RedirectResponse
            or canonical_name == "RedirectResponse"
        )
        cls_mt = getattr(resolved, "media_type", None) if isinstance(resolved, type) else None
        cls_has_safe_default_mt = isinstance(cls_mt, str) and not _is_unsafe_or_empty_media(cls_mt)
        carries_content = (
            False
            if is_redirect_response
            else _call_carries_nonempty_content(
                call_args,
                call_keywords,
                env,
                local_ast,
                partial_args=partial_args,
                partial_keywords=p_kw,
                mutated_globals=mutated_globals,
            )
        )
        if mt_present:
            ok_mt, mt_val = _resolve_const_str(mt_expr, env, local_ast, mutated_globals=mutated_globals)
            if not ok_mt:
                return True
            # Any explicit non-None media_type (e.g. "", ";", "bogus", "text/html") overrides
            # even a safe class default (e.g. JSONResponse) in Starlette `Response.__init__`.
            if mt_val is not None:
                if _is_unsafe_media_for_content(
                    mt_val, has_static_body=has_static_body, static_body=static_body
                ):
                    return True
            elif carries_content and not cls_has_safe_default_mt:
                return True
        elif p_mt_present:
            if p_mt_val is not None:
                if _is_unsafe_media_for_content(
                    p_mt_val, has_static_body=has_static_body, static_body=static_body
                ):
                    return True
            elif carries_content and not cls_has_safe_default_mt:
                return True
        elif carries_content and not cls_has_safe_default_mt:
            # A Response/StreamingResponse carrying a body with no media_type emits no
            # Content-Type header; browsers sniff the body as HTML (WHATWG MIME Sniffing).
            return True
        # Guard 3-arg StreamingResponse subclass invocations if resolved signature wasn't available.
        if (
            canonical_name == "StreamingResponse"
            or (isinstance(resolved, type) and issubclass(resolved, StreamingResponse))
        ) and not is_response_cls and len(call_args) >= 3 and not isinstance(call_args[2], ast.Starred):
            ok_alt, alt_val = _resolve_const_str(call_args[2], env, local_ast, mutated_globals=mutated_globals)
            if ok_alt and alt_val is not None and _is_unsafe_or_empty_media(alt_val):
                return True
    return False


def _iter_dependant_calls(dependant: object) -> Iterator[object]:
    """Yield every FastAPI `Depends(...)` callable attached to `dependant` recursively."""
    seen: set[int] = set()
    stack = [dependant]
    while stack:
        dep = stack.pop()
        if dep is None or id(dep) in seen:
            continue
        seen.add(id(dep))
        for sub in getattr(dep, "dependencies", ()) or ():
            call = getattr(sub, "call", None)
            if call is not None:
                yield call
            stack.append(sub)


_FIRST_PARTY_ROOTS: frozenset[str] = frozenset({"packages", "tools", "road", "verifier", "evals", "db"})


_SAFE_BUILTIN_ANN_TYPES: dict[str, type] = {
    "str": str,
    "int": int,
    "bool": bool,
    "float": float,
    "bytes": bytes,
    "None": type(None),
    "object": object,
    "dict": dict,
    "list": list,
    "tuple": tuple,
    "set": set,
    "frozenset": frozenset,
}
_SAFE_BUILTIN_SCALAR_TYPES: frozenset[type] = frozenset({
    str,
    int,
    bool,
    float,
    bytes,
    object,
    type(None),
})
_STR_ANN_EVAL_FAILED = object()


def _is_first_party_module_name(mod_name: str | None) -> bool:
    if not mod_name:
        return False
    dot = mod_name.find(".")
    return (mod_name if dot == -1 else mod_name[:dot]) in _FIRST_PARTY_ROOTS


_NON_FIRST_PARTY_BUILTIN_TYPES: frozenset[type] = frozenset({
    type(None),
    bool,
    int,
    float,
    str,
    bytes,
    bytearray,
    complex,
    list,
    tuple,
    dict,
    set,
    frozenset,
    object,
    type,
    Exception,
    BaseException,
    ValueError,
    TypeError,
    KeyError,
    RuntimeError,
    AttributeError,
})
_SAFE_STDLIB_ANN_TYPES: frozenset[type] = frozenset({
    datetime.datetime,
    datetime.date,
    datetime.time,
    datetime.timedelta,
    uuid.UUID,
    decimal.Decimal,
    pathlib.Path,
})


def _is_same_module_or_first_party_type(cls: object, fn_module: str | None) -> bool:
    if type(cls) is type:
        if fn_module != "builtins" and cls in _NON_FIRST_PARTY_BUILTIN_TYPES:
            return False
        cls_mod = cls.__module__
    elif isinstance(cls, type):
        cls_mod = getattr(cls, "__module__", None) or ""
    else:
        return False
    if not cls_mod:
        return False
    if cls_mod == fn_module:
        return True
    dot = cls_mod.find(".")
    return (cls_mod if dot == -1 else cls_mod[:dot]) in _FIRST_PARTY_ROOTS


def _dedup_objects(items: list[object] | tuple[object, ...]) -> tuple[object, ...]:
    out: list[object] = []
    seen_ids: set[int] = set()
    for item in items:
        if item is None:
            continue
        oid = id(item)
        if oid not in seen_ids:
            seen_ids.add(oid)
            out.append(item)
    return tuple(out)


def _unwrap_annotation_types(
    ann: object,
    env: dict[str, object],
    fn_module: str | None,
    *,
    _seen: set[int] | None = None,
) -> tuple[type, ...]:
    """Resolve a parameter or return annotation to ALL first-party/same-module candidate `type`s."""
    if ann is None or ann is inspect.Parameter.empty or ann is type(None):
        return ()
    if _seen is None:
        _seen = set()
    if id(ann) in _seen:
        return ()
    _seen.add(id(ann))
    if _TYPE_ALIAS_TYPES and isinstance(ann, _TYPE_ALIAS_TYPES):
        try:
            ta_val = ann.__value__
        except Exception:  # noqa: BLE001 — lazy PEP 695 TypeAliasType evaluation error
            return ()
        return _unwrap_annotation_types(ta_val, env, fn_module, _seen=_seen)
    if _NEW_TYPE_TYPES and isinstance(ann, _NEW_TYPE_TYPES):
        return _unwrap_annotation_types(ann.__supertype__, env, fn_module, _seen=_seen)
    if _TYPE_VAR_TYPES and isinstance(ann, _TYPE_VAR_TYPES):
        found_tv: list[object] = []
        for sub in _typevar_targets(ann):
            found_tv.extend(_unwrap_annotation_types(sub, env, fn_module, _seen=_seen))
        return tuple(c for c in _dedup_objects(found_tv) if isinstance(c, type))
    if isinstance(ann, dataclasses.InitVar):
        return _unwrap_annotation_types(ann.type, env, fn_module, _seen=_seen)
    if isinstance(ann, typing.ForwardRef):
        return _unwrap_annotation_types(ann.__forward_arg__, env, fn_module, _seen=_seen)
    if isinstance(ann, str):
        ann_str = ann.strip()
        direct = env.get(ann_str)
        if direct is not None:
            return _unwrap_annotation_types(direct, env, fn_module, _seen=_seen)
        try:
            evaluated = eval(ann_str, env, env)  # noqa: S307 — trusted local annotation namespace
        except Exception:  # noqa: BLE001
            # Partial fallback when an annotation mixes resolvable types with TYPE_CHECKING names.
            found_partial: list[object] = []
            try:
                expr_tree = ast.parse(ann_str, mode="eval")
            except SyntaxError:
                expr_tree = None
            if expr_tree is not None:
                for sub in ast.walk(expr_tree):
                    if isinstance(sub, (ast.Name, ast.Attribute)):
                        sym = _resolve_ast_target(sub, env)
                        if sym is None:
                            continue
                        if isinstance(sym, type) and _is_same_module_or_first_party_type(sym, fn_module):
                            found_partial.append(sym)
                        elif (
                            (_TYPE_ALIAS_TYPES and isinstance(sym, _TYPE_ALIAS_TYPES))
                            or (_NEW_TYPE_TYPES and isinstance(sym, _NEW_TYPE_TYPES))
                            or (_TYPE_VAR_TYPES and isinstance(sym, _TYPE_VAR_TYPES))
                            or isinstance(sym, (dataclasses.InitVar, typing.ForwardRef, types.GenericAlias, types.UnionType))
                            or typing.get_origin(sym) is not None
                        ):
                            found_partial.extend(_unwrap_annotation_types(sym, env, fn_module, _seen=_seen))
            return tuple(c for c in _dedup_objects(found_partial) if isinstance(c, type))
        return _unwrap_annotation_types(evaluated, env, fn_module, _seen=_seen)
    if isinstance(ann, type):
        return (ann,) if _is_same_module_or_first_party_type(ann, fn_module) else ()
    origin = typing.get_origin(ann)
    if origin is typing.Annotated:
        args = typing.get_args(ann)
        return _unwrap_annotation_types(args[0], env, fn_module, _seen=_seen) if args else ()
    if origin in (Iterator, AsyncIterator, Generator, AsyncGenerator):
        args = typing.get_args(ann)
        return _unwrap_annotation_types(args[0], env, fn_module, _seen=_seen) if args else ()
    if origin is Coroutine:
        args = typing.get_args(ann)
        return _unwrap_annotation_types(args[2], env, fn_module, _seen=_seen) if len(args) >= 3 else ()
    if origin in (typing.Union, types.UnionType):
        found: list[object] = []
        for sub in typing.get_args(ann):
            if sub is type(None):
                continue
            found.extend(_unwrap_annotation_types(sub, env, fn_module, _seen=_seen))
        return tuple(c for c in _dedup_objects(found) if isinstance(c, type))
    return ()


def _iter_annotation_items(
    ann: object,
    *,
    env: Mapping[str, object] | None = None,
    _seen: set[int] | None = None,
    memos: _CensusMemos | None = None,
) -> Iterator[tuple[str, object]]:
    """Recursively unpack `Annotated`, `Union`, generics (`list`/`dict`/`tuple`/etc.), and `TypeAliasType`."""
    if ann is None or ann is inspect.Parameter.empty or ann is type(None) or ann is typing.Any:
        return
    if _seen is None:
        _seen = set()
    ann_id = id(ann)
    if ann_id in _seen:
        return
    _seen.add(ann_id)
    if isinstance(ann, type):
        yield ("type", ann)
        return
    if _TYPE_ALIAS_TYPES and isinstance(ann, _TYPE_ALIAS_TYPES):
        try:
            ta_val = ann.__value__
        except Exception:  # noqa: BLE001 — fail closed on lazy PEP 695 TypeAliasType evaluation error
            yield ("obj", _OPAQUE_HOLDER_FORBIDDEN)
            return
        yield from _iter_annotation_items(ta_val, env=env, _seen=_seen, memos=memos)
        return
    if _NEW_TYPE_TYPES and isinstance(ann, _NEW_TYPE_TYPES):
        yield from _iter_annotation_items(ann.__supertype__, env=env, _seen=_seen, memos=memos)
        return
    if _TYPE_VAR_TYPES and isinstance(ann, _TYPE_VAR_TYPES):
        for sub in _typevar_targets(ann):
            yield from _iter_annotation_items(sub, env=env, _seen=_seen, memos=memos)
        return
    if isinstance(ann, dataclasses.InitVar):
        yield from _iter_annotation_items(ann.type, env=env, _seen=_seen, memos=memos)
        return
    if isinstance(ann, typing.ForwardRef):
        yield from _iter_annotation_items(ann.__forward_arg__, env=env, _seen=_seen, memos=memos)
        return
    if isinstance(ann, str):
        if env is None:
            return
        ann_str = ann.strip()
        direct = env.get(ann_str, _MISSING)
        if direct is not _MISSING:
            if direct is not None:
                yield from _iter_annotation_items(direct, env=env, _seen=_seen, memos=memos)
            return
        builtin_t = _SAFE_BUILTIN_ANN_TYPES.get(ann_str)
        if builtin_t is not None:
            if builtin_t is not type(None):
                yield ("type", builtin_t)
            return
        evaluated: object = _MISSING
        eval_key: tuple[int, str] | None = None
        if memos is not None and type(env) is dict:
            eval_key = (id(env), ann_str)
            evaluated = memos.str_ann_eval_memo.get(eval_key, _MISSING)
        if evaluated is _MISSING:
            try:
                eval_ns = dict(env)
                evaluated = eval(ann_str, eval_ns, eval_ns)  # noqa: S307 — trusted local annotation namespace
            except Exception:  # noqa: BLE001
                evaluated = _STR_ANN_EVAL_FAILED
            if eval_key is not None and memos is not None:
                memos.str_ann_eval_memo[eval_key] = evaluated
                memos._pinned.append(env)
        if evaluated is _STR_ANN_EVAL_FAILED:
            # Partial fallback when an annotation mixes resolvable symbols with TYPE_CHECKING-only names.
            try:
                expr_tree = ast.parse(ann_str, mode="eval")
            except SyntaxError:
                yield ("obj", _OPAQUE_HOLDER_FORBIDDEN)
                return
            if expr_tree is not None:
                env_dict = dict(env)
                expr_attr_value_ids = {
                    id(n.value) for n in ast.walk(expr_tree) if isinstance(n, ast.Attribute)
                }
                for sub in ast.walk(expr_tree):
                    if isinstance(sub, (ast.Name, ast.Attribute)):
                        if isinstance(sub, ast.Name) and sub.id in _FORBIDDEN_REFLECTIVE_BUILTINS:
                            if env_dict.get(sub.id) in (None, _LOCAL_SHADOW_SENTINEL):
                                yield ("obj", _OPAQUE_HOLDER_FORBIDDEN)
                                continue
                        sym = _resolve_ast_target(sub, env_dict)
                        if sym is None:
                            continue
                        if (
                            _is_forbidden_reflective_object(sym)
                            or id(sym) in _INDIRECTION_FORBIDDEN_CALLABLE_IDS
                        ):
                            yield ("obj", _OPAQUE_HOLDER_FORBIDDEN)
                            continue
                        if (
                            isinstance(sym, type)
                            or (_TYPE_ALIAS_TYPES and isinstance(sym, _TYPE_ALIAS_TYPES))
                            or (_NEW_TYPE_TYPES and isinstance(sym, _NEW_TYPE_TYPES))
                            or (_TYPE_VAR_TYPES and isinstance(sym, _TYPE_VAR_TYPES))
                            or typing.get_origin(sym) is not None
                        ):
                            yield from _iter_annotation_items(sym, env=env, _seen=_seen, memos=memos)
                        elif isinstance(sym, types.ModuleType):
                            if (
                                id(sub) in expr_attr_value_ids
                                and _is_registered_real_module(sym)
                                and not _is_forbidden_reflective_module_name(getattr(sym, "__name__", None))
                            ):
                                continue
                            yield ("obj", _OPAQUE_HOLDER_FORBIDDEN)
                        elif isinstance(sym, DependsParam):
                            yield ("meta", sym)
                            dep_fn = getattr(sym, "dependency", None)
                            if dep_fn is not None:
                                yield ("obj", dep_fn)
                        else:
                            sym_mod = getattr(sym, "__module__", None) or ""
                            is_non_inert_sym = (
                                type(sym) not in _EXACT_INERT_PRIMITIVE_TYPES
                                and not inspect.isbuiltin(sym)
                                and sym_mod not in {"typing", "typing_extensions", "collections.abc", "builtins"}
                            )
                            if is_non_inert_sym:
                                yield ("meta", sym)
                                if callable(sym) or hasattr(sym, "__get_pydantic_core_schema__"):
                                    yield ("obj", sym)
                            sym_fn = getattr(sym, "func", None)
                            sym_dep = getattr(sym, "dependency", None)
                            sym_df = getattr(sym, "default_factory", None)
                            sym_def = getattr(sym, "default", None)
                            has_valid_def = (
                                sym_def is not None
                                and sym_def is not ...
                                and sym_def is not dataclasses.MISSING
                                and type(sym_def).__name__ != "PydanticUndefinedType"
                            )
                            has_valid_df = sym_df is not None and sym_df is not dataclasses.MISSING
                            if sym_fn is not None or sym_dep is not None or has_valid_df or has_valid_def:
                                if not is_non_inert_sym:
                                    yield ("meta", sym)
                                if sym_fn is not None:
                                    yield ("obj", sym_fn)
                                if sym_dep is not None:
                                    yield ("obj", sym_dep)
                                if has_valid_df:
                                    yield ("obj", sym_df)
                                if has_valid_def:
                                    yield ("obj", sym_def)
            return
        yield from _iter_annotation_items(evaluated, env=env, _seen=_seen, memos=memos)
        return
    if isinstance(ann, (list, tuple)):
        for sub in ann:
            yield from _iter_annotation_items(sub, env=env, _seen=_seen, memos=memos)
        return
    origin = typing.get_origin(ann)
    if origin is typing.Annotated:
        args = typing.get_args(ann)
        if args:
            yield from _iter_annotation_items(args[0], env=env, _seen=_seen, memos=memos)
            for meta in args[1:]:
                if meta is None:
                    continue
                yield ("meta", meta)
                meta_fn = getattr(meta, "func", None)
                if meta_fn is not None:
                    yield ("obj", meta_fn)
                meta_dep = getattr(meta, "dependency", None)
                if meta_dep is not None:
                    yield ("obj", meta_dep)
                meta_df = getattr(meta, "default_factory", None)
                if meta_df is not None:
                    yield ("obj", meta_df)
                meta_def = getattr(meta, "default", None)
                if meta_def is not None and meta_def is not ... and type(meta_def).__name__ != "PydanticUndefinedType":
                    yield ("obj", meta_def)
        return
    if origin is typing.Literal:
        for sub in typing.get_args(ann):
            if type(sub) not in _EXACT_INERT_PRIMITIVE_TYPES:
                yield ("meta", sub)
        return
    if origin is not None:
        if isinstance(origin, type):
            yield ("type", origin)
        for sub in typing.get_args(ann):
            yield from _iter_annotation_items(sub, env=env, _seen=_seen, memos=memos)
        return
    if type(ann) not in _EXACT_INERT_PRIMITIVE_TYPES:
        yield ("meta", ann)


@dataclass(slots=True)
class _CensusMemos:
    """Per-census memo tables (discarded at the end of each `html_route_inventory` call)."""

    body_memo: dict[tuple[object, ...], bool] = field(default_factory=dict)
    ann_memo: dict[tuple[int, bool], bool] = field(default_factory=dict)
    param_types_memo: dict[tuple[int, object], dict[str, tuple[object, ...]]] = field(default_factory=dict)
    factory_ret_memo: dict[tuple[int, object], tuple[object, ...]] = field(default_factory=dict)
    clean_classes: set[int] = field(default_factory=set)
    audited_param_types: dict[int, tuple[bool, str | None]] = field(default_factory=dict)
    clean_annotate_funcs: set[tuple[int, int, str | None]] = field(default_factory=set)
    clean_ref_keys: set[tuple[int, int, bool, str | None]] = field(default_factory=set)
    synth_allowed: dict[tuple[int, int], bool] = field(default_factory=dict)
    slot_desc_memo: dict[type, tuple[tuple[str, object], ...]] = field(default_factory=dict)
    type_abc_flags: dict[type, int] = field(default_factory=dict)
    str_ann_eval_memo: dict[tuple[int, str], object] = field(default_factory=dict)
    audited_type_anns: dict[tuple[object, ...], tuple[bool, str | None]] = field(default_factory=dict)
    audited_ann_values: dict[tuple[int, str | None], tuple[bool, str | None]] = field(default_factory=dict)
    clean_meta_values: set[int] = field(default_factory=set)
    raw_ann_memo: dict[int, dict[str, object] | None] = field(default_factory=dict)
    forbidden_obj_memo: dict[tuple[int, bool, bool], bool] = field(default_factory=dict)
    sig_memo: dict[int, inspect.Signature | None] = field(default_factory=dict)
    _pinned: list[object] = field(default_factory=list)


def _is_non_env_mapping(obj: object) -> bool:
    return isinstance(obj, Mapping) and not isinstance(obj, os._Environ)


_DEPTH_CAP_EXCEEDED = object()


def _is_registered_real_module(obj: object) -> bool:
    """Return True only for a real `sys.modules`-registered module with a non-None `__spec__`."""
    if not isinstance(obj, types.ModuleType):
        return False
    mod_name = getattr(obj, "__name__", None)
    if not isinstance(mod_name, str) or not mod_name:
        return False
    return sys.modules.get(mod_name) is obj and getattr(obj, "__spec__", None) is not None


def _is_walkable_object_instance(obj: object, fn_module: str | None = None) -> bool:
    """Return True for `SimpleNamespace`, `argparse.Namespace`, `@dataclass` instances, and first-party/same-module instances."""
    obj_type = type(obj)
    if (
        obj is None
        or obj is _LOCAL_SHADOW_SENTINEL
        or obj_type is object
        or obj_type in _EXACT_INERT_PRIMITIVE_TYPES
        or obj_type in _EXACT_BASIC_SEQ_TYPES
        or obj_type is dict
        or obj_type is types.FunctionType
        or obj_type is type
        or obj_type in (complex, bytearray)
        or obj_type in weakref.ProxyTypes
        or isinstance(
            obj,
            (
                type,
                types.ModuleType,
                types.FunctionType,
                types.MethodType,
                types.BuiltinFunctionType,
                functools.partial,
                Response,
                StarletteHTTPException,
                DependsParam,
            ),
        )
    ):
        return False
    if isinstance(obj, (types.SimpleNamespace, argparse.Namespace)):
        return True
    if dataclasses.is_dataclass(obj) and not isinstance(obj, type):
        return True
    return _is_same_module_or_first_party_type(obj_type, fn_module)


def _should_walk_instance_fields(obj: object) -> bool:
    """Return True for any non-inert object whose `__dict__`/`__slots__` should be generically walked."""
    return not (
        obj is None
        or obj is _LOCAL_SHADOW_SENTINEL
        or type(obj) in _EXACT_INERT_PRIMITIVE_TYPES
        or type(obj) in (complex, bytearray, object)
        or type(obj) in weakref.ProxyTypes
        or isinstance(obj, (type, os._Environ))
        or _is_registered_real_module(obj)
    )


_INTERPRETER_MEMBER_DESCRIPTOR_SKIP_TYPES: frozenset[type] = frozenset({
    types.FunctionType,
    types.MethodType,
    types.CodeType,
    types.CellType,
    types.FrameType,
    types.TracebackType,
    types.GeneratorType,
    types.AsyncGeneratorType,
    types.CoroutineType,
    types.ModuleType,
    types.BuiltinFunctionType,
    types.BuiltinMethodType,
    types.MethodWrapperType,
    types.WrapperDescriptorType,
    types.MethodDescriptorType,
    types.GetSetDescriptorType,
    types.MemberDescriptorType,
    property,
    classmethod,
    staticmethod,
    slice,
    super,
    functools.partial,
    functools.partialmethod,
    BaseException,
})


def _iter_instance_field_items(
    obj: object,
    *,
    memos: _CensusMemos | None = None,
) -> Iterator[tuple[str, object]]:
    """Yield `(key, value)` from BOTH `obj.__dict__` (if present) and all `MemberDescriptorType` slots across `type(obj).__mro__`."""
    try:
        d = object.__getattribute__(obj, "__dict__")
    except AttributeError:
        d = None
    if isinstance(d, dict):
        for k, v in d.items():
            yield (f"dict:{k}", v)
    obj_type = type(obj)
    if obj_type in _INTERPRETER_MEMBER_DESCRIPTOR_SKIP_TYPES and len(obj_type.__mro__) == 2:
        return
    if memos is not None:
        slots = memos.slot_desc_memo.get(obj_type)
        if slots is None:
            seen_slots: set[str] = set()
            slot_list: list[tuple[str, object]] = []
            for base in obj_type.__mro__:
                if base is object or base in _INTERPRETER_MEMBER_DESCRIPTOR_SKIP_TYPES:
                    continue
                for attr_name, desc in base.__dict__.items():
                    if not isinstance(desc, types.MemberDescriptorType):
                        continue
                    if attr_name in {"__dict__", "__weakref__"} or attr_name in seen_slots:
                        continue
                    seen_slots.add(attr_name)
                    slot_list.append((f"slot:{attr_name}", desc))
            slots = tuple(slot_list)
            memos.slot_desc_memo[obj_type] = slots
        for skey, desc in slots:
            try:
                sval = desc.__get__(obj, obj_type)
            except (AttributeError, TypeError):
                continue
            yield (skey, sval)
        return
    seen_slots = set()
    for base in obj_type.__mro__:
        if base is object or base in _INTERPRETER_MEMBER_DESCRIPTOR_SKIP_TYPES:
            continue
        for attr_name, desc in base.__dict__.items():
            if not isinstance(desc, types.MemberDescriptorType):
                continue
            if attr_name in {"__dict__", "__weakref__"} or attr_name in seen_slots:
                continue
            seen_slots.add(attr_name)
            try:
                sval = desc.__get__(obj, obj_type)
            except (AttributeError, TypeError):
                continue
            yield (f"slot:{attr_name}", sval)


def _iter_instance_field_values(
    obj: object,
    *,
    memos: _CensusMemos | None = None,
) -> list[object]:
    """Return values from BOTH `obj.__dict__` (if present) and all `MemberDescriptorType` slots without key formatting."""
    vals: list[object] = []
    try:
        d = object.__getattribute__(obj, "__dict__")
    except AttributeError:
        d = None
    if isinstance(d, dict) and d:
        vals.extend(d.values())
    obj_type = type(obj)
    if obj_type in _INTERPRETER_MEMBER_DESCRIPTOR_SKIP_TYPES and len(obj_type.__mro__) == 2:
        return vals
    if memos is not None:
        slots = memos.slot_desc_memo.get(obj_type)
        if slots is None:
            seen_slots: set[str] = set()
            slot_list: list[tuple[str, object]] = []
            for base in obj_type.__mro__:
                if base is object or base in _INTERPRETER_MEMBER_DESCRIPTOR_SKIP_TYPES:
                    continue
                for attr_name, desc in base.__dict__.items():
                    if not isinstance(desc, types.MemberDescriptorType):
                        continue
                    if attr_name in {"__dict__", "__weakref__"} or attr_name in seen_slots:
                        continue
                    seen_slots.add(attr_name)
                    slot_list.append((f"slot:{attr_name}", desc))
            slots = tuple(slot_list)
            memos.slot_desc_memo[obj_type] = slots
        for _, desc in slots:
            try:
                vals.append(desc.__get__(obj, obj_type))
            except (AttributeError, TypeError):
                continue
        return vals
    seen_slots = set()
    for base in obj_type.__mro__:
        if base is object or base in _INTERPRETER_MEMBER_DESCRIPTOR_SKIP_TYPES:
            continue
        for attr_name, desc in base.__dict__.items():
            if not isinstance(desc, types.MemberDescriptorType):
                continue
            if attr_name in {"__dict__", "__weakref__"} or attr_name in seen_slots:
                continue
            seen_slots.add(attr_name)
            try:
                vals.append(desc.__get__(obj, obj_type))
            except (AttributeError, TypeError):
                continue
    return vals


def _resolve_init_attr_owners(
    cls: type,
    attr_name: str,
    env: dict[str, object],
    fn_module: str | None,
    *,
    memos: _CensusMemos | None = None,
) -> tuple[object, ...]:
    """Resolve ALL candidate owners for `self.<attr_name>` from class annotations and `self.<attr_name> = ...` in `__init__`."""
    found: list[object] = []
    for base in getattr(cls, "__mro__", (cls,)):
        if base is object:
            continue
        cls_ann = _raw_annotations(base)
        if cls_ann and attr_name in cls_ann:
            b_env = dict(env)
            b_mod = sys.modules.get(getattr(base, "__module__", "") or "")
            if b_mod is not None:
                b_env.update(vars(b_mod))
            found.extend(_unwrap_annotation_types(cls_ann[attr_name], b_env, getattr(base, "__module__", fn_module)))
        init_fn = base.__dict__.get("__init__")
        if init_fn is None or not callable(init_fn):
            continue
        init_syntax, _ = _parse_callable_syntax(init_fn)
        if init_syntax is None:
            continue
        i_env, _, i_local_ast, i_possible, _, _ = _collect_symbol_env(
            init_fn, init_syntax.tree, bound_self=cls, syntax=init_syntax
        )
        i_mod = getattr(init_fn, "__module__", None) or fn_module
        i_param_types = _extract_param_types(init_fn, i_env, i_mod, memos=memos)
        first_p = init_syntax.first_pos_param or "self"
        for stmt in ast.walk(init_syntax.tree):
            rhs: ast.AST | None = None
            if isinstance(stmt, ast.Assign):
                for t in stmt.targets:
                    if (
                        isinstance(t, ast.Attribute)
                        and t.attr == attr_name
                        and isinstance(t.value, ast.Name)
                        and t.value.id == first_p
                    ):
                        rhs = stmt.value
                        break
            elif (
                isinstance(stmt, ast.AnnAssign)
                and stmt.value is not None
                and isinstance(stmt.target, ast.Attribute)
                and stmt.target.attr == attr_name
                and isinstance(stmt.target.value, ast.Name)
                and stmt.target.value.id == first_p
            ):
                rhs = stmt.value
            if rhs is not None:
                cands = _resolve_receiver_owners(
                    rhs, i_env, i_local_ast, i_param_types, i_mod, cls,
                    memos=memos, possible_values=i_possible, raw_assignments=init_syntax.raw_assignments,
                )
                found.extend(cands)
                val = _resolve_ast_target(rhs, i_env)
                if val is not None and (
                    (isinstance(val, type) and _is_same_module_or_first_party_type(val, i_mod))
                    or _is_walkable_object_instance(val, i_mod)
                ):
                    found.append(val)
    return _dedup_objects(found)


def _factory_return_types(
    dep_fn: object,
    env: dict[str, object],
    fn_module: str | None,
    *,
    memos: _CensusMemos | None = None,
    bound_self: object | None = None,
    seen_fns: set[int] | None = None,
    dependant: object | None = None,
) -> tuple[object, ...]:
    """Infer ALL first-party/same-module classes or instances returned/yielded by a `Depends(...)` factory or helper."""
    if isinstance(dep_fn, functools.partial):
        p_base, _, _ = _unwrap_runtime_partial(dep_fn)
        return _factory_return_types(
            p_base, env, fn_module, memos=memos, bound_self=bound_self, seen_fns=seen_fns, dependant=dependant,
        )
    if isinstance(dep_fn, type):
        return (dep_fn,) if _is_same_module_or_first_party_type(dep_fn, fn_module) else ()
    if not callable(dep_fn):
        return ()
    if (
        not inspect.isfunction(dep_fn)
        and not inspect.ismethod(dep_fn)
        and not inspect.isbuiltin(dep_fn)
    ):
        call_fn = getattr(type(dep_fn), "__call__", None)
        if (
            call_fn is not None
            and call_fn is not dep_fn
            and call_fn is not type.__call__
            and (inspect.isfunction(call_fn) or inspect.ismethod(call_fn))
        ):
            return _factory_return_types(
                call_fn, env, fn_module, memos=memos, bound_self=dep_fn, seen_fns=seen_fns, dependant=dependant,
            )
        return ()
    if inspect.ismethod(dep_fn):
        return _factory_return_types(
            dep_fn.__func__, env, fn_module, memos=memos, bound_self=dep_fn.__self__, seen_fns=seen_fns, dependant=dependant,
        )
    dep_id = id(dep_fn)
    fr_key = (dep_id, _dependant_memo_sig(dependant)) if (bound_self is None and memos is not None) else None
    if fr_key is not None and fr_key in memos.factory_ret_memo:
        return memos.factory_ret_memo[fr_key]
    if seen_fns is None:
        seen_fns = set()
    if dep_id in seen_fns:
        return ()
    seen_fns.add(dep_id)
    found: list[object] = []
    ret_ann: object = None
    ann = _raw_annotations(dep_fn, memos=memos)
    dep_closure_ns = _collect_closure_ns(dep_fn)
    if ann is not None:
        if "return" in ann:
            ret_ann = ann["return"]
            if _annotation_needs_eval(ret_ann):
                if isinstance(ret_ann, (str, typing.ForwardRef)):
                    ret_ann = _eval_param_annotation(ret_ann, dep_fn, getattr(dep_fn, "__globals__", None) or {}, memos=memos)
                else:
                    try:
                        ret_ann = typing.get_type_hints(dep_fn, localns=dep_closure_ns, include_extras=True).get("return", ret_ann)
                    except Exception:  # noqa: BLE001
                        pass
    else:
        try:
            ret_ann = typing.get_type_hints(dep_fn, localns=dep_closure_ns, include_extras=True).get("return")
        except Exception:  # noqa: BLE001
            ret_ann = None
        if ret_ann is None:
            sig = _safe_signature(dep_fn, memos=memos)
            if sig is not None:
                ret_ann = sig.return_annotation
    if bound_self is not None and (
        ret_ann is getattr(typing, "Self", None)
        or (isinstance(ret_ann, str) and ret_ann.strip() in {"Self", "typing.Self"})
        or (isinstance(ret_ann, typing.ForwardRef) and ret_ann.__forward_arg__.strip() in {"Self", "typing.Self"})
    ):
        found.append(bound_self)
    dep_mod = getattr(dep_fn, "__module__", None) or fn_module
    dep_env = dict(env)
    dep_globals = getattr(dep_fn, "__globals__", None)
    if isinstance(dep_globals, dict):
        dep_env.update(dep_globals)
    if dep_closure_ns:
        dep_env.update(dep_closure_ns)
    found.extend(_unwrap_annotation_types(ret_ann, dep_env, dep_mod))

    # Always inspect ALL `return`, `yield`, and `yield from` expressions in the factory/method body
    # so multi-branch factories (`if ...: return HtmlSvc(); return SafeSvc()`) never drop a branch.
    dep_syntax, _ = _parse_callable_syntax(dep_fn)
    if dep_syntax is not None and (
        dep_syntax.return_nodes or dep_syntax.yield_nodes or dep_syntax.yield_from_nodes
    ):
        d_env, _, d_local_ast, d_possible, _, _ = _collect_symbol_env(
            dep_fn, dep_syntax.tree, bound_self=bound_self, syntax=dep_syntax
        )
        d_param_types = _extract_param_types(dep_fn, d_env, dep_mod, memos=memos, dependant=dependant)

        def _collect_ret_expr(ret_expr: ast.AST, *, is_yield_from: bool = False) -> None:
            if isinstance(ret_expr, ast.Await):
                ret_expr = ret_expr.value
            if isinstance(ret_expr, ast.IfExp):
                _collect_ret_expr(ret_expr.body, is_yield_from=is_yield_from)
                _collect_ret_expr(ret_expr.orelse, is_yield_from=is_yield_from)
                return
            if isinstance(ret_expr, ast.Name):
                if bound_self is not None and ret_expr.id == dep_syntax.first_pos_param:
                    found.append(bound_self)
                    return
                if ret_expr.id in d_param_types:
                    found.extend(d_param_types[ret_expr.id])
                if ret_expr.id in d_possible:
                    for pv in d_possible[ret_expr.id]:
                        if (isinstance(pv, type) and _is_same_module_or_first_party_type(pv, dep_mod)) or _is_walkable_object_instance(pv, dep_mod):
                            found.append(pv)
                # Walk ALL assigned RHS expressions for multiply-assigned local variables.
                matched_rhs = [rhs for lhs_n, rhs in dep_syntax.raw_assignments if lhs_n == ret_expr.id]
                if matched_rhs:
                    for rhs in matched_rhs:
                        if rhs is not ret_expr and not (isinstance(rhs, ast.Name) and rhs.id == ret_expr.id):
                            _collect_ret_expr(rhs, is_yield_from=is_yield_from)
                    return
            if is_yield_from:
                if isinstance(ret_expr, (ast.List, ast.Tuple, ast.Set)):
                    for elt in ret_expr.elts:
                        _collect_ret_expr(elt, is_yield_from=False)
                    return
                if isinstance(ret_expr, ast.Call):
                    callee = _resolve_ast_target(ret_expr.func, d_env)
                    if callable(callee):
                        found.extend(
                            _factory_return_types(callee, d_env, dep_mod, memos=memos, seen_fns=seen_fns)
                        )
                        return
                val_vf = _resolve_ast_target(ret_expr, d_env)
                if isinstance(val_vf, (list, tuple, set, frozenset, collections.deque)):
                    for elt_val in val_vf:
                        if (
                            (isinstance(elt_val, type) and _is_same_module_or_first_party_type(elt_val, dep_mod))
                            or _is_walkable_object_instance(elt_val, dep_mod)
                        ):
                            found.append(elt_val)
                    return
            if isinstance(ret_expr, ast.Call):
                callee = _resolve_ast_target(ret_expr.func, d_env)
                if callee is None and isinstance(ret_expr.func, ast.Attribute):
                    for recv_o in _resolve_receiver_owners(
                        ret_expr.func.value, d_env, d_local_ast, d_param_types, dep_mod, bound_self,
                        memos=memos, possible_values=d_possible, raw_assignments=dep_syntax.raw_assignments,
                    ):
                        m_val = inspect.getattr_static(recv_o, ret_expr.func.attr, _MISSING)
                        if m_val is _MISSING:
                            m_val = getattr(recv_o, ret_expr.func.attr, _MISSING)
                        if m_val is not _MISSING and callable(m_val):
                            eff_o = bound_self if isinstance(recv_o, super) else recv_o
                            found.extend(
                                _factory_return_types(
                                    m_val, d_env, dep_mod, memos=memos, bound_self=eff_o, seen_fns=seen_fns,
                                )
                            )
                call_cands_ret: list[object] = []
                if callee is not None:
                    call_cands_ret.append(callee)
                if isinstance(ret_expr.func, ast.Name) and ret_expr.func.id in d_param_types:
                    call_cands_ret.extend(d_param_types[ret_expr.func.id])
                if isinstance(ret_expr.func, ast.Name) and ret_expr.func.id in d_possible:
                    call_cands_ret.extend(d_possible[ret_expr.func.id])
                for c_ret in call_cands_ret:
                    if isinstance(c_ret, type) and (
                        _is_same_module_or_first_party_type(c_ret, dep_mod) or c_ret is types.SimpleNamespace
                    ):
                        found.append(c_ret)
                    elif callable(c_ret):
                        found.extend(
                            _factory_return_types(c_ret, d_env, dep_mod, memos=memos, seen_fns=seen_fns)
                        )
                return
            owners = _resolve_receiver_owners(
                ret_expr, d_env, d_local_ast, d_param_types, dep_mod, bound_self,
                memos=memos, possible_values=d_possible, raw_assignments=dep_syntax.raw_assignments,
            )
            found.extend(owners)
            val = _resolve_ast_target(ret_expr, d_env)
            if val is not None:
                if isinstance(val, type) and _is_same_module_or_first_party_type(val, dep_mod):
                    found.append(val)
                elif _is_walkable_object_instance(val, dep_mod):
                    found.append(val)

        for n in dep_syntax.return_nodes:
            if n.value is not None:
                _collect_ret_expr(n.value)
        for n in dep_syntax.yield_nodes:
            if n.value is not None:
                _collect_ret_expr(n.value)
        for n in dep_syntax.yield_from_nodes:
            if n.value is not None:
                _collect_ret_expr(n.value, is_yield_from=True)

    result = _dedup_objects(found)
    if fr_key is not None:
        memos.factory_ret_memo[fr_key] = result
        memos._pinned.append(dep_fn)
    return result


def _eval_param_annotation(
    ann: object,
    target: object,
    env: dict[str, object],
    *,
    memos: _CensusMemos | None = None,
) -> object:
    """Evaluate a single parameter annotation safely even if `return` or another parameter has a TYPE_CHECKING NameError."""
    if not _annotation_needs_eval(ann):
        return ann
    src = ann.__forward_arg__ if isinstance(ann, typing.ForwardRef) else ann
    if isinstance(src, str):
        ann_str = src.strip()
        closure_ns = _collect_closure_ns(target)
        if closure_ns and ann_str in closure_ns:
            return closure_ns[ann_str]
        if not closure_ns:
            direct = env.get(ann_str, _MISSING)
            if direct is not _MISSING and direct is not _LOCAL_SHADOW_SENTINEL:
                return direct
        t_globals = getattr(target, "__globals__", None)
        if isinstance(t_globals, dict) and not closure_ns:
            g_direct = t_globals.get(ann_str, _MISSING)
            if g_direct is not _MISSING:
                return g_direct
        if (
            not closure_ns
            and ann_str in _SAFE_BUILTIN_ANN_TYPES
            and ann_str not in env
            and not (isinstance(t_globals, dict) and ann_str in t_globals)
        ):
            return _SAFE_BUILTIN_ANN_TYPES[ann_str]
        if memos is not None and isinstance(t_globals, dict) and not closure_ns:
            eval_key = (id(t_globals), ann_str)
            cached = memos.str_ann_eval_memo.get(eval_key, _MISSING)
            if cached is not _MISSING:
                if cached is not _STR_ANN_EVAL_FAILED:
                    return cached
            else:
                try:
                    eval_ns = dict(t_globals)
                    val = eval(ann_str, eval_ns, eval_ns)  # noqa: S307 — trusted local annotation namespace
                except Exception:  # noqa: BLE001
                    val = _STR_ANN_EVAL_FAILED
                memos.str_ann_eval_memo[eval_key] = val
                memos._pinned.append(t_globals)
                if val is not _STR_ANN_EVAL_FAILED:
                    return val
        ns: dict[str, object] = dict(t_globals or {})
        ns.update(env)
        if closure_ns:
            ns.update(closure_ns)
        try:
            return eval(ann_str, ns, ns)  # noqa: S307 — trusted local annotation namespace
        except Exception:  # noqa: BLE001
            return ann
    return ann


def _extract_param_types(
    target: object,
    env: dict[str, object],
    fn_module: str | None,
    *,
    memos: _CensusMemos | None = None,
    dependant: object | None = None,
) -> dict[str, tuple[object, ...]]:
    """Map parameter names on `target` to ALL candidate first-party/same-module types/instances."""
    if not callable(target):
        return {}
    t_key = (id(target), _dependant_memo_sig(dependant))
    if memos is not None and t_key in memos.param_types_memo:
        return memos.param_types_memo[t_key]
    param_types: dict[str, list[object]] = {}
    raw_ann = _raw_annotations(target, memos=memos)
    param_items: list[tuple[str, object, object]] | None = None
    if (
        type(target) is types.FunctionType
        and "__signature__" not in target.__dict__
        and "__wrapped__" not in target.__dict__
    ):
        if (
            raw_ann is not None
            and not any(k != "return" for k in raw_ann)
            and not target.__defaults__
            and not target.__kwdefaults__
        ):
            param_items = []
        else:
            code = target.__code__
            pos_count = code.co_argcount
            kwonly_count = code.co_kwonlyargcount
            varnames = code.co_varnames
            defaults = target.__defaults__ or ()
            def_start = pos_count - len(defaults)
            kwdefaults = target.__kwdefaults__ or {}
            anns = raw_ann or {}
            param_items = []
            for idx in range(pos_count):
                pname = varnames[idx]
                pdef = defaults[idx - def_start] if idx >= def_start else inspect.Parameter.empty
                param_items.append((pname, anns.get(pname, inspect.Parameter.empty), pdef))
            idx_extra = pos_count + kwonly_count
            for idx in range(pos_count, idx_extra):
                pname = varnames[idx]
                param_items.append((pname, anns.get(pname, inspect.Parameter.empty), kwdefaults.get(pname, inspect.Parameter.empty)))
            if code.co_flags & inspect.CO_VARARGS and idx_extra < len(varnames):
                pname = varnames[idx_extra]
                param_items.append((pname, anns.get(pname, inspect.Parameter.empty), inspect.Parameter.empty))
                idx_extra += 1
            if code.co_flags & inspect.CO_VARKEYWORDS and idx_extra < len(varnames):
                pname = varnames[idx_extra]
                param_items.append((pname, anns.get(pname, inspect.Parameter.empty), inspect.Parameter.empty))
    if param_items is not None:
        hints: dict[str, object] = {}
        needs_complex_hints = any(
            ann is not inspect.Parameter.empty
            and not isinstance(ann, (str, typing.ForwardRef))
            and _annotation_needs_eval(ann)
            for _, ann, _ in param_items
        )
        if needs_complex_hints:
            target_closure_ns = _collect_closure_ns(target)
            try:
                hints = typing.get_type_hints(target, localns=target_closure_ns, include_extras=True)
            except Exception:  # noqa: BLE001
                hints = {}
        for pname, pann, pdef in param_items:
            cands: list[object] = []
            ann = hints.get(pname, pann) if hints else pann
            if ann is not inspect.Parameter.empty:
                if _annotation_needs_eval(ann):
                    ann = _eval_param_annotation(ann, target, env, memos=memos)
                seen_ta: set[int] = set()
                while _TYPE_ALIAS_TYPES and isinstance(ann, _TYPE_ALIAS_TYPES) and id(ann) not in seen_ta:
                    seen_ta.add(id(ann))
                    try:
                        ann = ann.__value__
                    except Exception:  # noqa: BLE001 — lazy PEP 695 TypeAliasType evaluation error
                        break
                    if _annotation_needs_eval(ann):
                        ann = _eval_param_annotation(ann, target, env, memos=memos)
                cands.extend(_unwrap_annotation_types(ann, env, fn_module))
            dep_objs: list[DependsParam] = []
            if isinstance(pdef, DependsParam):
                dep_objs.append(pdef)
            if ann is not inspect.Parameter.empty and typing.get_origin(ann) is typing.Annotated:
                for meta in typing.get_args(ann)[1:]:
                    if isinstance(meta, DependsParam):
                        dep_objs.append(meta)
            for dep_obj in dep_objs:
                if dep_obj.dependency is not None:
                    cands.extend(_factory_return_types(dep_obj.dependency, env, fn_module, memos=memos))
            if isinstance(pdef, type) and _is_same_module_or_first_party_type(pdef, fn_module):
                cands.append(pdef)
            elif pdef is not inspect.Parameter.empty and _is_walkable_object_instance(pdef, fn_module):
                cands.append(pdef)
            if cands:
                param_types.setdefault(pname, []).extend(cands)
    else:
        if (
            inspect.isfunction(target)
            and raw_ann is not None
            and not any(k != "return" for k in raw_ann)
            and not getattr(target, "__defaults__", None)
            and not getattr(target, "__kwdefaults__", None)
        ):
            sig = None
        else:
            sig = _safe_signature(target, memos=memos)
        if sig is not None:
            gdict_t = getattr(target, "__globals__", None) or {}
            target_closure_ns = _collect_closure_ns(target)
            needs_hints = (
                raw_ann is None
                or any(
                    k != "return"
                    and _annotation_needs_eval(v)
                    and not (
                        isinstance(v, str)
                        and v in _SAFE_PRIMITIVE_ANN_STRS
                        and not target_closure_ns
                        and v.split("[", 1)[0].split(" ", 1)[0].split(".", 1)[0] not in gdict_t
                    )
                    for k, v in raw_ann.items()
                )
            )
            if needs_hints:
                try:
                    hints = typing.get_type_hints(target, localns=target_closure_ns, include_extras=True)
                except Exception:  # noqa: BLE001
                    hints = raw_ann or {}
            else:
                hints = raw_ann
            for param in sig.parameters.values():
                cands = []
                ann = hints.get(param.name, param.annotation)
                if _annotation_needs_eval(ann):
                    ann = _eval_param_annotation(ann, target, env, memos=memos)
                seen_ta = set()
                while _TYPE_ALIAS_TYPES and isinstance(ann, _TYPE_ALIAS_TYPES) and id(ann) not in seen_ta:
                    seen_ta.add(id(ann))
                    try:
                        ann = ann.__value__
                    except Exception:  # noqa: BLE001 — lazy PEP 695 TypeAliasType evaluation error
                        break
                    if _annotation_needs_eval(ann):
                        ann = _eval_param_annotation(ann, target, env, memos=memos)
                cands.extend(_unwrap_annotation_types(ann, env, fn_module))
                dep_objs = []
                if isinstance(param.default, DependsParam):
                    dep_objs.append(param.default)
                if typing.get_origin(ann) is typing.Annotated:
                    for meta in typing.get_args(ann)[1:]:
                        if isinstance(meta, DependsParam):
                            dep_objs.append(meta)
                for dep_obj in dep_objs:
                    if dep_obj.dependency is not None:
                        cands.extend(_factory_return_types(dep_obj.dependency, env, fn_module, memos=memos))
                if isinstance(param.default, type) and _is_same_module_or_first_party_type(param.default, fn_module):
                    cands.append(param.default)
                elif (
                    param.default is not inspect.Parameter.empty
                    and _is_walkable_object_instance(param.default, fn_module)
                ):
                    cands.append(param.default)
                if cands:
                    param_types.setdefault(param.name, []).extend(cands)
    if dependant is not None:
        for sub_dep in getattr(dependant, "dependencies", None) or ():
            sub_name = getattr(sub_dep, "name", None)
            sub_call = getattr(sub_dep, "call", None)
            if isinstance(sub_name, str) and sub_call is not None:
                cands_sub = _factory_return_types(sub_call, env, fn_module, memos=memos, dependant=sub_dep)
                if cands_sub:
                    param_types.setdefault(sub_name, []).extend(cands_sub)
    result = {k: _dedup_objects(v) for k, v in param_types.items() if v}
    if memos is not None:
        memos.param_types_memo[t_key] = result
    return result


def _resolve_receiver_owners(
    expr: ast.AST,
    env: dict[str, object],
    local_ast: dict[str, ast.AST],
    param_types: dict[str, tuple[object, ...]],
    fn_module: str | None,
    bound_self: object | None,
    *,
    memos: _CensusMemos | None = None,
    attr_log: list[tuple[object, str, object]] | None = None,
    possible_values: dict[str, list[object]] | None = None,
    raw_assignments: tuple[tuple[str, ast.AST], ...] = (),
    _depth: int = 0,
    _seen_names: frozenset[str] = frozenset(),
) -> tuple[object, ...]:
    """Resolve ALL candidate owner classes, instances, or `super` proxies for a receiver expression."""
    if _depth > 8:
        return ()
    cur: ast.AST = expr
    cur_type = type(cur)
    if cur_type is ast.Await:
        cur = cur.value
        cur_type = type(cur)
    if cur_type is ast.Name:
        cid = cur.id
        if cid == "self" and bound_self is not None:
            return (bound_self,)
        if cid in _seen_names:
            return ()
        found: list[object] = []
        if cid in local_ast and local_ast[cid] is not cur:
            found.extend(
                _resolve_receiver_owners(
                    local_ast[cid], env, local_ast, param_types, fn_module, bound_self,
                    memos=memos, attr_log=attr_log, possible_values=possible_values,
                    raw_assignments=raw_assignments, _depth=_depth + 1, _seen_names=_seen_names | {cid},
                )
            )
        elif raw_assignments:
            next_seen: frozenset[str] | None = None
            for lhs_name, rhs_expr in raw_assignments:
                if lhs_name == cid and rhs_expr is not cur:
                    if next_seen is None:
                        next_seen = _seen_names | {cid}
                    found.extend(
                        _resolve_receiver_owners(
                            rhs_expr, env, local_ast, param_types, fn_module, bound_self,
                            memos=memos, attr_log=attr_log, possible_values=possible_values,
                            raw_assignments=raw_assignments, _depth=_depth + 1, _seen_names=next_seen,
                        )
                    )
        if cid in param_types:
            found.extend(param_types[cid])
        if possible_values and cid in possible_values:
            for pv in possible_values[cid]:
                if isinstance(pv, type) or _is_walkable_object_instance(pv, fn_module):
                    found.append(pv)
        val = env.get(cid, _MISSING)
        if val is not _MISSING and val is not None and val is not _LOCAL_SHADOW_SENTINEL:
            if isinstance(val, type) or _is_walkable_object_instance(val, fn_module):
                found.append(val)
        if not found:
            return ()
        if len(found) == 1:
            return (found[0],) if found[0] is not None else ()
        return _dedup_objects(found)
    if cur_type is ast.IfExp:
        return _dedup_objects(
            list(
                _resolve_receiver_owners(
                    cur.body, env, local_ast, param_types, fn_module, bound_self,
                    memos=memos, attr_log=attr_log, possible_values=possible_values,
                    raw_assignments=raw_assignments, _depth=_depth + 1, _seen_names=_seen_names,
                )
            )
            + list(
                _resolve_receiver_owners(
                    cur.orelse, env, local_ast, param_types, fn_module, bound_self,
                    memos=memos, attr_log=attr_log, possible_values=possible_values,
                    raw_assignments=raw_assignments, _depth=_depth + 1, _seen_names=_seen_names,
                )
            )
        )
    if cur_type is ast.Attribute:
        base_owners = _resolve_receiver_owners(
            cur.value, env, local_ast, param_types, fn_module, bound_self,
            memos=memos, attr_log=attr_log, possible_values=possible_values,
            raw_assignments=raw_assignments, _depth=_depth + 1, _seen_names=_seen_names,
        )
        found_attr: list[object] = []
        for base_owner in base_owners:
            eff_base = bound_self if isinstance(base_owner, super) else base_owner
            static_val = inspect.getattr_static(base_owner, cur.attr, _MISSING)
            if static_val is not _MISSING and static_val is not None:
                if attr_log is not None and not isinstance(base_owner, super):
                    attr_log.append((base_owner, cur.attr, static_val))
                if isinstance(static_val, type) or _is_walkable_object_instance(static_val, fn_module):
                    found_attr.append(static_val)
            if eff_base is not None:
                owner_cls = eff_base if isinstance(eff_base, type) else type(eff_base)
                if _is_same_module_or_first_party_type(owner_cls, fn_module):
                    found_attr.extend(_resolve_init_attr_owners(owner_cls, cur.attr, env, fn_module, memos=memos))
        return _dedup_objects(found_attr)
    if isinstance(cur, ast.Call):
        direct_callee = _resolve_ast_target(cur.func, env, attr_log=attr_log)
        is_super_call = (
            direct_callee is super
            or (isinstance(cur.func, ast.Name) and cur.func.id == "super" and cur.func.id not in env)
            or (
                isinstance(cur.func, ast.Name)
                and cur.func.id in local_ast
                and (
                    _resolve_ast_target(local_ast[cur.func.id], env, attr_log=attr_log) is super
                    or (
                        isinstance(local_ast[cur.func.id], ast.Name)
                        and local_ast[cur.func.id].id == "super"
                        and local_ast[cur.func.id].id not in env
                    )
                )
            )
            or (
                isinstance(cur.func, ast.Name)
                and possible_values is not None
                and any(pv is super for pv in possible_values.get(cur.func.id, ()))
            )
        )
        if is_super_call:
            start_cls: type | None = None
            obj_types: list[type] = []
            if cur.args:
                arg0 = _resolve_ast_target(cur.args[0], env, attr_log=attr_log)
                if isinstance(arg0, type):
                    start_cls = arg0
                if len(cur.args) >= 2:
                    for o2 in _resolve_receiver_owners(
                        cur.args[1], env, local_ast, param_types, fn_module, bound_self,
                        memos=memos, attr_log=attr_log, possible_values=possible_values,
                        raw_assignments=raw_assignments, _depth=_depth + 1, _seen_names=_seen_names,
                    ):
                        oc = o2 if isinstance(o2, type) else type(o2)
                        if oc not in obj_types:
                            obj_types.append(oc)
            else:
                def_cls = env.get("__class__")
                if isinstance(def_cls, type):
                    start_cls = def_cls
            if bound_self is not None:
                bound_cls = bound_self if isinstance(bound_self, type) else type(bound_self)
                if bound_cls not in obj_types:
                    obj_types.append(bound_cls)
            if start_cls is not None:
                supers: list[object] = []
                for oc in obj_types:
                    if issubclass(oc, start_cls):
                        supers.append(super(start_cls, oc))
                if not supers:
                    supers.append(super(start_cls, start_cls))
                return tuple(supers)
            if obj_types:
                out_sup: list[object] = []
                for oc in obj_types:
                    for c in oc.__mro__[:-1]:
                        out_sup.append(super(c, oc))
                return tuple(out_sup)
        found_call: list[object] = []
        callees: list[tuple[object, object | None]] = []
        if isinstance(cur.func, ast.Attribute):
            inner_owners = _resolve_receiver_owners(
                cur.func.value, env, local_ast, param_types, fn_module, bound_self,
                memos=memos, attr_log=attr_log, possible_values=possible_values,
                raw_assignments=raw_assignments, _depth=_depth + 1, _seen_names=_seen_names,
            )
            if direct_callee is not None:
                if inner_owners:
                    for io in inner_owners:
                        callees.append((direct_callee, bound_self if isinstance(io, super) else io))
                else:
                    callees.append((direct_callee, None))
            else:
                for io in inner_owners:
                    val = inspect.getattr_static(io, cur.func.attr, _MISSING)
                    if val is _MISSING:
                        val = getattr(io, cur.func.attr, _MISSING)
                    if val is not _MISSING:
                        callees.append((val, bound_self if isinstance(io, super) else io))
        else:
            if direct_callee is not None:
                callees.append((direct_callee, None))
            if isinstance(cur.func, ast.Name):
                if cur.func.id in local_ast:
                    lc = _resolve_ast_target(local_ast[cur.func.id], env, attr_log=attr_log)
                    if lc is not None:
                        callees.append((lc, None))
                if cur.func.id in param_types:
                    for pc in param_types[cur.func.id]:
                        callees.append((pc, None))
                if possible_values and cur.func.id in possible_values:
                    for pv in possible_values[cur.func.id]:
                        if pv is not None:
                            callees.append((pv, None))
        for callee, eff_inner in callees:
            if isinstance(callee, type):
                found_call.append(callee)
            elif callable(callee):
                found_call.extend(
                    _factory_return_types(callee, env, fn_module, memos=memos, bound_self=eff_inner)
                )
        return _dedup_objects(found_call)
    return ()


_OBJECT_CLASS_DESCRIPTOR = object.__dict__["__class__"]


def _iter_referenced_objects(
    root: object,
    *,
    max_depth: int = 16,
    fn_module: str | None = None,
    memos: _CensusMemos | None = None,
    skip_inert: bool = False,
) -> Iterator[object]:
    """Yield `root` plus nested Mapping/defaultdict/list/tuple/set/frozenset/deque/UserList/Queue/Future/ContextVar/partial/Enum/instance values."""
    seen: set[int] = set()
    stack: list[tuple[object, int]] = [(root, 0)]
    abc_memo = memos.type_abc_flags if memos is not None else None
    while stack:
        obj, depth = stack.pop()
        if obj is None:
            continue
        obj_type = type(obj)
        if obj_type in _EXACT_INERT_PRIMITIVE_TYPES:
            if not skip_inert:
                oid = id(obj)
                if oid not in seen:
                    seen.add(oid)
                    yield obj
            continue
        oid = id(obj)
        if oid in seen:
            continue
        seen.add(oid)
        if obj_type in _EXACT_LEAF_TYPES:
            yield obj
            continue
        if obj_type is type:
            yield obj
            continue
        if isinstance(obj, type):
            yield obj
            if issubclass(obj, enum.Enum):
                enum_children: list[object] = []
                try:
                    for member in obj:
                        enum_children.append(member.value)
                except Exception:  # noqa: BLE001
                    pass
                if enum_children:
                    if depth >= max_depth:
                        yield _DEPTH_CAP_EXCEEDED
                        continue
                    next_d = depth + 1
                    for ch in enum_children:
                        if not skip_inert or type(ch) not in _EXACT_INERT_PRIMITIVE_TYPES:
                            stack.append((ch, next_d))
            continue
        if obj_type is dict:
            if not skip_inert or obj is sys.modules or obj is builtins.__dict__:
                yield obj
            if obj:
                if depth >= max_depth:
                    yield _DEPTH_CAP_EXCEEDED
                    continue
                next_d = depth + 1
                if skip_inert:
                    for k, v in obj.items():
                        if type(v) not in _EXACT_INERT_PRIMITIVE_TYPES:
                            stack.append((v, next_d))
                        if type(k) not in _EXACT_INERT_PRIMITIVE_TYPES:
                            stack.append((k, next_d))
                else:
                    for k, v in obj.items():
                        stack.append((v, next_d))
                        if type(k) not in _EXACT_INERT_PRIMITIVE_TYPES:
                            stack.append((k, next_d))
            continue
        if obj_type in _EXACT_BASIC_SEQ_TYPES:
            if not skip_inert:
                yield obj
            if obj:
                if depth >= max_depth:
                    yield _DEPTH_CAP_EXCEEDED
                    continue
                next_d = depth + 1
                if skip_inert:
                    for ch in obj:
                        if type(ch) not in _EXACT_INERT_PRIMITIVE_TYPES:
                            stack.append((ch, next_d))
                else:
                    for ch in obj:
                        stack.append((ch, next_d))
            continue
        if obj_type is types.BuiltinMethodType:
            yield obj
            bound_obj = obj.__self__
            if bound_obj is not None and not _is_registered_real_module(bound_obj):
                if depth >= max_depth:
                    yield _DEPTH_CAP_EXCEEDED
                else:
                    stack.append((bound_obj, depth + 1))
            continue
        if obj_type is types.FunctionType:
            yield obj
            fn_children: list[object] = []
            fn_doc = obj.__doc__
            if type(fn_doc) not in _EXACT_INERT_PRIMITIVE_TYPES:
                fn_children.append(fn_doc)
            fn_tps = getattr(obj, "__type_params__", ())
            if fn_tps:
                fn_children.extend(fn_tps)
            fn_dict = obj.__dict__
            if fn_dict:
                wrapped = fn_dict.get("__wrapped__")
                if wrapped is not None and wrapped is not obj:
                    fn_children.append(wrapped)
                sd_reg = fn_dict.get("registry")
                is_sd_wrapper = obj.__globals__ is functools.__dict__ and isinstance(sd_reg, Mapping)
                if isinstance(sd_reg, Mapping):
                    fn_children.extend(sd_reg.values())
                for dk, dv in fn_dict.items():
                    if (
                        is_sd_wrapper
                        and dk in {"register", "dispatch", "_clear_cache"}
                        and getattr(dv, "__globals__", None) is functools.__dict__
                    ):
                        continue
                    fn_children.append(dv)
            if fn_children:
                if depth >= max_depth:
                    yield _DEPTH_CAP_EXCEEDED
                    continue
                next_d = depth + 1
                for ch in fn_children:
                    stack.append((ch, next_d))
            continue
        if obj_type is types.MethodType:
            yield obj
            m_children: list[object] = []
            bound_obj = obj.__self__
            if bound_obj is not None and not _is_registered_real_module(bound_obj):
                m_children.append(bound_obj)
            bound_fn = obj.__func__
            if bound_fn is not None:
                m_children.append(bound_fn)
            if m_children:
                if depth >= max_depth:
                    yield _DEPTH_CAP_EXCEEDED
                    continue
                next_d = depth + 1
                for ch in m_children:
                    stack.append((ch, next_d))
            continue
        if abc_memo is not None:
            abc_flags = abc_memo.get(obj_type)
            if abc_flags is None:
                if (
                    inspect.getattr_static(obj_type, "__class__", None) is _OBJECT_CLASS_DESCRIPTOR
                    and inspect.getattr_static(obj_type, "__getattribute__", None) is object.__getattribute__
                ):
                    abc_flags = (
                        (1 if isinstance(obj, (Iterator, AsyncIterator)) else 0)
                        | (2 if (isinstance(obj, Mapping) and not isinstance(obj, os._Environ)) else 0)
                        | (4 if isinstance(obj, MappingView) else 0)
                        | (8 if isinstance(obj, AbstractSet) else 0)
                    )
                else:
                    abc_flags = -1
                abc_memo[obj_type] = abc_flags
            if abc_flags >= 0:
                is_iter_obj = bool(abc_flags & 1)
                is_non_env_map = bool(abc_flags & 2)
                is_map_view = bool(abc_flags & 4)
                is_abs_set = bool(abc_flags & 8)
            else:
                is_iter_obj = isinstance(obj, (Iterator, AsyncIterator))
                is_non_env_map = _is_non_env_mapping(obj)
                is_map_view = isinstance(obj, MappingView)
                is_abs_set = isinstance(obj, AbstractSet)
        else:
            is_iter_obj = isinstance(obj, (Iterator, AsyncIterator))
            is_non_env_map = _is_non_env_mapping(obj)
            is_map_view = isinstance(obj, MappingView)
            is_abs_set = isinstance(obj, AbstractSet)
        if (
            obj_type in weakref.ProxyTypes
            or (_CTYPES_CDATA_TYPES and isinstance(obj, _CTYPES_CDATA_TYPES))
            or (
                isinstance(obj, _LRU_CACHE_WRAPPER_TYPE)
                and id(obj) not in _ALLOWED_STDLIB_LRU_CACHE_IDS
                and obj.cache_info().currsize > 0
            )
            or isinstance(
                obj,
                (
                    queue.SimpleQueue,
                    types.GeneratorType,
                    types.AsyncGeneratorType,
                    types.CoroutineType,
                    types.CellType,
                    weakref.finalize,
                    contextlib.ExitStack,
                    contextlib.AsyncExitStack,
                ),
            )
            or (is_iter_obj and not _is_walkable_object_instance(obj, fn_module))
        ):
            yield _OPAQUE_HOLDER_FORBIDDEN
            continue
        yield obj
        children: list[object] = []
        if isinstance(obj, weakref.ReferenceType):
            wr_target = obj()
            if wr_target is not None:
                children.append(wr_target)
        elif isinstance(obj, queue.Queue):
            q_buf = getattr(obj, "queue", None)
            if q_buf is not None:
                try:
                    children.extend(tuple(q_buf))
                except Exception:  # noqa: BLE001
                    yield _OPAQUE_HOLDER_FORBIDDEN
        elif isinstance(obj, asyncio.Queue):
            q_buf = getattr(obj, "_queue", _MISSING)
            if q_buf is _MISSING:
                yield _OPAQUE_HOLDER_FORBIDDEN
            else:
                try:
                    children.extend(tuple(q_buf))
                except Exception:  # noqa: BLE001
                    yield _OPAQUE_HOLDER_FORBIDDEN
        elif isinstance(obj, concurrent.futures.Future):
            f_res = getattr(obj, "_result", None)
            if f_res is not None:
                children.append(f_res)
            f_exc = getattr(obj, "_exception", None)
            if f_exc is not None:
                children.append(f_exc)
            for cb in getattr(obj, "_done_callbacks", ()) or ():
                children.append(cb)
        elif isinstance(obj, _ASYNCIO_FUTURE_TYPES):
            if isinstance(obj, asyncio.Task):
                yield _OPAQUE_HOLDER_FORBIDDEN
                continue
            try:
                f_res = getattr(obj, "_result", _MISSING)
                f_exc = getattr(obj, "_exception", _MISSING)
                f_cbs = getattr(obj, "_callbacks", _MISSING)
            except Exception:  # noqa: BLE001
                yield _OPAQUE_HOLDER_FORBIDDEN
            else:
                if f_res is _MISSING or f_exc is _MISSING or f_cbs is _MISSING:
                    yield _OPAQUE_HOLDER_FORBIDDEN
                else:
                    if f_res is not None:
                        children.append(f_res)
                    if f_exc is not None:
                        children.append(f_exc)
                    if f_cbs is not None:
                        try:
                            for cb_entry in tuple(f_cbs):
                                if isinstance(cb_entry, tuple) and cb_entry:
                                    children.append(cb_entry[0])
                                else:
                                    children.append(cb_entry)
                        except Exception:  # noqa: BLE001
                            yield _OPAQUE_HOLDER_FORBIDDEN
        elif isinstance(obj, functools.partial):
            p_base, _, _ = _unwrap_runtime_partial(obj)
            if not (isinstance(p_base, type) and issubclass(p_base, (Response, StarletteHTTPException))):
                children.append(obj.func)
            for arg in obj.args or ():
                children.append(arg)
            for val in (obj.keywords or {}).values():
                children.append(val)
        elif isinstance(obj, functools.partialmethod):
            children.append(obj.func)
            for arg in obj.args or ():
                children.append(arg)
            for val in (obj.keywords or {}).values():
                children.append(val)
        elif isinstance(obj, functools.singledispatchmethod):
            children.append(obj.func)
            reg = getattr(getattr(obj, "dispatcher", None), "registry", None)
            if isinstance(reg, Mapping):
                children.extend(reg.values())
        elif isinstance(obj, (operator.methodcaller, operator.itemgetter)):
            try:
                reduced = obj.__reduce__()
            except Exception:  # noqa: BLE001
                yield _OPAQUE_HOLDER_FORBIDDEN
            else:
                if not (isinstance(reduced, tuple) and len(reduced) >= 2 and isinstance(reduced[1], tuple)):
                    yield _OPAQUE_HOLDER_FORBIDDEN
                else:
                    r_ctor, r_args = reduced[0], reduced[1]
                    if isinstance(r_ctor, functools.partial):
                        _, p_args, p_kw = _unwrap_runtime_partial(r_ctor)
                        children.extend(p_args)
                        children.extend(p_kw.values())
                    children.extend(r_args)
                    for extra in reduced[2:]:
                        if extra is not None:
                            children.append(extra)
        elif isinstance(obj, (types.BuiltinMethodType, types.MethodWrapperType, types.MethodType)):
            bound_obj = getattr(obj, "__self__", None)
            if bound_obj is not None and not _is_registered_real_module(bound_obj):
                children.append(bound_obj)
            if isinstance(obj, types.MethodType):
                bound_fn = getattr(obj, "__func__", None)
                if bound_fn is not None:
                    children.append(bound_fn)
        elif isinstance(obj, property):
            for acc in (obj.fget, obj.fset, obj.fdel):
                if acc is not None:
                    children.append(acc)
        elif isinstance(obj, (classmethod, staticmethod)):
            cm_fn = getattr(obj, "__func__", None)
            if cm_fn is not None:
                children.append(cm_fn)
        elif isinstance(obj, slice):
            for s_part in (obj.start, obj.stop, obj.step):
                if s_part is not None:
                    children.append(s_part)
        elif isinstance(obj, BaseException):
            exc_args = getattr(obj, "args", None)
            if isinstance(exc_args, tuple):
                children.extend(exc_args)
            elif exc_args is not None:
                children.append(exc_args)
            for exc_attr in ("__cause__", "__context__", "__notes__", "exceptions"):
                exc_val = getattr(obj, exc_attr, None)
                if exc_val is not None:
                    children.append(exc_val)
        elif isinstance(obj, contextvars.Token):
            t_var = getattr(obj, "var", None)
            if t_var is not None:
                children.append(t_var)
            t_old = getattr(obj, "old_value", contextvars.Token.MISSING)
            if t_old is not contextvars.Token.MISSING and t_old is not None:
                children.append(t_old)
        elif _TYPE_ALIAS_TYPES and isinstance(obj, _TYPE_ALIAS_TYPES):
            try:
                ta_val = obj.__value__
            except Exception:  # noqa: BLE001 — lazy PEP 649 evaluator audited separately
                ta_val = None
            if ta_val is not None:
                children.append(ta_val)
            for tp in getattr(obj, "__type_params__", ()) or ():
                children.append(tp)
        elif _NEW_TYPE_TYPES and isinstance(obj, _NEW_TYPE_TYPES):
            children.append(obj.__supertype__)
        elif _TYPE_VAR_TYPES and isinstance(obj, _TYPE_VAR_TYPES):
            children.extend(_typevar_targets(obj))
        elif isinstance(obj, dataclasses.InitVar):
            children.append(obj.type)
        elif isinstance(obj, (types.GenericAlias, types.UnionType)) or (
            not isinstance(obj, type) and typing.get_origin(obj) is not None
        ):
            t_origin = typing.get_origin(obj)
            if t_origin is not None:
                children.append(t_origin)
            children.extend(typing.get_args(obj))
            for meta_item in getattr(obj, "__metadata__", ()) or ():
                children.append(meta_item)
        elif is_non_env_map:
            if isinstance(obj, collections.ChainMap):
                cm_maps = getattr(obj, "maps", _MISSING)
                if cm_maps is _MISSING:
                    yield _OPAQUE_HOLDER_FORBIDDEN
                else:
                    try:
                        children.extend(tuple(cm_maps))
                    except Exception:  # noqa: BLE001
                        yield _OPAQUE_HOLDER_FORBIDDEN
            if isinstance(obj, collections.defaultdict):
                try:
                    dd_factory = obj.default_factory
                except Exception:  # noqa: BLE001
                    yield _OPAQUE_HOLDER_FORBIDDEN
                    dd_factory = None
                if dd_factory is not None:
                    children.append(dd_factory)
            try:
                items = tuple(obj.items())
            except Exception:  # noqa: BLE001
                yield _OPAQUE_HOLDER_FORBIDDEN
                items = ()
            for k, v in items:
                children.append(v)
                if type(k) not in _EXACT_INERT_PRIMITIVE_TYPES:
                    children.append(k)
        elif isinstance(obj, (list, tuple, set, frozenset, collections.deque)):
            children.extend(obj)
        elif is_map_view:
            if not isinstance(getattr(obj, "_mapping", None), os._Environ):
                try:
                    children.extend(tuple(obj))
                except Exception:  # noqa: BLE001
                    yield _OPAQUE_HOLDER_FORBIDDEN
        elif is_abs_set:
            try:
                children.extend(tuple(obj))
            except Exception:  # noqa: BLE001
                yield _OPAQUE_HOLDER_FORBIDDEN
        elif isinstance(obj, contextvars.ContextVar):
            try:
                cval = obj.get()
            except LookupError:
                cval = _MISSING
            if cval is not _MISSING:
                children.append(cval)
            try:
                cdef = contextvars.Context().run(obj.get)
            except LookupError:
                cdef = _MISSING
            if cdef is not _MISSING and cdef is not cval:
                children.append(cdef)
        elif isinstance(obj, type) and issubclass(obj, enum.Enum):
            try:
                for member in obj:
                    children.append(member.value)
            except Exception:  # noqa: BLE001
                pass
        elif isinstance(obj, enum.Enum):
            children.append(obj.value)
        if not isinstance(obj, type) and not _is_registered_real_module(obj):
            try:
                wrapped = object.__getattribute__(obj, "__wrapped__")
            except Exception:  # noqa: BLE001
                wrapped = None
            if wrapped is not None and wrapped is not obj:
                children.append(wrapped)
        if isinstance(obj, types.FunctionType):
            fn_doc = getattr(obj, "__doc__", None)
            if type(fn_doc) not in _EXACT_INERT_PRIMITIVE_TYPES:
                children.append(fn_doc)
            for tp in getattr(obj, "__type_params__", ()) or ():
                children.append(tp)
        if callable(obj) and not isinstance(obj, type):
            sd_reg = getattr(obj, "registry", None)
            if isinstance(sd_reg, Mapping):
                children.extend(sd_reg.values())
        if _should_walk_instance_fields(obj):
            if type(obj) in (logging.Logger, logging.RootLogger):
                # Never walk process-global `parent`/`manager`/`handlers` into `logging.root` /
                # `StreamHandler.stream` (`sys.stderr`); fail closed on any non-stock custom attribute.
                for fkey, fval in _iter_instance_field_items(obj, memos=memos):
                    if fkey in _STOCK_LOGGER_DICT_KEYS:
                        continue
                    yield _OPAQUE_HOLDER_FORBIDDEN
                    children.append(fval)
            elif isinstance(obj, (FastAPI, Starlette, APIRouter, Router)):
                skip_app_keys = {
                    "dict:routes",
                    "dict:router",
                    "dict:middleware_stack",
                    "dict:exception_handlers",
                    "dict:user_middleware",
                    "dict:lifespan_context",
                    "dict:webhooks",
                    "dict:default",
                    "dict:dependency_overrides_provider",
                    "dict:openapi",
                }
                for fkey, fval in _iter_instance_field_items(obj, memos=memos):
                    if fkey in skip_app_keys:
                        continue
                    if fkey == "dict:default_response_class":
                        unwrapped = fval.value if type(fval) is DefaultPlaceholder else fval
                        if unwrapped is JSONResponse:
                            continue
                    children.append(fval)
            elif (
                isinstance(obj, functools.singledispatchmethod)
                or (obj_type.__module__ == "functools" and obj_type.__name__ == "_singledispatchmethod_get")
                or (
                    isinstance(obj, types.FunctionType)
                    and obj.__globals__ is functools.__dict__
                    and isinstance(getattr(obj, "registry", None), Mapping)
                )
            ):
                is_sd_wrapper = (
                    isinstance(obj, types.FunctionType)
                    and obj.__globals__ is functools.__dict__
                    and isinstance(getattr(obj, "registry", None), Mapping)
                )
                for fkey, fval in _iter_instance_field_items(obj, memos=memos):
                    if (
                        is_sd_wrapper
                        and fkey in {"dict:register", "dict:dispatch", "dict:_clear_cache"}
                        and getattr(fval, "__globals__", None) is functools.__dict__
                    ):
                        continue
                    if (
                        isinstance(obj, functools.singledispatchmethod)
                        and fkey == "dict:dispatcher"
                        and getattr(fval, "__globals__", None) is functools.__dict__
                    ):
                        continue
                    if (
                        obj_type.__module__ == "functools"
                        and obj_type.__name__ == "_singledispatchmethod_get"
                        and fkey == "dict:_dispatch"
                        and getattr(fval, "__globals__", None) is functools.__dict__
                    ):
                        continue
                    children.append(fval)
            else:
                children.extend(_iter_instance_field_values(obj, memos=memos))
        if children:
            if depth >= max_depth:
                yield _DEPTH_CAP_EXCEEDED
                continue
            for ch in children:
                if not skip_inert or type(ch) not in _EXACT_INERT_PRIMITIVE_TYPES:
                    stack.append((ch, depth + 1))


def _is_first_party_or_closure_callable(
    cand: object,
    fn_module: str | None,
    closure_ids: set[int],
) -> bool:
    if not callable(cand) or isinstance(cand, type) or inspect.isbuiltin(cand):
        return False
    base = cand.func if isinstance(cand, functools.partial) else cand
    if not callable(base) or isinstance(base, type) or inspect.isbuiltin(base):
        return False
    for h_layer, _ in _iter_callable_layers(base):
        h_mod = getattr(h_layer, "__module__", None) or ""
        if (
            (bool(fn_module) and h_mod == fn_module)
            or _is_first_party_module_name(h_mod)
            or id(cand) in closure_ids
            or id(base) in closure_ids
            or id(h_layer) in closure_ids
        ):
            return True
    return False


_DUNDER_PROTOCOLS: tuple[str, ...] = (
    "__new__",
    "__enter__",
    "__aenter__",
    "__getattr__",
    "__getattribute__",
    "__getitem__",
    "__iter__",
    "__aiter__",
    "__next__",
    "__anext__",
)
_SETATTR_LIKE_CALLABLES: tuple[object, ...] = (
    setattr,
    delattr,
    object.__setattr__,
    object.__delattr__,
)
_ITEM_MUTATOR_CALLABLES: tuple[object, ...] = (
    operator.setitem,
    operator.delitem,
)
_SETATTR_LIKE_CALLABLE_IDS: frozenset[int] = frozenset(id(x) for x in _SETATTR_LIKE_CALLABLES)
_ITEM_MUTATOR_CALLABLE_IDS: frozenset[int] = frozenset(id(x) for x in _ITEM_MUTATOR_CALLABLES)
_SPECIAL_CALL_TARGET_IDS: frozenset[int] = frozenset({
    id(functools.partial),
    id(getattr),
    id(type),
    id(operator.methodcaller),
    id(operator.attrgetter),
    *_SETATTR_LIKE_CALLABLE_IDS,
    *_ITEM_MUTATOR_CALLABLE_IDS,
})
_RESPONSE_AND_EXC_NAMES: frozenset[str] = _RESPONSE_CLASS_NAMES_ALL | frozenset({"HTTPException", "StarletteHTTPException"})
_SKIPPABLE_PYD_DC_CLASS_ATTRS: frozenset[str] = frozenset({
    "__dataclass_fields__",
    "__dataclass_params__",
    "__class_vars__",
    "__private_attributes__",
    "__signature__",
    "__fields__",
    "model_fields",
    "model_computed_fields",
    "model_config",
})


def _is_skippable_class_member(attr_name: str, raw_member: object) -> bool:
    if attr_name in _INERT_PRIMITIVE_CLASS_DUNDERS:
        return type(raw_member) in _EXACT_INERT_PRIMITIVE_TYPES
    if attr_name in {"__dict__", "__weakref__"}:
        return isinstance(raw_member, (types.GetSetDescriptorType, types.MemberDescriptorType))
    if attr_name in _STR_TUPLE_CLASS_DUNDERS:
        return type(raw_member) is tuple and all(type(x) is str for x in raw_member)
    if attr_name == "__slots__":
        return type(raw_member) is str or (
            type(raw_member) is tuple and all(type(x) is str for x in raw_member)
        )
    if attr_name == "__annotations__":
        # Audited explicitly via `_raw_annotations(base)` below (fail closed if non-dict).
        return type(raw_member) is dict
    return attr_name.startswith("__pydantic_") or attr_name in _SKIPPABLE_PYD_DC_CLASS_ATTRS


def _operator_attr_names(obj: object) -> tuple[str, ...]:
    if not isinstance(obj, (operator.methodcaller, operator.attrgetter)):
        return ()
    try:
        reduced = obj.__reduce__()
        if isinstance(reduced, tuple) and len(reduced) >= 2:
            if isinstance(obj, operator.methodcaller):
                if isinstance(reduced[0], functools.partial):
                    _, p_args, _ = _unwrap_runtime_partial(reduced[0])
                    name = p_args[0] if p_args else None
                elif reduced[1]:
                    name = reduced[1][0]
                else:
                    name = None
                return (name,) if isinstance(name, str) else ()
            if reduced[1]:
                return tuple(a for a in reduced[1] if isinstance(a, str))
    except Exception:  # noqa: BLE001
        return ()
    return ()


def _dependant_memo_sig(dependant: object | None) -> tuple[object, ...]:
    if dependant is None:
        return ()
    deps = getattr(dependant, "dependencies", None)
    if not deps:
        return ()
    return tuple(
        (str(getattr(d, "name", None) or ""), id(getattr(d, "call", None)), _dependant_memo_sig(d))
        for d in deps
    )


_INERT_PRIMITIVE_CLASS_DUNDERS: frozenset[str] = frozenset({
    "__doc__",
    "__module__",
    "__qualname__",
    "__firstlineno__",
})
_STR_TUPLE_CLASS_DUNDERS: frozenset[str] = frozenset({
    "__static_attributes__",
    "__match_args__",
})
_FORBIDDEN_ANNOTATE_OPCODES: frozenset[str] = frozenset({
    "IMPORT_NAME",
    "IMPORT_FROM",
    "STORE_GLOBAL",
    "DELETE_GLOBAL",
    "STORE_ATTR",
    "DELETE_ATTR",
    "DELETE_SUBSCR",
    "STORE_NAME",
    "DELETE_NAME",
})
_STDLIB_TYPING_GLOBALS: tuple[dict[str, object], ...] = tuple(
    d
    for d in (
        typing.__dict__,
        getattr(_typing_extensions, "__dict__", None),
        getattr(_annotationlib, "__dict__", None),
    )
    if isinstance(d, dict)
)


@functools.lru_cache(maxsize=4096)
def _analyze_annotate_code(
    code: types.CodeType,
) -> tuple[bool, bool, bool, bool, tuple[dis.Instruction, ...]]:
    """Pure immutable bytecode summary for PEP 649/695 annotate/evaluator `types.CodeType` objects."""
    has_bad = (
        code.co_name == "<lambda>"
        or any(isinstance(c, types.CodeType) for c in code.co_consts)
        or bool(set(code.co_names) & _REFLECTIVE_SYNTH_DUNDERS)
    )
    if has_bad:
        return (True, False, False, True, ())
    instrs = _cached_code_instructions(code)
    has_forbidden_op = any(
        ins.opname in _FORBIDDEN_ANNOTATE_OPCODES or ins.opname == "CALL_FUNCTION_EX"
        for ins in instrs
    )
    if has_forbidden_op:
        return (False, False, False, True, instrs)
    is_compiler_synth = (
        code.co_name == "__annotate__"
        or (
            code.co_argcount == 1
            and code.co_varnames[:1] in {("format",), (".format",)}
            and any(
                ins.opname == "LOAD_COMMON_CONSTANT" and ins.argval is NotImplementedError
                for ins in instrs
            )
        )
    )
    has_call_instr = any(
        ins.opname in {"CALL", "CALL_KW", "CALL_FUNCTION_EX", "CALL_INTRINSIC_1", "CALL_INTRINSIC_2"}
        for ins in instrs
    )
    return (False, is_compiler_synth, has_call_instr, False, instrs)


def _get_pydantic_generic_param_spec(target: object) -> tuple[type, tuple[object, ...]] | None:
    """Return `(origin_cls, type_args)` iff `target` is a genuine parameterized Pydantic v2 `Generic[T]` model."""
    if not (isinstance(target, type) and issubclass(target, pydantic.BaseModel)):
        return None
    meta = target.__dict__.get("__pydantic_generic_metadata__")
    if not isinstance(meta, dict):
        return None
    origin = meta.get("origin")
    args = meta.get("args")
    if (
        not isinstance(origin, type)
        or origin is target
        or origin not in target.__mro__
        or not issubclass(origin, pydantic.BaseModel)
        or not isinstance(args, tuple)
        or not args
    ):
        return None
    for attr_name in target.__dict__.keys():
        if not (attr_name.startswith("__pydantic_") or attr_name in _PYDANTIC_GENERIC_SYNTH_ATTRS):
            return None
    return (origin, args)


def _inspect_single_layer(
    target: object,
    bound_self: object | None,
    *,
    active: set[tuple[object, ...]],
    call_seen: set[tuple[object, ...]],
    cycle_seen: set[tuple[object, ...]] | None = None,
    require_source: bool,
    memo: dict[tuple[object, ...], bool] | None,
    memos: _CensusMemos | None = None,
    dependant: object | None = None,
    pending_clean: tuple[list[tuple[int, object]], list[tuple[tuple[int, int, str | None], object, object | None]], list[tuple[tuple[int, int, bool, str | None], object, object | None]]] | None = None,
) -> tuple[bool, str | None, bool]:
    """Inspect one concrete callable layer (`target`, optional `bound_self`) with per-call cycle-safe memoization."""
    if dependant is None:
        visit_key: tuple[object, ...] = (id(target), id(bound_self) if bound_self is not None else 0)
    else:
        dep_sig = _dependant_memo_sig(dependant)
        visit_key = (
            (id(target), id(bound_self) if bound_self is not None else 0, dep_sig)
            if dep_sig
            else (id(target), id(bound_self) if bound_self is not None else 0)
        )
    if memo is not None and visit_key in memo:
        return (memo[visit_key], None, False)
    if visit_key in active:
        return (False, None, True)
    if visit_key in call_seen:
        return (False, None, bool(cycle_seen and visit_key in cycle_seen))

    syntax, parse_err = _parse_callable_syntax(target)
    if syntax is None:
        generic_spec = _get_pydantic_generic_param_spec(target)
        if generic_spec is not None:
            origin_cls, generic_args = generic_spec
            active.add(visit_key)
            try:
                sub_html, sub_err, sub_cycle = _inspect_single_layer(
                    origin_cls,
                    None,
                    active=active,
                    call_seen=call_seen,
                    cycle_seen=cycle_seen,
                    require_source=require_source,
                    memo=memo,
                    memos=memos,
                    pending_clean=pending_clean,
                )
                if sub_html or sub_err is not None:
                    if sub_html and memo is not None:
                        memo[visit_key] = True
                    return (sub_html, sub_err, False)
                any_gen_cycle = sub_cycle
                eff_memos = memos if memos is not None else _CensusMemos()
                eff_body_memo = memo if memo is not None else eff_memos.body_memo
                eff_ann_memo = eff_memos.ann_memo
                target_mod = getattr(target, "__module__", None)
                for g_arg in generic_args:
                    if g_arg is target:
                        any_gen_cycle = True
                        continue
                    a_html, a_err = _audit_type_annotation(
                        g_arg,
                        ep_mod=target_mod,
                        body_memo=eff_body_memo,
                        ann_memo=eff_ann_memo,
                        memos=eff_memos,
                        seen_types=eff_memos.audited_param_types,
                        active=active,
                    )
                    if a_html or a_err is not None:
                        if a_html and memo is not None:
                            memo[visit_key] = True
                        return (a_html, a_err, False)
                call_seen.add(visit_key)
                if any_gen_cycle and cycle_seen is not None:
                    cycle_seen.add(visit_key)
                if memo is not None and not any_gen_cycle:
                    memo[visit_key] = False
                return (False, None, any_gen_cycle)
            finally:
                active.discard(visit_key)
        if not require_source and _is_allowed_synthesized_callable(target, bound_self, memos=memos):
            return (False, None, False)
        if require_source:
            return (False, f"unrecognised route shape: {parse_err or 'could not inspect callable source'}", False)
        if memo is not None:
            memo[visit_key] = True
        return (True, None, False)

    active.add(visit_key)
    any_cycle = False
    attr_log: list[tuple[object, str, object]] | None = None
    ann_memo = memos.ann_memo if memos is not None else None
    try:
        if syntax.has_static_header_mutation or syntax.has_forbidden_reflective_attr or syntax.has_forbidden_setattr_attr:
            if memo is not None:
                memo[visit_key] = True
            return (True, None, False)

        env, local_import_names, local_ast, possible_values, local_response_classes, _ = (
            _collect_symbol_env(target, syntax.tree, bound_self=bound_self, syntax=syntax, attr_log=attr_log)
        )
        imported_module_bound_names: set[str] = set()
        for imp_node in (*syntax.imports, *syntax.nested_imports):
            if isinstance(imp_node, ast.Import):
                for imp_alias in imp_node.names:
                    imported_module_bound_names.add(imp_alias.asname or imp_alias.name.split(".", 1)[0])
            elif isinstance(imp_node, ast.ImportFrom):
                for imp_alias in imp_node.names:
                    if imp_alias.name == "*":
                        continue
                    bound = imp_alias.asname or imp_alias.name
                    env_v = env.get(bound)
                    pvs = possible_values.get(bound, ()) if possible_values else ()
                    if (
                        isinstance(env_v, types.ModuleType)
                        or any(isinstance(pv, types.ModuleType) for pv in pvs)
                        or (env_v in (None, _LOCAL_SHADOW_SENTINEL) and not pvs)
                    ):
                        imported_module_bound_names.add(bound)

        # Refuse direct/dotted module-attribute mutation/deletion (including across `env`, `possible_values`,
        # `local_ast`, `nested_imports`, and module-holding containers) fail-closed.
        def _mut_target_touches_module(target_expr: ast.AST) -> bool:
            chain_attrs: list[str] = []
            root_expr: ast.AST = target_expr
            while isinstance(root_expr, ast.Attribute):
                chain_attrs.append(root_expr.attr)
                root_expr = root_expr.value
            chain_attrs.reverse()

            roots: list[object] = []
            seen_root_ids: set[int] = set()

            def _add_root(obj: object) -> None:
                if obj is None or obj is _LOCAL_SHADOW_SENTINEL or obj is _MISSING:
                    return
                oid = id(obj)
                if oid not in seen_root_ids:
                    seen_root_ids.add(oid)
                    roots.append(obj)

            _add_root(_resolve_ast_target(root_expr, env, attr_log=attr_log))
            if isinstance(root_expr, ast.Name):
                if root_expr.id in imported_module_bound_names:
                    return True
                seen_names_r: set[str] = set()
                pending_names: list[str] = [root_expr.id]
                while pending_names:
                    nm = pending_names.pop()
                    if nm in seen_names_r:
                        continue
                    seen_names_r.add(nm)
                    if nm in imported_module_bound_names:
                        return True
                    _add_root(env.get(nm))
                    if possible_values and nm in possible_values:
                        for pv in possible_values[nm]:
                            _add_root(pv)
                    if nm in local_import_names:
                        _add_root(sys.modules.get(local_import_names[nm]))
                        _add_root(sys.modules.get(local_import_names[nm].split(".", 1)[0]))
                    if nm in local_ast:
                        rhs_r = local_ast[nm]
                        if isinstance(rhs_r, ast.Name):
                            pending_names.append(rhs_r.id)
                        else:
                            _add_root(_resolve_ast_target(rhs_r, env, attr_log=attr_log))
            elif isinstance(root_expr, ast.Subscript):
                sub_base: ast.AST = root_expr.value
                while isinstance(sub_base, ast.Subscript):
                    sub_base = sub_base.value
                sub_cands: list[object] = []
                sb_direct = _resolve_ast_target(sub_base, env, attr_log=attr_log)
                if sb_direct is not None:
                    sub_cands.append(sb_direct)
                if isinstance(sub_base, ast.Name):
                    if sub_base.id in local_ast:
                        for sub_node in ast.walk(local_ast[sub_base.id]):
                            if isinstance(sub_node, ast.Name):
                                if sub_node.id in imported_module_bound_names:
                                    return True
                                sub_cands.append(env.get(sub_node.id))
                                if possible_values and sub_node.id in possible_values:
                                    sub_cands.extend(possible_values[sub_node.id])
                    if possible_values and sub_base.id in possible_values:
                        sub_cands.extend(possible_values[sub_base.id])
                for sc in sub_cands:
                    if isinstance(sc, types.ModuleType):
                        return True
                    if isinstance(sc, (list, tuple, set, frozenset)):
                        if any(isinstance(elt, types.ModuleType) for elt in sc):
                            return True
                    elif isinstance(sc, dict):
                        if any(isinstance(v, types.ModuleType) for v in sc.values()):
                            return True
            elif isinstance(root_expr, ast.Call):
                call_fn = _resolve_ast_target(root_expr.func, env, attr_log=attr_log)
                if call_fn is getattr or (
                    isinstance(root_expr.func, ast.Name)
                    and root_expr.func.id == "getattr"
                    and root_expr.func.id not in env
                ):
                    return True

            for r_obj in roots:
                cur_obj: object = r_obj
                if isinstance(cur_obj, types.ModuleType):
                    if not chain_attrs:
                        return True
                for step in chain_attrs:
                    was_mod = isinstance(cur_obj, types.ModuleType)
                    nxt = getattr(cur_obj, step, _MISSING)
                    if nxt is _MISSING:
                        if was_mod:
                            return True
                        break
                    cur_obj = nxt
                    if isinstance(cur_obj, types.ModuleType):
                        return True
                if isinstance(cur_obj, types.ModuleType):
                    return True
            return False

        for mut_attr in syntax.attr_mutation_targets:
            if _mut_target_touches_module(mut_attr.value):
                if memo is not None:
                    memo[visit_key] = True
                return (True, None, False)
        fn_module = getattr(target, "__module__", None)
        mod_mutated_globals = _get_module_mutated_globals(target, fn_module)
        local_imp_keys = frozenset(local_import_names.keys())
        if mod_mutated_globals is None:
            eff_mutated_globals = (
                (frozenset(env.keys()) - frozenset(local_ast.keys()))
                | syntax.global_or_nonlocal_names
                | local_imp_keys
            )
        else:
            eff_mutated_globals = mod_mutated_globals | syntax.global_or_nonlocal_names | local_imp_keys
        local_load_counts = dict(syntax.name_load_counts)
        mod_bucket = "<first_party>" if _is_first_party_module_name(fn_module) else fn_module
        param_types = (
            _extract_param_types(target, env, fn_module, memos=memos, dependant=dependant)
            if (syntax.has_attr_nodes or dependant is not None or bool(syntax.call_nodes))
            else {}
        )
        closure_ids: set[int] = set()
        for cell in getattr(target, "__closure__", None) or ():
            try:
                closure_ids.add(id(cell.cell_contents))
            except ValueError:
                pass

        referenced_callables: list[tuple[object, object | None]] = []
        referenced_seen: set[tuple[int, int]] = set()
        checked_ref_keys: set[tuple[int, int, bool]] = set()
        dunder_checked_cls: set[tuple[int, int]] = set()
        dunder_checked_objs: list[object] = []
        audited_annotate_funcs: set[int] = set()
        audited_annotate_records: list[tuple[int, int, object, object | None]] = []
        promotable_ref_entries: list[tuple[int, int, bool, object, object | None]] = []
        saw_locals_class = False
        saw_response_partial = False
        ref_entries: list[tuple[object, object | None, bool]] = []
        if pending_clean is not None:
            p_cls_list, p_af_list, p_rk_list, ip_cls, ip_af, ip_rk = pending_clean
        else:
            p_cls_list = p_af_list = p_rk_list = None
            ip_cls = ip_af = ip_rk = None

        def _enqueue_ref_callable(fn_item: object, owner_item: object | None) -> None:
            if not callable(fn_item) or isinstance(fn_item, type) or inspect.isbuiltin(fn_item):
                return
            rc_key = (id(fn_item), id(owner_item) if owner_item is not None else 0)
            if rc_key not in referenced_seen:
                referenced_seen.add(rc_key)
                referenced_callables.append((fn_item, owner_item))

        def _audit_annotate_func(af: object, owner_obj: object | None) -> None:
            """Audit PEP 649 `__annotate__`/`__annotate_func__` & PEP 695 evaluator bytecode, globals, closures, and AST."""
            nonlocal any_cycle
            if af is None or id(af) in audited_annotate_funcs:
                return
            af_id = id(af)
            af_owner_id = id(owner_obj) if owner_obj is not None else 0
            if not closure_ids:
                af_memo_key = (af_id, af_owner_id, mod_bucket)
                if memos is not None and af_memo_key in memos.clean_annotate_funcs:
                    return
                if ip_af is not None and af_memo_key in ip_af:
                    any_cycle = True
                    return
            audited_annotate_funcs.add(af_id)
            if not closure_ids:
                audited_annotate_records.append((af_id, af_owner_id, af, owner_obj))
            if type(af).__module__ == "_typing" and type(af).__name__ == "_ConstEvaluator":
                try:
                    ce_val = af(1)
                except Exception:  # noqa: BLE001
                    ref_entries.append((_OPAQUE_HOLDER_FORBIDDEN, None, True))
                else:
                    if ce_val is not None and not any(ce_val is s for s in _NO_DEFAULT_SENTINELS):
                        ref_entries.append((ce_val, owner_obj, True))
                return
            if not isinstance(af, types.FunctionType):
                ref_entries.append((_OPAQUE_HOLDER_FORBIDDEN, None, True))
                ref_entries.append((af, owner_obj, True))
                _enqueue_ref_callable(af, owner_obj)
                return
            for d_val in getattr(af, "__defaults__", None) or ():
                if d_val is not None:
                    ref_entries.append((d_val, None, True))
            for d_val in (getattr(af, "__kwdefaults__", None) or {}).values():
                if d_val is not None:
                    ref_entries.append((d_val, None, True))
            if af.__dict__:
                for fval in _iter_instance_field_values(af, memos=memos):
                    if fval is not None:
                        ref_entries.append((fval, None, True))
            fn_globals = af.__globals__
            if any(fn_globals is g for g in _STDLIB_TYPING_GLOBALS):
                for cell in getattr(af, "__closure__", None) or ():
                    try:
                        cval = cell.cell_contents
                    except ValueError:
                        continue
                    if isinstance(cval, types.FunctionType):
                        _audit_annotate_func(cval, owner_obj)
                    elif cval is not None:
                        ref_entries.append((cval, owner_obj, False))
                return
            code = af.__code__
            has_bad_code, is_compiler_synth, has_call_instr, has_forbidden_op, instrs = _analyze_annotate_code(code)
            if has_bad_code or has_forbidden_op or _is_dynamic_exec_callable(af, memos=memos):
                ref_entries.append((_OPAQUE_HOLDER_FORBIDDEN, None, True))
                return
            af_closure: dict[str, object] = {}
            classdict_map: dict[str, object] = {}
            owner_dict = getattr(owner_obj, "__dict__", {}) if isinstance(owner_obj, type) else {}
            for fv_name, cell in zip(code.co_freevars, getattr(af, "__closure__", None) or ()):
                try:
                    cval = cell.cell_contents
                except ValueError:
                    continue
                af_closure[fv_name] = cval
                if fv_name == "__classdict__" and isinstance(cval, dict):
                    classdict_map = cval
                    for ck, cv in cval.items():
                        if ck != "__classdictcell__" and ck not in owner_dict and cv is not None:
                            ref_entries.append((cv, owner_obj, False))
                elif cval is not None:
                    ref_entries.append((cval, owner_obj, False))

            def _record_annotate_val(val: object) -> bool:
                if val is _MISSING or val is None:
                    return False
                is_disallowed_resp = isinstance(val, type) and (
                    (issubclass(val, Response) and (val not in _ALLOWED_BUILTIN_RESPONSE_CLASSES or has_call_instr))
                    or (
                        issubclass(val, StarletteHTTPException)
                        and (val not in _ALLOWED_BUILTIN_HTTP_EXCEPTION_CLASSES or has_call_instr)
                    )
                )
                if (
                    _is_forbidden_reflective_object(val, memos=memos)
                    or id(val) in _INDIRECTION_FORBIDDEN_CALLABLE_IDS
                    or is_disallowed_resp
                    or _runtime_instance_implies_html(val)
                ):
                    ref_entries.append((_OPAQUE_HOLDER_FORBIDDEN, None, True))
                    return True
                if not isinstance(val, types.ModuleType):
                    ref_entries.append((val, None, False))
                return False

            last_obj: object = _MISSING
            sym_stack: list[object] = []
            for idx_ins, instr in enumerate(instrs):
                op = instr.opname
                next_op = instrs[idx_ins + 1].opname if idx_ins + 1 < len(instrs) else ""
                if op in _FORBIDDEN_ANNOTATE_OPCODES or op == "CALL_FUNCTION_EX":
                    ref_entries.append((_OPAQUE_HOLDER_FORBIDDEN, None, True))
                    return
                if op in {"LOAD_GLOBAL", "LOAD_NAME", "LOAD_FROM_DICT_OR_GLOBALS"} and isinstance(instr.argval, str):
                    if op == "LOAD_FROM_DICT_OR_GLOBALS" and sym_stack:
                        sym_stack.pop()
                    gname = instr.argval
                    if gname in _FORBIDDEN_REFLECTIVE_BUILTINS:
                        ref_entries.append((_OPAQUE_HOLDER_FORBIDDEN, None, True))
                        return
                    gval = classdict_map.get(gname, _MISSING)
                    if gval is _MISSING:
                        gval = fn_globals.get(gname, _MISSING)
                    if gval is _MISSING:
                        gval = getattr(builtins, gname, _MISSING)
                    if isinstance(gval, types.ModuleType) and (
                        next_op != "LOAD_ATTR"
                        or not _is_registered_real_module(gval)
                        or _is_forbidden_reflective_module_name(getattr(gval, "__name__", None))
                    ):
                        ref_entries.append((_OPAQUE_HOLDER_FORBIDDEN, None, True))
                        return
                    last_obj = gval
                    sym_stack.append(gval)
                    if _record_annotate_val(gval):
                        return
                elif op in {"LOAD_DEREF", "LOAD_FROM_DICT_OR_DEREF"} and isinstance(instr.argval, str):
                    if op == "LOAD_FROM_DICT_OR_DEREF" and sym_stack:
                        sym_stack.pop()
                    dval = af_closure.get(instr.argval, _MISSING)
                    if isinstance(dval, types.ModuleType) and (
                        next_op != "LOAD_ATTR"
                        or not _is_registered_real_module(dval)
                        or _is_forbidden_reflective_module_name(getattr(dval, "__name__", None))
                    ):
                        ref_entries.append((_OPAQUE_HOLDER_FORBIDDEN, None, True))
                        return
                    last_obj = dval
                    sym_stack.append(dval)
                    if not (instr.argval == "__classdict__" and dval is classdict_map):
                        if _record_annotate_val(dval):
                            return
                elif op == "LOAD_ATTR" and isinstance(instr.argval, str):
                    if instr.argval in _FORBIDDEN_REFLECTIVE_ATTRS:
                        ref_entries.append((_OPAQUE_HOLDER_FORBIDDEN, None, True))
                        return
                    recv_obj = sym_stack.pop() if sym_stack else last_obj
                    if recv_obj is not _MISSING and recv_obj is not None:
                        aval = getattr(recv_obj, instr.argval, _MISSING)
                        if isinstance(aval, types.ModuleType) and (
                            next_op != "LOAD_ATTR"
                            or not _is_registered_real_module(aval)
                            or _is_forbidden_reflective_module_name(getattr(aval, "__name__", None))
                        ):
                            ref_entries.append((_OPAQUE_HOLDER_FORBIDDEN, None, True))
                            return
                        last_obj = aval
                        sym_stack.append(aval)
                        if _record_annotate_val(aval):
                            return
                    else:
                        last_obj = _MISSING
                        sym_stack.append(_MISSING)
                elif op in {"CALL", "CALL_KW"}:
                    argc = instr.arg or 0
                    pop_n = argc + (2 if op == "CALL_KW" else 1)
                    callee = sym_stack[-pop_n] if len(sym_stack) >= pop_n else _MISSING
                    if len(sym_stack) >= pop_n:
                        del sym_stack[-pop_n:]
                    else:
                        sym_stack.clear()
                    sym_stack.append(_MISSING)
                    last_obj = _MISSING
                    if is_compiler_synth and not _is_safe_annotate_call_target(callee):
                        ref_entries.append((_OPAQUE_HOLDER_FORBIDDEN, None, True))
                        return
                elif op == "PUSH_NULL":
                    pass
                elif op in {"LOAD_CONST", "LOAD_SMALL_INT", "LOAD_COMMON_CONSTANT", "LOAD_FAST", "LOAD_FAST_BORROW", "LOAD_FAST_CHECK", "LOAD_FAST_AND_CLEAR"}:
                    sym_stack.append(instr.argval if op in {"LOAD_CONST", "LOAD_SMALL_INT"} else _MISSING)
                    last_obj = _MISSING
                elif op in {"LOAD_FAST_LOAD_FAST", "LOAD_FAST_BORROW_LOAD_FAST_BORROW"}:
                    sym_stack.extend((_MISSING, _MISSING))
                    last_obj = _MISSING
                elif op in {"BUILD_TUPLE", "BUILD_LIST", "BUILD_SET", "BUILD_STRING"}:
                    n = instr.arg or 0
                    if n and len(sym_stack) >= n:
                        del sym_stack[-n:]
                    elif n:
                        sym_stack.clear()
                    sym_stack.append(_MISSING)
                    last_obj = _MISSING
                elif op == "BUILD_MAP":
                    n = (instr.arg or 0) * 2
                    if n and len(sym_stack) >= n:
                        del sym_stack[-n:]
                    elif n:
                        sym_stack.clear()
                    sym_stack.append(_MISSING)
                    last_obj = _MISSING
                elif op == "BUILD_CONST_KEY_MAP":
                    n = (instr.arg or 0) + 1
                    if len(sym_stack) >= n:
                        del sym_stack[-n:]
                    else:
                        sym_stack.clear()
                    sym_stack.append(_MISSING)
                    last_obj = _MISSING
                elif op in {"BINARY_OP", "BINARY_SUBSCR", "COMPARE_OP", "CONTAINS_OP", "IS_OP"}:
                    if len(sym_stack) >= 2:
                        del sym_stack[-2:]
                    else:
                        sym_stack.clear()
                    sym_stack.append(_MISSING)
                    last_obj = _MISSING
                elif op in {"POP_TOP", "POP_JUMP_IF_FALSE", "POP_JUMP_IF_TRUE", "POP_JUMP_IF_NONE", "POP_JUMP_IF_NOT_NONE"}:
                    if sym_stack:
                        sym_stack.pop()
                    last_obj = _MISSING
                else:
                    last_obj = _MISSING
            if not is_compiler_synth:
                af_syntax, _ = _parse_callable_syntax(af)
                if (
                    af_syntax is not None
                    and isinstance(af_syntax.tree, ast.Module)
                    and af_syntax.tree.body
                    and isinstance(af_syntax.tree.body[0], (ast.FunctionDef, ast.AsyncFunctionDef))
                ):
                    _enqueue_ref_callable(af, owner_obj)
                else:
                    ref_entries.append((_OPAQUE_HOLDER_FORBIDDEN, None, True))

        def _enqueue_first_party_dunders(cls_obj: type, owner_inst: object | None) -> None:
            """Structurally inspect ALL first-party methods, descriptors, metaclass methods, Pydantic models/PrivateAttr, and dataclass defaults across MRO."""
            nonlocal saw_locals_class, any_cycle
            if fn_module != "builtins" and cls_obj in _NON_FIRST_PARTY_BUILTIN_TYPES:
                return
            cid = id(cls_obj)
            if memos is not None and cid in memos.clean_classes:
                return
            if ip_cls is not None and cid in ip_cls:
                any_cycle = True
                return
            if not _is_same_module_or_first_party_type(cls_obj, fn_module):
                return
            d_key = (id(cls_obj), id(cls_obj))
            if d_key in dunder_checked_cls:
                return
            dunder_checked_cls.add(d_key)
            dunder_checked_objs.append(cls_obj)
            if "<locals>" in (getattr(cls_obj, "__qualname__", "") or ""):
                saw_locals_class = True
            eff_owner = cls_obj

            def _enqueue_member_fn(fn_cand: object, member_owner: object | None) -> None:
                if isinstance(fn_cand, (staticmethod, classmethod)):
                    fn_cand = fn_cand.__func__
                if isinstance(fn_cand, functools.partialmethod):
                    _enqueue_member_fn(fn_cand.func, member_owner)
                    for arg_v in fn_cand.args or ():
                        if arg_v is not None:
                            ref_entries.append((arg_v, None, True))
                    for kw_v in (fn_cand.keywords or {}).values():
                        if kw_v is not None:
                            ref_entries.append((kw_v, None, True))
                    return
                if isinstance(fn_cand, functools.singledispatchmethod):
                    _enqueue_member_fn(fn_cand.func, member_owner)
                    reg = getattr(getattr(fn_cand, "dispatcher", None), "registry", None)
                    if isinstance(reg, Mapping):
                        for reg_fn in reg.values():
                            _enqueue_member_fn(reg_fn, member_owner)
                    return
                if isinstance(fn_cand, property):
                    for acc in (fn_cand.fget, fn_cand.fset, fn_cand.fdel):
                        if acc is not None:
                            _enqueue_member_fn(acc, member_owner)
                    return
                if isinstance(fn_cand, functools.cached_property):
                    if callable(fn_cand.func):
                        _enqueue_member_fn(fn_cand.func, member_owner)
                    return
                if (
                    callable(fn_cand)
                    and not isinstance(fn_cand, type)
                    and not inspect.isbuiltin(fn_cand)
                    and fn_cand not in (object.__new__, object.__getattribute__, object.__init__, type.__call__)
                    and (
                        _is_first_party_or_closure_callable(fn_cand, fn_module, closure_ids)
                        or _is_dynamic_exec_callable(fn_cand, member_owner, memos=memos)
                    )
                ):
                    _enqueue_ref_callable(fn_cand, member_owner)
                    sd_reg = getattr(fn_cand, "registry", None)
                    if isinstance(sd_reg, Mapping):
                        for reg_fn in sd_reg.values():
                            if reg_fn is not fn_cand:
                                _enqueue_member_fn(reg_fn, member_owner)

            for base in cls_obj.__mro__:
                if base is object or not _is_same_module_or_first_party_type(base, fn_module):
                    continue
                if base is not cls_obj:
                    bid = id(base)
                    if memos is not None and bid in memos.clean_classes:
                        continue
                    if ip_cls is not None and bid in ip_cls:
                        any_cycle = True
                        continue
                for attr_name, raw_member in base.__dict__.items():
                    if _is_skippable_class_member(attr_name, raw_member):
                        continue
                    if attr_name in {"__annotate__", "__annotate_func__"}:
                        _audit_annotate_func(raw_member, base)
                        continue
                    if (
                        issubclass(base, enum.Enum)
                        and attr_name in {"__new__", "_new_member_"}
                        and raw_member in (object.__new__, str.__new__, int.__new__, float.__new__, bytes.__new__)
                    ):
                        continue
                    if attr_name == "__classdictcell__" and isinstance(raw_member, types.CellType):
                        # CPython 3.14 PEP 649 attaches a self-referential `__classdictcell__` to classes
                        # with `__annotate_func__` (such as `NamedTuple`). Skip only a genuine self-referencing
                        # class-body namespace cell; fail closed on any spoofed cell.
                        try:
                            cdc_contents = raw_member.cell_contents
                        except ValueError:
                            cdc_contents = None
                        if isinstance(cdc_contents, dict) and cdc_contents.get("__classdictcell__") is raw_member:
                            for cdc_k, cdc_v in cdc_contents.items():
                                if cdc_k != "__classdictcell__" and cdc_k not in base.__dict__ and cdc_v is not None:
                                    ref_entries.append((cdc_v, eff_owner, False))
                            continue
                    if attr_name == "__repr__" and _is_genuine_dataclass_repr_wrapper(raw_member, base):
                        continue
                    if isinstance(
                        raw_member,
                        (
                            types.FunctionType,
                            staticmethod,
                            classmethod,
                            property,
                            functools.cached_property,
                            functools.partialmethod,
                            functools.singledispatchmethod,
                        ),
                    ):
                        _enqueue_member_fn(raw_member, eff_owner)
                    elif raw_member is not None:
                        # Inspect custom descriptors, class-level Response/HTML values, partials, containers, or helper callables.
                        if (
                            not isinstance(raw_member, type)
                            and _is_same_module_or_first_party_type(type(raw_member), fn_module)
                        ):
                            for d_attr in ("__get__", "__set__", "__call__"):
                                d_fn = inspect.getattr_static(type(raw_member), d_attr, None)
                                if d_fn is not None:
                                    _enqueue_member_fn(d_fn, type(raw_member))
                        if (
                            type(raw_member) in weakref.ProxyTypes
                            or isinstance(
                                raw_member,
                                (
                                    type,
                                    functools.partial,
                                    Response,
                                    StarletteHTTPException,
                                    weakref.ReferenceType,
                                    contextvars.ContextVar,
                                    list,
                                    dict,
                                    set,
                                    frozenset,
                                    tuple,
                                    collections.deque,
                                    collections.UserList,
                                    MappingView,
                                    AbstractSet,
                                    queue.Queue,
                                    queue.SimpleQueue,
                                    asyncio.Queue,
                                    concurrent.futures.Future,
                                    *_ASYNCIO_FUTURE_TYPES,
                                    types.GeneratorType,
                                    types.AsyncGeneratorType,
                                    types.CoroutineType,
                                    types.CellType,
                                    Iterator,
                                    AsyncIterator,
                                    enum.Enum,
                                ),
                            )
                            or _is_non_env_mapping(raw_member)
                            or callable(raw_member)
                            or _is_walkable_object_instance(raw_member, fn_module)
                            or _is_same_module_or_first_party_type(type(raw_member), fn_module)
                        ):
                            ref_entries.append((raw_member, eff_owner, False))
            cls_mod_obj = sys.modules.get(getattr(cls_obj, "__module__", "") or "")
            if cls_mod_obj is not None:
                mod_vars = vars(cls_mod_obj)
                if (
                    "<locals>" in (getattr(cls_obj, "__qualname__", "") or "")
                    and getattr(cls_obj, "__module__", None) == fn_module
                ):
                    cls_ann_env = {**mod_vars, **env}
                else:
                    cls_ann_env = mod_vars
            else:
                cls_ann_env = env

            def _enqueue_annotation(ann_obj: object, ann_env: dict[str, object] | None = None) -> None:
                if ann_obj is None or ann_obj is ...:
                    return
                ao_type = type(ann_obj)
                if ao_type is type and (
                    (fn_module != "builtins" and ann_obj in _NON_FIRST_PARTY_BUILTIN_TYPES)
                    or ann_obj in _SAFE_STDLIB_ANN_TYPES
                ):
                    return
                eff_env = cls_ann_env if ann_env is None else ann_env
                if ao_type is str:
                    if (
                        ann_obj in _SAFE_PRIMITIVE_ANN_STRS
                        and ann_obj.split("[", 1)[0].split(" ", 1)[0].split(".", 1)[0] not in eff_env
                    ):
                        return
                elif ao_type is types.UnionType:
                    if all(
                        type(u) is type
                        and (
                            (fn_module != "builtins" and u in _NON_FIRST_PARTY_BUILTIN_TYPES)
                            or u in _SAFE_STDLIB_ANN_TYPES
                        )
                        for u in ann_obj.__args__
                    ):
                        return
                for kind, a_item in _iter_annotation_items(ann_obj, env=eff_env, memos=memos):
                    if kind == "type":
                        if isinstance(a_item, type):
                            if issubclass(a_item, (Response, StarletteHTTPException)):
                                ref_entries.append((a_item, None, True))
                            else:
                                _enqueue_first_party_dunders(a_item, None)
                    elif kind == "meta":
                        ref_entries.append((a_item, None, True))
                        if isinstance(a_item, type):
                            _enqueue_first_party_dunders(a_item, None)
                        elif _is_same_module_or_first_party_type(type(a_item), fn_module):
                            _enqueue_first_party_dunders(type(a_item), a_item)
                    else:
                        if isinstance(a_item, type):
                            ref_entries.append((a_item, None, True))
                            _enqueue_first_party_dunders(a_item, None)
                        else:
                            _enqueue_member_fn(a_item, None)
                            ref_entries.append((a_item, None, True))

            if dataclasses.is_dataclass(cls_obj):
                raw_dc_fields = getattr(cls_obj, "__dataclass_fields__", None)
                if isinstance(raw_dc_fields, dict):
                    dc_fields = tuple(
                        f for f in raw_dc_fields.values()
                        if isinstance(f, dataclasses.Field)
                        and getattr(f, "_field_type", None) in (dataclasses._FIELD, dataclasses._FIELD_INITVAR)
                    )
                else:
                    try:
                        dc_fields = dataclasses.fields(cls_obj)
                    except Exception:  # noqa: BLE001
                        dc_fields = ()
                for dc_f in dc_fields:
                    if dc_f.default_factory is not dataclasses.MISSING:
                        if isinstance(dc_f.default_factory, type):
                            ref_entries.append((dc_f.default_factory, None, True))
                        else:
                            _enqueue_member_fn(dc_f.default_factory, None)
                            ref_entries.append((dc_f.default_factory, None, True))
                    if dc_f.default is not dataclasses.MISSING and dc_f.default is not None:
                        ref_entries.append((dc_f.default, None, True))
                    dc_f_meta = getattr(dc_f, "metadata", None)
                    if dc_f_meta:
                        ref_entries.append((dc_f_meta, None, True))
                    dc_f_type = getattr(dc_f, "type", None)
                    if isinstance(dc_f_type, dataclasses.InitVar):
                        _enqueue_annotation(dc_f_type.type)
                    else:
                        _enqueue_annotation(dc_f_type)
            # Pydantic BaseModel `model_fields` (or `@pydantic.dataclasses.dataclass` `__pydantic_fields__`),
            # `__private_attributes__`, `model_computed_fields`, and `__pydantic_decorators__`.
            pyd_fields = getattr(cls_obj, "model_fields", None)
            if not isinstance(pyd_fields, Mapping):
                pyd_fields = getattr(cls_obj, "__pydantic_fields__", None)
            if isinstance(pyd_fields, Mapping):
                for pyd_f in pyd_fields.values():
                    pyd_df = getattr(pyd_f, "default_factory", None)
                    if pyd_df is not None:
                        if isinstance(pyd_df, type):
                            ref_entries.append((pyd_df, None, True))
                        else:
                            _enqueue_member_fn(pyd_df, None)
                            ref_entries.append((pyd_df, None, True))
                    pyd_def = getattr(pyd_f, "default", None)
                    if pyd_def is not None and type(pyd_def).__name__ != "PydanticUndefinedType":
                        ref_entries.append((pyd_def, None, True))
                    for meta_item in getattr(pyd_f, "metadata", None) or ():
                        if meta_item is None:
                            continue
                        ref_entries.append((meta_item, None, True))
                        if isinstance(meta_item, type):
                            _enqueue_first_party_dunders(meta_item, None)
                        elif _is_same_module_or_first_party_type(type(meta_item), fn_module):
                            _enqueue_first_party_dunders(type(meta_item), meta_item)
                        meta_fn = getattr(meta_item, "func", None)
                        if meta_fn is not None:
                            _enqueue_member_fn(meta_fn, None)
                            ref_entries.append((meta_fn, None, True))
                    pyd_disc = getattr(pyd_f, "discriminator", None)
                    if pyd_disc is not None and not isinstance(pyd_disc, str):
                        ref_entries.append((pyd_disc, None, True))
                    _enqueue_annotation(getattr(pyd_f, "annotation", None))
            # Audit `__annotations__` across ALL first-party classes in MRO (including PEP 649 lazy annotations).
            for base in cls_obj.__mro__:
                if base in (object, dict, tuple) or not _is_same_module_or_first_party_type(base, fn_module):
                    continue
                if base is not cls_obj:
                    bid = id(base)
                    if memos is not None and bid in memos.clean_classes:
                        continue
                    if ip_cls is not None and bid in ip_cls:
                        any_cycle = True
                        continue
                base_mod_obj = sys.modules.get(getattr(base, "__module__", "") or "")
                base_ann_env = vars(base_mod_obj) if base_mod_obj is not None else cls_ann_env
                for ann_val in (_raw_annotations(base, memos=memos) or {}).values():
                    _enqueue_annotation(ann_val, ann_env=base_ann_env)
            if issubclass(cls_obj, tuple) and hasattr(cls_obj, "_fields"):
                nt_defaults = getattr(cls_obj, "_field_defaults", None)
                if isinstance(nt_defaults, Mapping):
                    for nt_def in nt_defaults.values():
                        if nt_def is not None:
                            ref_entries.append((nt_def, None, True))
            pyd_priv = getattr(cls_obj, "__private_attributes__", None)
            if isinstance(pyd_priv, Mapping):
                for priv_attr in pyd_priv.values():
                    priv_df = getattr(priv_attr, "default_factory", None)
                    if priv_df is not None:
                        if isinstance(priv_df, type):
                            ref_entries.append((priv_df, None, True))
                        else:
                            _enqueue_member_fn(priv_df, None)
                            ref_entries.append((priv_df, None, True))
                    priv_def = getattr(priv_attr, "default", None)
                    if priv_def is not None and type(priv_def).__name__ != "PydanticUndefinedType":
                        ref_entries.append((priv_def, None, True))
            pyd_computed = getattr(cls_obj, "model_computed_fields", None)
            if isinstance(pyd_computed, Mapping):
                for cf_info in pyd_computed.values():
                    cf_prop = getattr(cf_info, "wrapped_property", None)
                    if cf_prop is not None:
                        _enqueue_member_fn(cf_prop, eff_owner)
            pyd_decs = getattr(cls_obj, "__pydantic_decorators__", None)
            if pyd_decs is not None:
                for dec_group_name in (
                    "field_validators",
                    "model_validators",
                    "field_serializers",
                    "model_serializers",
                    "root_validators",
                ):
                    dec_group = getattr(pyd_decs, dec_group_name, None)
                    if isinstance(dec_group, Mapping):
                        for dec_info in dec_group.values():
                            dec_fn = getattr(dec_info, "func", None)
                            if dec_fn is not None:
                                dec_owner = (
                                    None
                                    if inspect.isfunction(dec_fn) and "." not in (getattr(dec_fn, "__qualname__", "") or "")
                                    else eff_owner
                                )
                                _enqueue_member_fn(dec_fn, dec_owner)
                                ref_entries.append((dec_fn, dec_owner, False))
            for cls_tp in getattr(cls_obj, "__type_params__", ()) or ():
                for ev in _iter_type_param_evaluators(cls_tp):
                    _audit_annotate_func(ev, cls_obj)
                ref_entries.append((cls_tp, cls_obj, True))
            meta = type(cls_obj)
            if meta is not type:
                for mbase in meta.__mro__:
                    if mbase in (type, object) or not _is_same_module_or_first_party_type(mbase, fn_module):
                        continue
                    for m_attr, m_member in mbase.__dict__.items():
                        if _is_skippable_class_member(m_attr, m_member):
                            continue
                        if m_attr in {"__annotate__", "__annotate_func__"}:
                            _audit_annotate_func(m_member, mbase)
                            continue
                        _enqueue_member_fn(m_member, cls_obj)
                        if m_member is not None and not isinstance(
                            m_member,
                            (
                                types.FunctionType,
                                staticmethod,
                                classmethod,
                                property,
                                functools.cached_property,
                                functools.partialmethod,
                                functools.singledispatchmethod,
                            ),
                        ):
                            ref_entries.append((m_member, cls_obj, False))
                    mbase_mod_obj = sys.modules.get(getattr(mbase, "__module__", "") or "")
                    mbase_ann_env = vars(mbase_mod_obj) if mbase_mod_obj is not None else cls_ann_env
                    for ann_val in (_raw_annotations(mbase) or {}).values():
                        _enqueue_annotation(ann_val, ann_env=mbase_ann_env)

        if isinstance(target, type):
            _enqueue_first_party_dunders(target, None)
        else:
            if isinstance(target, types.FunctionType):
                target_doc = getattr(target, "__doc__", None)
                if type(target_doc) not in _EXACT_INERT_PRIMITIVE_TYPES:
                    ref_entries.append((target_doc, None, True))
                t_ann_fn1 = getattr(target, "__annotate__", None)
                if t_ann_fn1 is not None:
                    _audit_annotate_func(t_ann_fn1, None)
                t_ann_fn2 = getattr(target, "__annotate_func__", None)
                if t_ann_fn2 is not None and t_ann_fn2 is not t_ann_fn1:
                    _audit_annotate_func(t_ann_fn2, None)
                for fn_tp in getattr(target, "__type_params__", ()) or ():
                    for ev in _iter_type_param_evaluators(fn_tp):
                        _audit_annotate_func(ev, None)
                    ref_entries.append((fn_tp, None, True))
                for fn_ann_name, fn_ann_val in (_raw_annotations(target, memos=memos) or {}).items():
                    if fn_ann_val is None or fn_ann_val is ...:
                        continue
                    fav_type = type(fn_ann_val)
                    if fav_type is type and (
                        (fn_module != "builtins" and fn_ann_val in _NON_FIRST_PARTY_BUILTIN_TYPES)
                        or fn_ann_val in _SAFE_STDLIB_ANN_TYPES
                    ):
                        continue
                    if fav_type is str:
                        if (
                            fn_ann_val in _SAFE_PRIMITIVE_ANN_STRS
                            and fn_ann_val.split("[", 1)[0].split(" ", 1)[0].split(".", 1)[0] not in env
                        ):
                            continue
                    elif fav_type is types.UnionType:
                        if all(
                            type(u) is type
                            and (
                                (fn_module != "builtins" and u in _NON_FIRST_PARTY_BUILTIN_TYPES)
                                or u in _SAFE_STDLIB_ANN_TYPES
                            )
                            for u in fn_ann_val.__args__
                        ):
                            continue
                    for kind, a_item in _iter_annotation_items(fn_ann_val, env=env, memos=memos):
                        if kind == "type":
                            if isinstance(a_item, type):
                                if (
                                    (issubclass(a_item, Response) and a_item not in _ALLOWED_BUILTIN_RESPONSE_CLASSES)
                                    or (
                                        issubclass(a_item, StarletteHTTPException)
                                        and a_item not in _ALLOWED_BUILTIN_HTTP_EXCEPTION_CLASSES
                                    )
                                    or (fn_ann_name == "return" and _response_class_is_html_capable(a_item))
                                ):
                                    ref_entries.append((a_item, None, True))
                                else:
                                    _enqueue_first_party_dunders(a_item, None)
                        else:
                            ref_entries.append((a_item, None, True))
                            if isinstance(a_item, type):
                                _enqueue_first_party_dunders(a_item, None)
                            elif _is_same_module_or_first_party_type(type(a_item), fn_module):
                                _enqueue_first_party_dunders(type(a_item), a_item)
            if bound_self is not None:
                if isinstance(bound_self, type):
                    _enqueue_first_party_dunders(bound_self, None)
                elif _is_walkable_object_instance(bound_self, fn_module):
                    _enqueue_first_party_dunders(type(bound_self), bound_self)

        # 0. Flag any direct reference to HTML-capable / value-passed `Response` or `HTTPException`
        #    classes, pre-constructed HTML-capable runtime constants, value-passed `functools.partial`,
        #    default-bound helpers/objects, descriptors (`@property`/`@cached_property`/`__get__`),
        #    first-party dunders (`__new__`, metaclass `__call__`, `__enter__`, `__getattr__`, etc.),
        #    or container/Enum/instance tables holding HTML responses / first-party helper callables.
        for ref_raw, is_value_ref, is_attr_receiver, is_super_init_node in syntax.dedup_name_refs:
            if ref_raw in _FORBIDDEN_REFLECTIVE_BUILTINS:
                bound_val = env.get(ref_raw, _MISSING)
                if (
                    bound_val is _MISSING
                    or bound_val is _LOCAL_SHADOW_SENTINEL
                    or _is_forbidden_reflective_object(bound_val)
                ):
                    if memo is not None:
                        memo[visit_key] = True
                    return (True, None, False)
            if possible_values and ref_raw in possible_values:
                for pv in possible_values[ref_raw]:
                    if _is_forbidden_reflective_object(
                        pv,
                        allow_setattr_descriptor=not is_value_ref,
                        allow_super_init=is_super_init_node,
                    ):
                        if memo is not None:
                            memo[visit_key] = True
                        return (True, None, False)
                    if isinstance(pv, types.ModuleType):
                        if not (
                            is_attr_receiver
                            and _is_registered_real_module(pv)
                            and not _is_forbidden_reflective_module_name(getattr(pv, "__name__", None))
                        ):
                            if memo is not None:
                                memo[visit_key] = True
                            return (True, None, False)
                        continue
                    if pv is not None:
                        ref_entries.append((pv, None, is_value_ref))
            ref_obj = env.get(ref_raw)
            if ref_obj is None or ref_obj is _LOCAL_SHADOW_SENTINEL:
                if ref_raw not in env:
                    ref_obj = getattr(builtins, ref_raw, None)
                else:
                    ref_obj = None
            if ref_obj is None:
                ref_canon = local_import_names.get(ref_raw, ref_raw) if local_import_names else ref_raw
                if ref_canon in {"HTMLResponse", "PlainTextResponse"}:
                    if memo is not None:
                        memo[visit_key] = True
                    return (True, None, False)
                continue
            if (
                not closure_ids
                and not local_import_names
                and ref_raw not in {"HTMLResponse", "PlainTextResponse"}
            ):
                if type(ref_obj) in _EXACT_INERT_PRIMITIVE_TYPES:
                    continue
                rk_fast = (id(ref_obj), 0, is_value_ref, mod_bucket)
                if memos is not None and rk_fast in memos.clean_ref_keys:
                    continue
                if ip_rk is not None and rk_fast in ip_rk:
                    any_cycle = True
                    continue
            if _is_forbidden_reflective_object(
                ref_obj,
                allow_setattr_descriptor=not is_value_ref,
                allow_super_init=is_super_init_node,
                memos=memos,
            ):
                if memo is not None:
                    memo[visit_key] = True
                return (True, None, False)
            if isinstance(ref_obj, types.ModuleType):
                if not (
                    is_attr_receiver
                    and _is_registered_real_module(ref_obj)
                    and not _is_forbidden_reflective_module_name(getattr(ref_obj, "__name__", None))
                ):
                    if memo is not None:
                        memo[visit_key] = True
                    return (True, None, False)
                continue
            ref_canon = local_import_names.get(ref_raw, ref_raw) if local_import_names else ref_raw
            if ref_canon in {"HTMLResponse", "PlainTextResponse"}:
                if memo is not None:
                    memo[visit_key] = True
                return (True, None, False)
            ref_entries.append((ref_obj, None, is_value_ref))

        expr_ast_cache: dict[int, object] = {}
        expr_recv_cache: dict[int, tuple[object, ...]] = {}

        for node, ref_raw, is_value_ref, is_attr_receiver, is_super_init_node in syntax.attr_refs:
            ref_canon = local_import_names.get(ref_raw, ref_raw) if local_import_names else ref_raw
            node_id = id(node)
            ref_obj = expr_ast_cache.get(node_id, _MISSING)
            if ref_obj is _MISSING:
                ref_obj = _resolve_ast_target(node, env, attr_log=attr_log)
                expr_ast_cache[node_id] = ref_obj
            if _is_forbidden_reflective_object(
                ref_obj,
                allow_setattr_descriptor=not is_value_ref,
                allow_super_init=is_super_init_node,
                memos=memos,
            ):
                if memo is not None:
                    memo[visit_key] = True
                return (True, None, False)
            if isinstance(ref_obj, types.ModuleType):
                if not (
                    is_attr_receiver
                    and _is_registered_real_module(ref_obj)
                    and not _is_forbidden_reflective_module_name(getattr(ref_obj, "__name__", None))
                ):
                    if memo is not None:
                        memo[visit_key] = True
                    return (True, None, False)
                continue
            if ref_canon in {"HTMLResponse", "PlainTextResponse"}:
                if memo is not None:
                    memo[visit_key] = True
                return (True, None, False)
            if ref_obj is None:
                val_node_id = id(node.value)
                raw_owners = expr_recv_cache.get(val_node_id)
                if raw_owners is None:
                    raw_owners = _resolve_receiver_owners(
                        node.value, env, local_ast, param_types, fn_module, bound_self,
                        memos=memos, attr_log=attr_log, possible_values=possible_values,
                        raw_assignments=syntax.raw_assignments,
                    )
                    expr_recv_cache[val_node_id] = raw_owners
                for raw_owner in raw_owners:
                    if isinstance(raw_owner, super):
                        val = getattr(raw_owner, ref_raw, _MISSING)
                        r_owner: object | None = bound_self
                    else:
                        val = inspect.getattr_static(raw_owner, ref_raw, _MISSING)
                        if val is _MISSING:
                            val = getattr(raw_owner, ref_raw, _MISSING)
                        if attr_log is not None:
                            attr_log.append((raw_owner, ref_raw, val))
                        r_owner = raw_owner
                        if isinstance(raw_owner, type):
                            _enqueue_first_party_dunders(raw_owner, None)
                        elif _is_walkable_object_instance(raw_owner, fn_module):
                            _enqueue_first_party_dunders(type(raw_owner), raw_owner)
                    if val is not _MISSING and val is not None:
                        if (
                            is_super_init_node
                            and isinstance(
                                val,
                                (
                                    types.MethodWrapperType,
                                    types.BuiltinMethodType,
                                    types.WrapperDescriptorType,
                                    types.MethodDescriptorType,
                                ),
                            )
                            and getattr(val, "__name__", None) == "__init__"
                        ):
                            continue
                        ref_entries.append((val, r_owner, is_value_ref))
            else:
                ref_owner: object | None = None
                base_owner = _resolve_ast_target(node.value, env, attr_log=attr_log)
                if isinstance(base_owner, type):
                    ref_owner = base_owner
                    _enqueue_first_party_dunders(base_owner, None)
                elif _is_walkable_object_instance(base_owner, fn_module):
                    _enqueue_first_party_dunders(type(base_owner), base_owner)
                    # Check for @property / @cached_property / custom descriptor on the instance's class.
                    static_desc = inspect.getattr_static(type(base_owner), ref_raw, _MISSING)
                    if isinstance(static_desc, (property, functools.cached_property)) or (
                        static_desc is not _MISSING
                        and not isinstance(static_desc, (type, types.FunctionType, classmethod, staticmethod))
                        and _is_same_module_or_first_party_type(type(static_desc), fn_module)
                        and callable(inspect.getattr_static(type(static_desc), "__get__", None))
                    ):
                        ref_obj = static_desc
                        ref_owner = base_owner
                ref_entries.append((ref_obj, ref_owner, is_value_ref))

        for p_cands in param_types.values():
            for p_cand in p_cands:
                if isinstance(p_cand, type):
                    _enqueue_first_party_dunders(p_cand, None)
                elif _is_walkable_object_instance(p_cand, fn_module):
                    _enqueue_first_party_dunders(type(p_cand), p_cand)

        for d_val in getattr(target, "__defaults__", None) or ():
            if d_val is not None:
                ref_entries.append((d_val, None, True))
        for d_val in (getattr(target, "__kwdefaults__", None) or {}).values():
            if d_val is not None:
                ref_entries.append((d_val, None, True))

        ref_idx = 0
        while ref_idx < len(ref_entries):
            ref_obj, ref_owner, is_value_ref = ref_entries[ref_idx]
            ref_idx += 1
            ref_type = type(ref_obj)
            if ref_type in _EXACT_INERT_PRIMITIVE_TYPES:
                continue
            if ref_type in _EXACT_BASIC_SEQ_TYPES:
                if not ref_obj or all(type(x) in _EXACT_INERT_PRIMITIVE_TYPES for x in ref_obj):
                    continue
            elif ref_type is dict:
                if ref_obj is sys.modules or ref_obj is builtins.__dict__:
                    if memo is not None:
                        memo[visit_key] = True
                    return (True, None, False)
                if not ref_obj or all(
                    type(k) in _EXACT_INERT_PRIMITIVE_TYPES and type(v) in _EXACT_INERT_PRIMITIVE_TYPES
                    for k, v in ref_obj.items()
                ):
                    continue
            ref_key = (id(ref_obj), id(ref_owner) if ref_owner is not None else 0, is_value_ref)
            if ref_key in checked_ref_keys:
                continue
            checked_ref_keys.add(ref_key)
            if not closure_ids:
                rk_full = (ref_key[0], ref_key[1], ref_key[2], mod_bucket)
                if memos is not None and rk_full in memos.clean_ref_keys:
                    continue
                if ip_rk is not None and rk_full in ip_rk:
                    any_cycle = True
                    continue
                if not isinstance(ref_obj, functools.partial):
                    promotable_ref_entries.append((ref_key[0], ref_key[1], ref_key[2], ref_obj, ref_owner))
            if (
                ref_type is type
                or (
                    ref_type is types.FunctionType
                    and not ref_obj.__dict__
                    and not getattr(ref_obj, "__type_params__", ())
                    and type(ref_obj.__doc__) in _EXACT_INERT_PRIMITIVE_TYPES
                )
                or (isinstance(ref_obj, type) and not issubclass(ref_obj, enum.Enum))
            ):
                ref_items_iter: object = (ref_obj,)
            else:
                ref_items_iter = _iter_referenced_objects(ref_obj, fn_module=fn_module, memos=memos, skip_inert=True)
            for item in ref_items_iter:
                item_type = type(item)
                if item_type in _EXACT_INERT_PRIMITIVE_TYPES or item_type in _EXACT_BASIC_SEQ_TYPES:
                    continue
                if item_type is dict:
                    if item is sys.modules or item is builtins.__dict__:
                        if memo is not None:
                            memo[visit_key] = True
                        return (True, None, False)
                    continue
                if item is _DEPTH_CAP_EXCEEDED or item is _OPAQUE_HOLDER_FORBIDDEN:
                    if memo is not None:
                        memo[visit_key] = True
                    return (True, None, False)
                if item_type is types.FunctionType:
                    if (
                        _is_forbidden_reflective_object(
                            item,
                            allow_setattr_descriptor=(item is ref_obj and not is_value_ref),
                            memos=memos,
                        )
                        or ((item is not ref_obj or is_value_ref) and id(item) in _INDIRECTION_FORBIDDEN_CALLABLE_IDS)
                    ):
                        if memo is not None:
                            memo[visit_key] = True
                        return (True, None, False)
                    item_is_fp = _is_first_party_or_closure_callable(item, fn_module, closure_ids)
                    ann_fn_obj = getattr(item, "__annotate__", None)
                    ann_fn_obj2 = getattr(item, "__annotate_func__", None)
                    for af_cand in (ann_fn_obj, None if ann_fn_obj2 is ann_fn_obj else ann_fn_obj2):
                        if af_cand is None:
                            continue
                        if item_is_fp or not (
                            type(af_cand) is types.FunctionType
                            and af_cand.__code__.co_name == "__annotate__"
                            and not _is_first_party_module_name(af_cand.__module__ or "")
                            and af_cand.__module__ != fn_module
                        ):
                            _audit_annotate_func(af_cand, None)
                    item_tps = getattr(item, "__type_params__", ())
                    if item_tps:
                        for item_tp in item_tps:
                            for ev in _iter_type_param_evaluators(item_tp):
                                _audit_annotate_func(ev, None)
                    _enqueue_ref_callable(item, ref_owner if item is ref_obj else None)
                    continue
                if item_type is type or isinstance(item, type):
                    if (
                        _is_forbidden_reflective_object(
                            item,
                            allow_setattr_descriptor=(item is ref_obj and not is_value_ref),
                            memos=memos,
                        )
                        or ((item is not ref_obj or is_value_ref) and id(item) in _INDIRECTION_FORBIDDEN_CALLABLE_IDS)
                    ):
                        if memo is not None:
                            memo[visit_key] = True
                        return (True, None, False)
                    _enqueue_first_party_dunders(item, None)
                    if issubclass(item, Response):
                        if item not in _ALLOWED_BUILTIN_RESPONSE_CLASSES or item is not ref_obj or is_value_ref:
                            if memo is not None:
                                memo[visit_key] = True
                            return (True, None, False)
                    elif issubclass(item, StarletteHTTPException):
                        if item not in _ALLOWED_BUILTIN_HTTP_EXCEPTION_CLASSES or item is not ref_obj or is_value_ref:
                            if memo is not None:
                                memo[visit_key] = True
                            return (True, None, False)
                    continue
                if (
                    isinstance(item, types.ModuleType)
                    or _is_forbidden_reflective_object(
                        item,
                        allow_setattr_descriptor=(item is ref_obj and not is_value_ref),
                        memos=memos,
                    )
                    or (
                        (item is not ref_obj or is_value_ref)
                        and (
                            id(item) in _INDIRECTION_FORBIDDEN_CALLABLE_IDS
                            or isinstance(item, (operator.methodcaller, operator.attrgetter))
                        )
                    )
                ):
                    if memo is not None:
                        memo[visit_key] = True
                    return (True, None, False)
                if (_TYPE_VAR_TYPES and isinstance(item, _TYPE_VAR_TYPES)) or (
                    _TYPE_ALIAS_TYPES and isinstance(item, _TYPE_ALIAS_TYPES)
                ):
                    for ev in _iter_type_param_evaluators(item):
                        _audit_annotate_func(ev, None)
                if (
                    _is_walkable_object_instance(item, fn_module)
                    or isinstance(item, enum.Enum)
                    or _is_same_module_or_first_party_type(item_type, fn_module)
                ):
                    _enqueue_first_party_dunders(item_type, item)
                if _runtime_instance_implies_html(item):
                    if memo is not None:
                        memo[visit_key] = True
                    return (True, None, False)
                if isinstance(item, functools.partial):
                    p_base, p_args, p_kw = _unwrap_runtime_partial(item)
                    if _partial_bindings_imply_html(p_args, p_kw):
                        if memo is not None:
                            memo[visit_key] = True
                        return (True, None, False)
                    if isinstance(p_base, type) and issubclass(p_base, (Response, StarletteHTTPException)):
                        saw_response_partial = True
                        if item is not ref_obj or is_value_ref:
                            if memo is not None:
                                memo[visit_key] = True
                            return (True, None, False)
                        if _partial_wraps_unpinned_response(p_base, p_args, p_kw):
                            if memo is not None:
                                memo[visit_key] = True
                            return (True, None, False)
                        if _check_response_call(
                            p_base,
                            p_base.__name__,
                            [],
                            [],
                            env,
                            local_ast,
                            partial_args=p_args,
                            partial_keywords=p_kw,
                            mutated_globals=eff_mutated_globals,
                            name_load_counts=local_load_counts,
                        ):
                            if memo is not None:
                                memo[visit_key] = True
                            return (True, None, False)
                item_owner = ref_owner if item is ref_obj else None
                if item_type is property or isinstance(item, property):
                    for acc in (item.fget, item.fset, item.fdel):
                        if acc is not None:
                            _enqueue_ref_callable(acc, item_owner)
                elif item_type is functools.cached_property or isinstance(item, functools.cached_property):
                    if callable(item.func):
                        _enqueue_ref_callable(item.func, item_owner)
                else:
                    # Enqueue BOTH `__get__` AND `__call__` for callable first-party descriptors.
                    if (
                        item_type is not types.MethodType
                        and not inspect.ismethod(item)
                        and _is_same_module_or_first_party_type(item_type, fn_module)
                    ):
                        desc_get = inspect.getattr_static(item_type, "__get__", None)
                        if callable(desc_get):
                            _enqueue_ref_callable(desc_get, item)
                    _enqueue_ref_callable(item, item_owner)

        if pending_clean is not None:
            for c_obj in dunder_checked_objs:
                if "<locals>" not in (getattr(c_obj, "__qualname__", "") or ""):
                    c_id = id(c_obj)
                    if c_id not in ip_cls:
                        ip_cls.add(c_id)
                        p_cls_list.append((c_id, c_obj))
            if not closure_ids and not saw_locals_class:
                for af_id, af_owner_id, af_obj, af_owner in audited_annotate_records:
                    af_k = (af_id, af_owner_id, mod_bucket)
                    if af_k not in ip_af:
                        ip_af.add(af_k)
                        p_af_list.append((af_k, af_obj, af_owner))
                if not saw_response_partial:
                    for r_id, ro_id, r_val_ref, r_obj, r_owner in promotable_ref_entries:
                        rk_k = (r_id, ro_id, r_val_ref, mod_bucket)
                        if rk_k not in ip_rk:
                            ip_rk.add(rk_k)
                            p_rk_list.append((rk_k, r_obj, r_owner))

        def _is_runtime_dict_expr(expr: ast.AST) -> bool:
            if isinstance(expr, ast.Name) and expr.id in syntax.dict_alias_names:
                return True
            if isinstance(expr, ast.Attribute) and expr.attr == "__dict__":
                return True
            if isinstance(expr, ast.Subscript) and _is_runtime_dict_expr(expr.value):
                return True
            if isinstance(expr, ast.Call):
                f_res = _resolve_ast_target(expr.func, env)
                if f_res is vars or (isinstance(expr.func, ast.Name) and expr.func.id == "vars" and expr.func.id not in env):
                    return True
            return False

        def _expr_touches_header_or_dict(expr: ast.AST) -> bool:
            return any(
                _is_header_container_expr(sub, syntax.header_alias_names) or _is_runtime_dict_expr(sub)
                for sub in ast.walk(expr)
            )

        def _inspect_dynamic_attr_access(obj_expr: ast.AST, attr_expr: ast.AST) -> bool:
            ok_a, a_val = _resolve_const_str(attr_expr, env, local_ast, mutated_globals=eff_mutated_globals)
            if not ok_a or not isinstance(a_val, str):
                # Fail closed on non-constant `getattr(obj, dynamic_attr)` / `methodcaller(dyn)`.
                return True
            if a_val in (_DYNAMIC_RESPONSE_MUTATION_ATTRS | {"init_headers"}):
                return True
            owners_ga: list[object] = list(
                _resolve_receiver_owners(
                    obj_expr, env, local_ast, param_types, fn_module, bound_self,
                    memos=memos, attr_log=attr_log, possible_values=possible_values,
                    raw_assignments=syntax.raw_assignments,
                )
            )
            direct_obj = _resolve_ast_target(obj_expr, env, attr_log=attr_log)
            if direct_obj is not None:
                owners_ga.append(direct_obj)
            for ow in _dedup_objects(owners_ga):
                val = inspect.getattr_static(ow, a_val, _MISSING)
                if val is _MISSING:
                    val = getattr(ow, a_val, _MISSING)
                if val is _MISSING or val is None:
                    continue
                if isinstance(val, type) and issubclass(val, (Response, StarletteHTTPException)):
                    return True
                if _runtime_instance_implies_html(val):
                    return True
                if isinstance(val, property) and val.fget is not None:
                    _enqueue_ref_callable(val.fget, ow)
                elif isinstance(val, functools.cached_property) and callable(val.func):
                    _enqueue_ref_callable(val.func, ow)
                else:
                    _enqueue_ref_callable(val, ow if isinstance(ow, type) or _is_walkable_object_instance(ow, fn_module) else None)
            return False

        # Resolve outer calls on `getattr(svc, "render")(...)` or `operator.methodcaller("render")(svc)` / `operator.attrgetter(...)(svc)`.
        def _resolve_mc_or_ag_fn(expr: ast.AST) -> object | None:
            cand = _resolve_ast_target(expr, env, attr_log=attr_log)
            if cand in (operator.methodcaller, operator.attrgetter):
                return cand
            if isinstance(expr, ast.Name):
                if expr.id in local_ast and local_ast[expr.id] is not expr:
                    cand2 = _resolve_ast_target(local_ast[expr.id], env, attr_log=attr_log)
                    if cand2 in (operator.methodcaller, operator.attrgetter):
                        return cand2
                for pv in possible_values.get(expr.id, ()):
                    if pv in (operator.methodcaller, operator.attrgetter):
                        return pv
            return None

        for node, c_kind, raw_name, is_super_init_call, needs_unwrap in syntax.call_specs:
            # 3. Unwrap inline or local-aliased `functools.partial(...)` calls before class checks.
            if needs_unwrap:
                func_expr, call_args, call_keywords = _unwrap_ast_partial_call(node, env, local_ast, local_import_names)
                raw_name = func_expr.attr if isinstance(func_expr, ast.Attribute) else (
                    func_expr.id if isinstance(func_expr, ast.Name) else None
                )
                is_super_init_call = id(func_expr) in syntax.super_init_call_func_ids
                is_attr_fe = isinstance(func_expr, ast.Attribute)
                is_name_fe = isinstance(func_expr, ast.Name)
            else:
                func_expr = node.func
                call_args = node.args
                call_keywords = node.keywords
                is_attr_fe = c_kind == 1
                is_name_fe = c_kind == 0
            canonical_name = local_import_names.get(raw_name, raw_name) if (local_import_names and raw_name) else raw_name
            if is_name_fe:
                resolved = env.get(raw_name)
                if resolved is _LOCAL_SHADOW_SENTINEL:
                    resolved = None
                elif resolved is None and raw_name not in env:
                    resolved = getattr(builtins, raw_name, None)
            else:
                fe_id = id(func_expr)
                resolved = expr_ast_cache.get(fe_id, _MISSING)
                if resolved is _MISSING:
                    resolved = _resolve_ast_target(func_expr, env, attr_log=attr_log)
                    expr_ast_cache[fe_id] = resolved

            if needs_unwrap:
                outer_mc_expr: ast.AST | None = None
                outer_mc_fn: object | None = None
                if isinstance(func_expr, ast.Call):
                    inner_fn = _resolve_ast_target(func_expr.func, env, attr_log=attr_log)
                    if (
                        inner_fn is getattr
                        or (isinstance(func_expr.func, ast.Name) and func_expr.func.id == "getattr" and func_expr.func.id not in env)
                    ) and len(func_expr.args) >= 2:
                        if _inspect_dynamic_attr_access(func_expr.args[0], func_expr.args[1]):
                            if memo is not None:
                                memo[visit_key] = True
                            return (True, None, False)
                    else:
                        inner_mc = _resolve_mc_or_ag_fn(func_expr.func)
                        if inner_mc is not None:
                            outer_mc_expr = func_expr
                            outer_mc_fn = inner_mc
                elif is_name_fe and raw_name in local_ast:
                    rhs_mc = local_ast[raw_name]
                    if isinstance(rhs_mc, ast.Call):
                        rhs_mc_fn = _resolve_mc_or_ag_fn(rhs_mc.func)
                        if rhs_mc_fn is not None:
                            outer_mc_expr = rhs_mc
                            outer_mc_fn = rhs_mc_fn
                if outer_mc_expr is not None and isinstance(outer_mc_expr, ast.Call):
                    if not outer_mc_expr.args or (outer_mc_fn is operator.attrgetter and outer_mc_expr.keywords):
                        if memo is not None:
                            memo[visit_key] = True
                        return (True, None, False)
                    outer_attr_args = (
                        outer_mc_expr.args
                        if outer_mc_fn is operator.attrgetter
                        else outer_mc_expr.args[:1]
                    )
                    for mc_arg_expr in outer_attr_args:
                        if isinstance(mc_arg_expr, ast.Starred):
                            if memo is not None:
                                memo[visit_key] = True
                            return (True, None, False)
                        ok_mc, mc_name = _resolve_const_str(mc_arg_expr, env, local_ast, mutated_globals=eff_mutated_globals)
                        if not ok_mc or not isinstance(mc_name, str) or not mc_name:
                            if memo is not None:
                                memo[visit_key] = True
                            return (True, None, False)
                        parts = mc_name.split(".")
                        if any(
                            not part
                            or part in _HEADER_MUTATION_METHODS
                            or part in (_DYNAMIC_RESPONSE_MUTATION_ATTRS | {"init_headers"})
                            or part in (_FORBIDDEN_REFLECTIVE_ATTRS | {"__init__", "__class__", "__setattr__"})
                            for part in parts
                        ):
                            if memo is not None:
                                memo[visit_key] = True
                            return (True, None, False)
                        if call_args:
                            if isinstance(call_args[0], ast.Starred):
                                if memo is not None:
                                    memo[visit_key] = True
                                return (True, None, False)
                            seg_expr: ast.AST = call_args[0]
                            for idx_seg, seg in enumerate(parts):
                                if _inspect_dynamic_attr_access(seg_expr, ast.Constant(value=seg)):
                                    if memo is not None:
                                        memo[visit_key] = True
                                    return (True, None, False)
                                if idx_seg + 1 < len(parts):
                                    seg_expr = ast.Attribute(value=seg_expr, attr=seg, ctx=ast.Load())

            # Handle instantiated/local/Depends-injected service method calls, `super()`, fluent chains, and `self.<method>()` hops.
            call_owner_cands: list[tuple[object, object | None]] = []
            if is_attr_fe:
                fe_val_id = id(func_expr.value)
                owner_cands = expr_recv_cache.get(fe_val_id)
                if owner_cands is None:
                    owner_cands = _resolve_receiver_owners(
                        func_expr.value, env, local_ast, param_types, fn_module, bound_self,
                        memos=memos, attr_log=attr_log, possible_values=possible_values,
                        raw_assignments=syntax.raw_assignments,
                    )
                    expr_recv_cache[fe_val_id] = owner_cands
                for owner_cand in owner_cands:
                    if isinstance(owner_cand, super):
                        val = getattr(owner_cand, func_expr.attr, _MISSING)
                        if val is not _MISSING and val is not None:
                            call_owner_cands.append((val, bound_self))
                    else:
                        val = inspect.getattr_static(owner_cand, func_expr.attr, _MISSING)
                        if val is _MISSING:
                            val = getattr(owner_cand, func_expr.attr, _MISSING)
                        if attr_log is not None:
                            attr_log.append((owner_cand, func_expr.attr, val))
                        if val is not _MISSING and val is not None:
                            call_owner_cands.append((val, owner_cand))
                        if isinstance(owner_cand, type):
                            _enqueue_first_party_dunders(owner_cand, None)
                        elif _is_walkable_object_instance(owner_cand, fn_module):
                            _enqueue_first_party_dunders(type(owner_cand), owner_cand)

            # Collect candidate runtime targets (handles multiply-assigned/chained/walrus/ternary/multi-owner callables).
            cand_pairs: list[tuple[object, object | None]] = []
            if resolved is not None:
                cand_pairs.append((resolved, None))
            for c_fn, c_own in call_owner_cands:
                if all(not (c_fn is ex_fn and c_own is ex_own) for ex_fn, ex_own in cand_pairs):
                    cand_pairs.append((c_fn, c_own))
            if is_name_fe and possible_values and raw_name in possible_values:
                for cand in possible_values[raw_name]:
                    if cand is not None and all(cand is not ex_fn for ex_fn, _ in cand_pairs):
                        cand_pairs.append((cand, None))

            # Unwrap runtime `functools.partial` BEFORE call-site reflective/mutator guards,
            # failing closed on partials wrapping reflective or mutator callables.
            unwrapped_cands: list[tuple[object, object, tuple[object, ...], dict[str, object], object | None]] = []
            has_partial_cand = False
            has_setattr_cand = False
            has_obj_setattr_cand = False
            has_getattr_cand = False
            has_mc_cand = False
            has_ag_cand = False
            has_type_cand = False
            has_rt_mc_ag_cand = False
            for cand, call_owner in cand_pairs:
                if type(cand) is functools.partial or isinstance(cand, functools.partial):
                    target_cand, p_args, p_kw = _unwrap_runtime_partial(cand)
                    t_id = id(target_cand)
                    if (
                        _partial_bindings_imply_html(p_args, p_kw)
                        or _is_forbidden_reflective_object(target_cand, memos=memos)
                        or t_id in _INDIRECTION_FORBIDDEN_CALLABLE_IDS
                        or t_id in _SETATTR_LIKE_CALLABLE_IDS
                        or t_id in _ITEM_MUTATOR_CALLABLE_IDS
                    ):
                        if memo is not None:
                            memo[visit_key] = True
                        return (True, None, False)
                    unwrapped_cands.append((cand, target_cand, p_args, p_kw, call_owner))
                    tc = target_cand
                else:
                    unwrapped_cands.append((cand, cand, (), {}, call_owner))
                    tc = cand
                if _is_forbidden_reflective_object(
                    tc,
                    allow_setattr_descriptor=True,
                    allow_super_init=is_super_init_call,
                    memos=memos,
                ):
                    if memo is not None:
                        memo[visit_key] = True
                    return (True, None, False)
                tc_id = id(tc)
                if tc_id in _SPECIAL_CALL_TARGET_IDS:
                    if tc is functools.partial:
                        has_partial_cand = True
                    elif tc is getattr:
                        has_getattr_cand = True
                    elif tc is type:
                        has_type_cand = True
                    elif tc is operator.methodcaller:
                        has_mc_cand = True
                    elif tc is operator.attrgetter:
                        has_ag_cand = True
                    elif tc_id in _SETATTR_LIKE_CALLABLE_IDS:
                        has_setattr_cand = True
                        if tc is object.__setattr__:
                            has_obj_setattr_cand = True
                elif type(tc) is operator.methodcaller or type(tc) is operator.attrgetter or isinstance(tc, (operator.methodcaller, operator.attrgetter)):
                    has_rt_mc_ag_cand = True

            # Fail closed on inline `functools.partial(...)` wrapping reflective/mutator callables.
            if has_partial_cand and call_args:
                first_p_arg = call_args[0]
                if isinstance(first_p_arg, ast.Starred):
                    if memo is not None:
                        memo[visit_key] = True
                    return (True, None, False)
                p_wrapped_target = _resolve_ast_target(first_p_arg, env, attr_log=attr_log)
                if (
                    p_wrapped_target is not None
                    and (
                        _is_forbidden_reflective_object(p_wrapped_target)
                        or id(p_wrapped_target) in _INDIRECTION_FORBIDDEN_CALLABLE_IDS
                        or p_wrapped_target in _SETATTR_LIKE_CALLABLES
                        or p_wrapped_target in _ITEM_MUTATOR_CALLABLES
                    )
                ):
                    if memo is not None:
                        memo[visit_key] = True
                    return (True, None, False)

            is_attr_dunder_setattr = (
                raw_name in {"__setattr__", "__delattr__"} and isinstance(func_expr, ast.Attribute)
            )
            if is_attr_dunder_setattr or has_setattr_cand:
                # Allow ONLY frozen-dataclass `__post_init__` calls `object.__setattr__(self, "<safe_literal>", val)`.
                is_safe_post_init_setattr = (
                    getattr(target, "__name__", None) == "__post_init__"
                    and has_obj_setattr_cand
                    and len(call_args) == 3
                    and syntax.first_pos_param is not None
                    and isinstance(call_args[0], ast.Name)
                    and call_args[0].id == syntax.first_pos_param
                )
                if is_safe_post_init_setattr:
                    ok_attr, attr_val = _resolve_const_str(call_args[1], env, local_ast, mutated_globals=eff_mutated_globals)
                    if not ok_attr or attr_val in (_DYNAMIC_RESPONSE_MUTATION_ATTRS | {"__class__", "__dict__"}):
                        is_safe_post_init_setattr = False
                if not is_safe_post_init_setattr:
                    if memo is not None:
                        memo[visit_key] = True
                    return (True, None, False)

            is_builtin_getattr = (
                raw_name == "getattr"
                and isinstance(func_expr, ast.Name)
                and env.get("getattr") in (None, _LOCAL_SHADOW_SENTINEL)
            )
            if is_builtin_getattr or has_getattr_cand:
                if len(call_args) < 2:
                    if memo is not None:
                        memo[visit_key] = True
                    return (True, None, False)
                ok_ga, ga_val = _resolve_const_str(call_args[1], env, local_ast, mutated_globals=eff_mutated_globals)
                if (
                    not ok_ga
                    or ga_val in (_FORBIDDEN_REFLECTIVE_ATTRS | {"__init__", "__class__", "__setattr__"})
                    or ga_val in (_DYNAMIC_RESPONSE_MUTATION_ATTRS | {"init_headers"})
                    or _inspect_dynamic_attr_access(call_args[0], call_args[1])
                ):
                    if memo is not None:
                        memo[visit_key] = True
                    return (True, None, False)

            if has_mc_cand or has_ag_cand:
                is_attrgetter_call = has_ag_cand
                if not call_args or (is_attrgetter_call and call_keywords):
                    if memo is not None:
                        memo[visit_key] = True
                    return (True, None, False)
                mc_attr_args = call_args if is_attrgetter_call else call_args[:1]
                for mc_arg in mc_attr_args:
                    if isinstance(mc_arg, ast.Starred):
                        if memo is not None:
                            memo[visit_key] = True
                        return (True, None, False)
                    ok_mc, mc_val = _resolve_const_str(mc_arg, env, local_ast, mutated_globals=eff_mutated_globals)
                    if (
                        not ok_mc
                        or not isinstance(mc_val, str)
                        or not mc_val
                        or any(
                            not part
                            or part in _HEADER_MUTATION_METHODS
                            or part in (_DYNAMIC_RESPONSE_MUTATION_ATTRS | {"init_headers"})
                            or part in (_FORBIDDEN_REFLECTIVE_ATTRS | {"__init__", "__class__", "__setattr__"})
                            for part in mc_val.split(".")
                        )
                    ):
                        if memo is not None:
                            memo[visit_key] = True
                        return (True, None, False)

            if has_rt_mc_ag_cand:
                for _, cand_mc, _, _, _ in unwrapped_cands:
                    if isinstance(cand_mc, (operator.methodcaller, operator.attrgetter)):
                        rt_mc_names = _operator_attr_names(cand_mc)
                        if not rt_mc_names:
                            if memo is not None:
                                memo[visit_key] = True
                            return (True, None, False)
                        for mc_name_rt in rt_mc_names:
                            parts = mc_name_rt.split(".")
                            if any(
                                not part
                                or part in _HEADER_MUTATION_METHODS
                                or part in (_DYNAMIC_RESPONSE_MUTATION_ATTRS | {"init_headers"})
                                or part in (_FORBIDDEN_REFLECTIVE_ATTRS | {"__init__", "__class__", "__setattr__"})
                                for part in parts
                            ):
                                if memo is not None:
                                    memo[visit_key] = True
                                return (True, None, False)
                            if call_args:
                                if isinstance(call_args[0], ast.Starred):
                                    if memo is not None:
                                        memo[visit_key] = True
                                    return (True, None, False)
                                seg_expr_rt: ast.AST = call_args[0]
                                for idx_seg, seg in enumerate(parts):
                                    if _inspect_dynamic_attr_access(seg_expr_rt, ast.Constant(value=seg)):
                                        if memo is not None:
                                            memo[visit_key] = True
                                        return (True, None, False)
                                    if idx_seg + 1 < len(parts):
                                        seg_expr_rt = ast.Attribute(value=seg_expr_rt, attr=seg, ctx=ast.Load())

            # Fail closed when a header or `__dict__` container escapes into an unbound/external call
            # (e.g. `operator.setitem(resp.headers, ...)`, `list.clear(resp.headers.raw)`,
            # `MutableHeaders.__setitem__(resp.headers, ...)`, or `mutate(resp.headers)`).
            if syntax.has_header_or_dict_ref:
                is_response_ctor = any(
                    isinstance(tc, type) and issubclass(tc, (Response, StarletteHTTPException))
                    for _, tc, _, _, _ in unwrapped_cands
                ) or canonical_name in _RESPONSE_CLASS_NAMES_ALL or canonical_name in {"HTTPException", "StarletteHTTPException"}
                if any(tc in _ITEM_MUTATOR_CALLABLES for _, tc, _, _, _ in unwrapped_cands) and any(
                    _expr_touches_header_or_dict(a) for a in call_args
                ):
                    if memo is not None:
                        memo[visit_key] = True
                    return (True, None, False)
                if not is_response_ctor and (
                    any(_expr_touches_header_or_dict(a) for a in call_args)
                    or any(_expr_touches_header_or_dict(kw.value) for kw in call_keywords)
                ):
                    if memo is not None:
                        memo[visit_key] = True
                    return (True, None, False)

            # Allow ONLY exact 1-non-starred-positional-arg `type(x)` (fail closed on `type(*args)`, 3-arg `type`, kwargs).
            if has_type_cand or (raw_name == "type" and isinstance(func_expr, ast.Name)):
                is_safe_one_arg_type = (
                    not call_keywords
                    and len(call_args) == 1
                    and not isinstance(call_args[0], ast.Starred)
                )
                if (
                    any(
                        tc is type and (len(p_a) != 0 or bool(p_kw) or not is_safe_one_arg_type)
                        for _, tc, p_a, p_kw, _ in unwrapped_cands
                    )
                    or (
                        isinstance(func_expr, ast.Name)
                        and func_expr.id == "type"
                        and env.get(func_expr.id) in (None, _LOCAL_SHADOW_SENTINEL)
                        and not is_safe_one_arg_type
                    )
                ):
                    if memo is not None:
                        memo[visit_key] = True
                    return (True, None, False)

            # Check local `Response` / `HTTPException` subclasses across multi-hop local aliases.
            local_cls_name: str | None = None
            if local_response_classes and isinstance(func_expr, ast.Name):
                cur_alias = func_expr.id
                seen_aliases: set[str] = set()
                while cur_alias not in seen_aliases:
                    seen_aliases.add(cur_alias)
                    if cur_alias in local_response_classes:
                        local_cls_name = cur_alias
                        break
                    next_alias = local_ast.get(cur_alias)
                    if isinstance(next_alias, ast.Name):
                        cur_alias = next_alias.id
                        continue
                    break
            if local_cls_name is not None:
                if local_response_classes[local_cls_name]:
                    if memo is not None:
                        memo[visit_key] = True
                    return (True, None, False)
                if _check_response_call(
                    None,
                    None,
                    call_args,
                    call_keywords,
                    env,
                    local_ast,
                    force_response_check=True,
                    mutated_globals=eff_mutated_globals,
                            name_load_counts=local_load_counts,
                ):
                    if memo is not None:
                        memo[visit_key] = True
                    return (True, None, False)

            if not unwrapped_cands:
                if canonical_name in _RESPONSE_AND_EXC_NAMES and _check_response_call(
                    None,
                    canonical_name,
                    call_args,
                    call_keywords,
                    env,
                    local_ast,
                    mutated_globals=eff_mutated_globals,
                            name_load_counts=local_load_counts,
                ):
                    if memo is not None:
                        memo[visit_key] = True
                    return (True, None, False)
                continue

            for cand, target_cand, p_args, p_kw, call_owner in unwrapped_cands:
                is_tc_type = isinstance(target_cand, type)
                if is_tc_type:
                    _enqueue_first_party_dunders(target_cand, None)

                eff_canon = canonical_name if target_cand is cand else getattr(target_cand, "__name__", None)
                if (
                    eff_canon in _RESPONSE_AND_EXC_NAMES
                    or (is_tc_type and issubclass(target_cand, (Response, StarletteHTTPException)))
                ) and _check_response_call(
                    target_cand,
                    eff_canon,
                    call_args,
                    call_keywords,
                    env,
                    local_ast,
                    partial_args=p_args,
                    partial_keywords=p_kw,
                    mutated_globals=eff_mutated_globals,
                            name_load_counts=local_load_counts,
                ):
                    if memo is not None:
                        memo[visit_key] = True
                    return (True, None, False)

                # Trace callable helpers: check return annotations on ANY resolved callable, and recurse
                # into same-module, first-party (`packages.*`/`tools.*`/`road.*`/`verifier.*`/`evals.*`/`db.*`),
                # bound-method/instance, instantiated-class, and closure helpers across every wrapper layer.
                if (
                    not is_tc_type
                    and callable(target_cand)
                    and not inspect.isbuiltin(target_cand)
                ):
                    cand_layers = _iter_callable_layers(target_cand)
                    should_recurse = False
                    for h_layer, h_self in cand_layers:
                        if _is_dynamic_exec_callable(h_layer, h_self if h_self is not None else call_owner, memos=memos):
                            if memo is not None:
                                memo[visit_key] = True
                            return (True, None, False)
                        h_mod = getattr(h_layer, "__module__", None) or ""
                        if (
                            h_mod == fn_module
                            or _is_first_party_module_name(h_mod)
                            or id(cand) in closure_ids
                            or id(target_cand) in closure_ids
                            or id(h_layer) in closure_ids
                        ):
                            should_recurse = True
                            break
                    if _endpoint_annotation_declares_html(
                        target_cand, memo=ann_memo, fail_closed_unresolved=not should_recurse, memos=memos,
                    ):
                        if memo is not None:
                            memo[visit_key] = True
                        return (True, None, False)
                    if should_recurse:
                        if call_owner is not None:
                            for h_layer, h_self in cand_layers:
                                eff_self = h_self if h_self is not None else call_owner
                                sub_html, _, sub_cycle = _inspect_single_layer(
                                    h_layer,
                                    eff_self,
                                    active=active,
                                    call_seen=call_seen,
                                    cycle_seen=cycle_seen,
                                    require_source=False,
                                    memo=memo,
                                    memos=memos,
                                    pending_clean=pending_clean,
                                )
                                if sub_html:
                                    if memo is not None:
                                        memo[visit_key] = True
                                    return (True, None, False)
                                any_cycle = any_cycle or sub_cycle
                        else:
                            sub_html, _, sub_cycle = _inspect_endpoint_body_impl(
                                target_cand,
                                active=active,
                                call_seen=call_seen,
                                cycle_seen=cycle_seen,
                                require_source=False,
                                memo=memo,
                                memos=memos,
                                pending_clean=pending_clean,
                            )
                            if sub_html:
                                if memo is not None:
                                    memo[visit_key] = True
                                return (True, None, False)
                            any_cycle = any_cycle or sub_cycle

        # Inspect every first-party / same-module / closure callable referenced anywhere in the
        # body (e.g., passed to `run_in_threadpool(render, ...)`, returned by a `Depends(...)`
        # factory, default-bound, custom dunders, or stored in a container table).
        for ref_fn, item_owner in referenced_callables:
            base_ref = ref_fn.func if isinstance(ref_fn, functools.partial) else ref_fn
            if any(
                _is_dynamic_exec_callable(hl, hs if hs is not None else item_owner, memos=memos)
                for hl, hs in _iter_callable_layers(base_ref)
            ):
                if memo is not None:
                    memo[visit_key] = True
                return (True, None, False)
            is_fp_ref = _is_first_party_or_closure_callable(ref_fn, fn_module, closure_ids)
            if not any(base_ref is d for d in _ALLOWED_SAFE_THIRD_PARTY_DECORATORS) and _endpoint_annotation_declares_html(
                base_ref, memo=ann_memo, fail_closed_unresolved=not is_fp_ref, memos=memos,
            ):
                if memo is not None:
                    memo[visit_key] = True
                return (True, None, False)
            if is_fp_ref:
                if item_owner is not None:
                    for h_layer, h_self in _iter_callable_layers(base_ref):
                        eff_self = h_self if h_self is not None else item_owner
                        sub_html, _, sub_cycle = _inspect_single_layer(
                            h_layer,
                            eff_self,
                            active=active,
                            call_seen=call_seen,
                            cycle_seen=cycle_seen,
                            require_source=False,
                            memo=memo,
                            memos=memos,
                            pending_clean=pending_clean,
                        )
                        if sub_html:
                            if memo is not None:
                                memo[visit_key] = True
                            return (True, None, False)
                        any_cycle = any_cycle or sub_cycle
                else:
                    sub_html, _, sub_cycle = _inspect_endpoint_body_impl(
                        base_ref,
                        active=active,
                        call_seen=call_seen,
                        cycle_seen=cycle_seen,
                        require_source=False,
                        memo=memo,
                        memos=memos,
                        pending_clean=pending_clean,
                    )
                    if sub_html:
                        if memo is not None:
                            memo[visit_key] = True
                        return (True, None, False)
                    any_cycle = any_cycle or sub_cycle

        call_seen.add(visit_key)
        if any_cycle and cycle_seen is not None:
            cycle_seen.add(visit_key)
        if memo is not None and not any_cycle:
            memo[visit_key] = False
        if memos is not None:
            if not any_cycle:
                for c_id, _ in dunder_checked_cls:
                    memos.clean_classes.add(c_id)
                memos._pinned.extend(dunder_checked_objs)
                if not closure_ids and not saw_locals_class:
                    for af_id, af_owner_id, af_obj, af_owner in audited_annotate_records:
                        memos.clean_annotate_funcs.add((af_id, af_owner_id, mod_bucket))
                        memos._pinned.append(af_obj)
                        if af_owner is not None:
                            memos._pinned.append(af_owner)
                    if not saw_response_partial:
                        for r_id, ro_id, r_val_ref, r_obj, r_owner in promotable_ref_entries:
                            memos.clean_ref_keys.add((r_id, ro_id, r_val_ref, mod_bucket))
                            memos._pinned.append(r_obj)
                            if r_owner is not None:
                                memos._pinned.append(r_owner)
            elif pending_clean is not None:
                p_cls, p_af, p_rk, ip_c, ip_a, ip_r = pending_clean
                for c_obj in dunder_checked_objs:
                    c_id = id(c_obj)
                    if c_id not in ip_c:
                        p_cls.append((c_id, c_obj))
                if not closure_ids and not saw_locals_class:
                    for af_id, af_owner_id, af_obj, af_owner in audited_annotate_records:
                        af_k = (af_id, af_owner_id, mod_bucket)
                        if af_k not in ip_a:
                            p_af.append((af_k, af_obj, af_owner))
                    if not saw_response_partial:
                        for r_id, ro_id, r_val_ref, r_obj, r_owner in promotable_ref_entries:
                            rk_k = (r_id, ro_id, r_val_ref, mod_bucket)
                            if rk_k not in ip_r:
                                p_rk.append((rk_k, r_obj, r_owner))
        return (False, None, any_cycle)
    finally:
        active.discard(visit_key)


def _inspect_endpoint_body_impl(
    fn: object,
    *,
    active: set[tuple[int, int]],
    call_seen: set[tuple[int, int]],
    cycle_seen: set[tuple[int, int]] | None = None,
    require_source: bool,
    memo: dict[tuple[int, int], bool] | None,
    memos: _CensusMemos | None = None,
    dependant: object | None = None,
    pending_clean: tuple[list[tuple[int, object]], list[tuple[tuple[int, int, str | None], object, object | None]], list[tuple[tuple[int, int, bool, str | None], object, object | None]]] | None = None,
) -> tuple[bool, str | None, bool]:
    """Walk and inspect EVERY decorator/wrapper layer along `__wrapped__` with per-call cycle-safe memoization."""
    if fn is None or not callable(fn):
        return (False, "endpoint is not callable" if require_source else None, False)

    if isinstance(fn, type) and issubclass(fn, (Response, StarletteHTTPException)):
        return (True, None, False)

    if isinstance(fn, functools.partial):
        base_fn, p_args, p_kw = _unwrap_runtime_partial(fn)
        if _partial_bindings_imply_html(p_args, p_kw):
            return (True, None, False)
        if isinstance(base_fn, type) and issubclass(base_fn, (Response, StarletteHTTPException)):
            return (True, None, False)

    layers = _iter_callable_layers(fn)
    if not layers:
        return (False, "endpoint is not inspectable" if require_source else None, False)

    any_cycle = False
    first_err: str | None = None
    for idx, (layer_target, layer_self) in enumerate(layers):
        sub_html, sub_err, sub_cycle = _inspect_single_layer(
            layer_target,
            layer_self,
            active=active,
            call_seen=call_seen,
            cycle_seen=cycle_seen,
            require_source=require_source,
            memo=memo,
            memos=memos,
            dependant=dependant if idx == 0 else None,
            pending_clean=pending_clean,
        )
        if sub_html:
            return (True, None, False)
        if sub_err is not None and first_err is None:
            first_err = sub_err
        any_cycle = any_cycle or sub_cycle
    return (False, first_err, any_cycle)


def _inspect_endpoint_body(
    fn: object,
    *,
    visited: set[tuple[int, int]] | None = None,
    require_source: bool = True,
    memo: dict[tuple[int, int], bool] | None = None,
    memos: _CensusMemos | None = None,
    dependant: object | None = None,
) -> tuple[bool, str | None]:
    """Return `(returns_html, inspect_error)` for `fn`, first-party helpers, and closure/method calls.

    When `require_source=True` (for the endpoint or dependency itself), failure
    to inspect Python source fails closed with a non-None `inspect_error`.
    """
    active = set() if visited is None else visited
    call_seen: set[tuple[int, int]] = set()
    cycle_seen: set[tuple[int, int]] = set()
    eff_memo = memo if memo is not None else (memos.body_memo if memos is not None else None)
    pending_clean = ([], [], [], set(), set(), set()) if (memos is not None and not active) else None
    returns_html, inspect_err, _ = _inspect_endpoint_body_impl(
        fn,
        active=active,
        call_seen=call_seen,
        cycle_seen=cycle_seen,
        require_source=require_source,
        memo=eff_memo,
        memos=memos,
        dependant=dependant,
        pending_clean=pending_clean,
    )
    if not returns_html and inspect_err is None and not active:
        if eff_memo is not None:
            for key in call_seen:
                eff_memo[key] = False
        if memos is not None and pending_clean is not None:
            p_cls, p_af, p_rk, _, _, _ = pending_clean
            for c_id, c_obj in p_cls:
                memos.clean_classes.add(c_id)
                memos._pinned.append(c_obj)
            for af_key, af_obj, af_owner in p_af:
                memos.clean_annotate_funcs.add(af_key)
                memos._pinned.append(af_obj)
                if af_owner is not None:
                    memos._pinned.append(af_owner)
            for rk_key, r_obj, r_owner in p_rk:
                memos.clean_ref_keys.add(rk_key)
                memos._pinned.append(r_obj)
                if r_owner is not None:
                    memos._pinned.append(r_owner)
    return (returns_html, inspect_err)


def _endpoint_body_returns_html(fn, *, visited: set[tuple[int, int]] | None = None) -> bool:
    """Statically inspect `fn` and first-party/closure helpers for HTML/broad-media Response construction."""
    returns_html, inspect_err = _inspect_endpoint_body(fn, visited=visited, require_source=True)
    return returns_html or bool(inspect_err)


def _is_allowed_exception_handler(
    handler: object,
    *,
    exc_mw: object | None = None,
    key: object = _MISSING,
    is_server_error: bool = False,
) -> bool:
    if any(handler is allowed for allowed in ALLOWED_EXCEPTION_HANDLER_OBJECTS):
        return True
    if (
        _ALLOWED_BROWSER_HTTP_ERROR_HANDLER is not None
        and handler is _ALLOWED_BROWSER_HTTP_ERROR_HANDLER
        and not is_server_error
        and key is StarletteHTTPException
    ):
        return True
    if (
        _ALLOWED_BROWSER_SERVER_ERROR_HANDLER is not None
        and handler is _ALLOWED_BROWSER_SERVER_ERROR_HANDLER
        and exc_mw is None
        and (key is Exception or (is_server_error is True and key is _MISSING))
    ):
        return True
    if (
        exc_mw is not None
        and inspect.ismethod(handler)
        and handler.__self__ is exc_mw
        and handler.__func__ in (ExceptionMiddleware.http_exception, ExceptionMiddleware.websocket_exception)
    ):
        return True
    return False


def _is_fastapi_builtin_route(ctx, orig: BaseRoute) -> bool:
    if ctx._route_context is not None or type(orig) is not Route:
        return False
    if not (set(orig.__dict__.keys()) <= _STOCK_ROUTE_FIELDS):
        return False
    if getattr(orig.matches, "__func__", None) is not Route.matches or getattr(orig.handle, "__func__", None) is not Route.handle:
        return False
    endpoint = getattr(orig, "endpoint", None)
    expected_code = _STOCK_BUILTIN_ROUTE_CODES.get(ctx.path or "")
    return (
        expected_code is not None
        and getattr(endpoint, "__code__", None) is expected_code
        and getattr(endpoint, "__globals__", None) is _fastapi_applications.__dict__
    )


def _is_allowed_assets_mount(ctx, orig: BaseRoute) -> bool:
    sf_app = getattr(orig, "app", None)
    if not (
        ctx._route_context is None
        and type(orig) is Mount
        and set(orig.__dict__.keys()) <= _STOCK_MOUNT_FIELDS
        and getattr(orig.matches, "__func__", None) is Mount.matches
        and getattr(orig.handle, "__func__", None) is Mount.handle
        and ctx.path == ASSETS_MOUNT_PATH
        and getattr(orig, "name", None) == ASSETS_MOUNT_NAME
        and type(sf_app) is StaticFiles
        and set(sf_app.__dict__.keys()) <= _STOCK_STATIC_FILES_FIELDS
        and getattr(sf_app, "html", True) is False
        and getattr(sf_app, "follow_symlink", True) is False
        and type(getattr(sf_app, "config_checked", None)) is bool
    ):
        return False
    sf_dir = getattr(sf_app, "directory", None)
    if sf_dir is not None and not isinstance(sf_dir, (str, pathlib.Path)):
        return False
    sf_pkgs = getattr(sf_app, "packages", None)
    if sf_pkgs is not None:
        return False
    sf_all_dirs = getattr(sf_app, "all_directories", None)
    if type(sf_all_dirs) is not list or any(not isinstance(d, (str, pathlib.Path)) for d in sf_all_dirs):
        return False
    return True


def _is_allowed_spa_catchall(app: FastAPI, ctx, orig: BaseRoute, methods: set[str], path: str | None) -> bool:
    endpoint = getattr(orig, "endpoint", None)
    return (
        ctx._route_context is None
        and type(orig) is APIRoute
        and path == SPA_CATCHALL_PATH
        and getattr(orig, "name", None) == SPA_ROUTE_NAME
        and methods == {"GET"}
        and getattr(orig, "include_in_schema", True) is False
        and _CONSOLE_SPA_CODE is not None
        and getattr(endpoint, "__code__", None) is _CONSOLE_SPA_CODE
        and getattr(endpoint, "__globals__", None) is api.__dict__
        and bool(app.routes)
        and orig is app.routes[-1]
    )


def _is_machine_path(path: str) -> bool:
    return path in MACHINE_EXACT_PATHS or path.startswith(MACHINE_PATH_PREFIXES)


def _collect_low_priority_routes(app: FastAPI) -> list[object]:
    found: list[object] = []
    seen: set[int] = set()

    def _add(item: object) -> None:
        if id(item) not in seen:
            seen.add(id(item))
            found.append(item)

    if hasattr(app.router, "_iter_low_priority_routes"):
        for item in app.router._iter_low_priority_routes():
            _add(item)
    for item in getattr(app.router, "_low_priority_routes", ()):
        _add(item)
    fg = getattr(app.router, "_frontend_routes", None)
    if fg is not None and getattr(fg, "routes", ()):
        _add(fg)
    for route in app.routes:
        if hasattr(route, "effective_low_priority_routes"):
            for item in route.effective_low_priority_routes():
                _add(item)
    return found


def _low_priority_label(item: object) -> str:
    orig = getattr(item, "original_route", item)
    sub_routes = getattr(orig, "routes", ())
    paths = [getattr(r, "path", getattr(r, "path_prefix", repr(r))) for r in sub_routes]
    if paths:
        return f"{type(orig).__name__}({paths!r})"
    return f"{type(orig).__name__}(path={getattr(item, 'path', None)!r})"


def _audit_middleware_stack(app: FastAPI) -> list[str]:
    """Verify `app.build_middleware_stack` and (if built) `app.middleware_stack` are unmodified (exact identity)."""
    violations: list[str] = []
    build_fn = getattr(app, "build_middleware_stack", None)
    build_self = getattr(build_fn, "__self__", None)
    build_func = getattr(build_fn, "__func__", build_fn)
    if (
        build_self is not app
        or build_func not in (FastAPI.build_middleware_stack, Starlette.build_middleware_stack)
    ):
        b_id = _callable_ident(build_func)
        violations.append(
            f"forbidden app.build_middleware_stack override: {b_id[0]}.{b_id[1]}"
        )

    stack = getattr(app, "middleware_stack", None)
    if stack is None:
        return violations
    user_mw = list(getattr(app, "user_middleware", ()))

    # Expected chain built by FastAPI.build_middleware_stack():
    #   ServerErrorMiddleware(debug=False)
    #     -> user_middleware[0..n-1] (in order)
    #     -> ExceptionMiddleware(debug=False)
    #     -> AsyncExitStackMiddleware
    #     -> app.router
    expected_steps: list[tuple[str, type | None]] = [("ServerErrorMiddleware", ServerErrorMiddleware)]
    for idx, mw in enumerate(user_mw):
        expected_steps.append((f"user_middleware[{idx}]", getattr(mw, "cls", None)))
    expected_steps.append(("ExceptionMiddleware", ExceptionMiddleware))
    expected_steps.append(("AsyncExitStackMiddleware", AsyncExitStackMiddleware))

    cur: object = stack
    seen_ids: set[int] = set()
    for step_label, expected_cls in expected_steps:
        if cur is None or id(cur) in seen_ids:
            violations.append(
                f"forbidden app.middleware_stack modification: chain terminated early before {step_label}"
            )
            return violations
        seen_ids.add(id(cur))
        cur_type = type(cur)
        if expected_cls is None or cur_type is not expected_cls:
            ident = _callable_ident(cur_type)
            exp_ident = _callable_ident(expected_cls) if expected_cls is not None else (None, None)
            violations.append(
                f"forbidden app.middleware_stack layer at {step_label}: "
                f"got {ident[0]}.{ident[1]}, expected {exp_ident[0]}.{exp_ident[1]}"
            )
            return violations
        expected_layer_fields = _STOCK_MIDDLEWARE_LAYER_FIELDS.get(cur_type, frozenset({"app"}))
        cur_dict = getattr(cur, "__dict__", None)
        if type(cur_dict) is not dict or not (set(cur_dict.keys()) <= expected_layer_fields):
            extra_layer_keys = sorted(set(cur_dict.keys()) - expected_layer_fields) if isinstance(cur_dict, dict) else ["<non-dict>"]
            violations.append(
                f"forbidden app.middleware_stack {step_label} custom attributes: {extra_layer_keys}"
            )
        if step_label == "ServerErrorMiddleware":
            if bool(getattr(cur, "debug", False)):
                violations.append(
                    "forbidden app.middleware_stack ServerErrorMiddleware(debug=True) serves 500 HTML tracebacks"
                )
            err_handler = getattr(cur, "handler", None)
            if err_handler is not None and not _is_allowed_exception_handler(
                err_handler, is_server_error=True
            ):
                h_id = _callable_ident(err_handler)
                violations.append(
                    f"forbidden app.middleware_stack ServerErrorMiddleware handler {h_id[0]}.{h_id[1]}"
                )
        elif step_label.startswith("user_middleware["):
            if not any(cur_type is allowed for allowed in ALLOWED_MIDDLEWARE_CLASSES):
                u_id = _callable_ident(cur_type)
                violations.append(
                    f"forbidden app.middleware_stack user layer {u_id[0]}.{u_id[1]}"
                )
        elif step_label == "ExceptionMiddleware":
            if bool(getattr(cur, "debug", False)):
                violations.append(
                    "forbidden app.middleware_stack ExceptionMiddleware(debug=True)"
                )
            for map_name in ("_status_handlers", "_exception_handlers"):
                for key, handler in (getattr(cur, map_name, None) or {}).items():
                    if not _is_allowed_exception_handler(handler, exc_mw=cur, key=key):
                        h_id = _callable_ident(handler)
                        violations.append(
                            f"forbidden app.middleware_stack ExceptionMiddleware handler "
                            f"for {key!r}: {h_id[0]}.{h_id[1]}"
                        )
        elif step_label == "AsyncExitStackMiddleware":
            if type(getattr(cur, "context_name", None)) is not str:
                violations.append(
                    "forbidden app.middleware_stack AsyncExitStackMiddleware non-str context_name"
                )
        if not hasattr(cur, "app"):
            violations.append(
                f"forbidden app.middleware_stack layer at {step_label} missing .app link"
            )
            return violations
        cur = getattr(cur, "app")

    if cur is not app.router:
        t_id = _callable_ident(type(cur))
        violations.append(
            f"forbidden app.middleware_stack terminal target: got {t_id[0]}.{t_id[1]} instead of app.router"
        )
    return violations


def _audit_lifespan_context(ctx: object, *, seen: set[int] | None = None) -> list[str]:
    """Verify `lifespan_context` is an unmodified default/merged-default Starlette/FastAPI lifespan with no startup/shutdown hooks."""
    if seen is None:
        seen = set()
    if ctx is None:
        return ["forbidden app.router.lifespan_context=None"]
    if id(ctx) in seen:
        return ["forbidden cyclic app.router.lifespan_context"]
    seen.add(id(ctx))
    if type(ctx) in (FastAPIDefaultLifespan, StarletteDefaultLifespan):
        ls_violations: list[str] = []
        ls_dict = getattr(ctx, "__dict__", None)
        if type(ls_dict) is not dict or not (set(ls_dict.keys()) <= _STOCK_DEFAULT_LIFESPAN_FIELDS):
            extra_ls = sorted(set(ls_dict.keys()) - _STOCK_DEFAULT_LIFESPAN_FIELDS) if isinstance(ls_dict, dict) else ["<non-dict>"]
            ls_violations.append(f"forbidden custom attributes on DefaultLifespan: {extra_ls}")
        ls_router = getattr(ctx, "_router", None)
        if ls_router is None:
            ls_router = getattr(ctx, "router", None)
        if ls_router is not None and not isinstance(ls_router, Router):
            ls_violations.append(f"forbidden DefaultLifespan._router type: {type(ls_router).__name__}")
        startup = list(getattr(ls_router, "on_startup", ()) or ())
        if startup:
            names = [f"{_callable_ident(fn)[0]}.{_callable_ident(fn)[1]}" for fn in startup]
            ls_violations.append(f"forbidden lifespan router.on_startup handlers: {names}")
        shutdown = list(getattr(ls_router, "on_shutdown", ()) or ())
        if shutdown:
            names = [f"{_callable_ident(fn)[0]}.{_callable_ident(fn)[1]}" for fn in shutdown]
            ls_violations.append(f"forbidden lifespan router.on_shutdown handlers: {names}")
        return ls_violations
    wrapped = getattr(ctx, "__wrapped__", ctx)
    w_id = _callable_ident(wrapped)
    if (
        _STOCK_MERGED_LIFESPAN_CODE is not None
        and getattr(wrapped, "__code__", None) is _STOCK_MERGED_LIFESPAN_CODE
        and getattr(wrapped, "__globals__", None) is _fastapi_routing.__dict__
    ):
        merged_violations: list[str] = []
        ctx_dict = getattr(ctx, "__dict__", None)
        if type(ctx_dict) is not dict or not (set(ctx_dict.keys()) <= {"__wrapped__"}):
            extra_m = sorted(set(ctx_dict.keys()) - {"__wrapped__"}) if isinstance(ctx_dict, dict) else ["<non-dict>"]
            merged_violations.append(f"forbidden custom attributes on merged lifespan_context: {extra_m}")
        if wrapped is not ctx:
            w_dict = getattr(wrapped, "__dict__", None)
            if type(w_dict) is not dict or w_dict:
                merged_violations.append(
                    f"forbidden custom attributes on merged lifespan_context.__wrapped__: {sorted(w_dict.keys()) if isinstance(w_dict, dict) else ['<non-dict>']}"
                )
        code = getattr(wrapped, "__code__", None)
        closure = getattr(wrapped, "__closure__", None)
        if code is not None and closure is not None:
            cells = {}
            for name, cell in zip(code.co_freevars, closure):
                try:
                    cells[name] = cell.cell_contents
                except ValueError:
                    pass
            if "original_context" in cells and "nested_context" in cells:
                merged_violations.extend(_audit_lifespan_context(cells["original_context"], seen=seen))
                merged_violations.extend(_audit_lifespan_context(cells["nested_context"], seen=seen))
                return merged_violations
        return merged_violations or [f"forbidden custom lifespan_context: {w_id[0]}.{w_id[1]}"]
    return [f"forbidden custom lifespan_context: {w_id[0]}.{w_id[1]}"]


def _audit_non_route_seams(app: FastAPI) -> list[str]:
    violations: list[str] = []
    if type(app) is not FastAPI:
        a_id = _callable_ident(type(app))
        violations.append(f"unrecognised route shape: forbidden FastAPI subclass {a_id[0]}.{a_id[1]}")
    if type(getattr(app, "router", None)) is not APIRouter:
        r_id = _callable_ident(type(getattr(app, "router", None)))
        violations.append(f"unrecognised route shape: forbidden APIRouter subclass {r_id[0]}.{r_id[1]}")
    app_dict = getattr(app, "__dict__", {})
    for attr_name in sorted(app_dict.keys()):
        if attr_name in _STOCK_FASTAPI_FIELDS:
            continue
        if attr_name == "openapi":
            oa_obj = app_dict["openapi"]
            if not any(oa_obj is allowed for allowed in ALLOWED_APP_OPENAPI_OBJECTS):
                oa_id = _callable_ident(oa_obj)
                violations.append(
                    f"unrecognised route shape: forbidden app.openapi override {oa_id[0]}.{oa_id[1]}"
                )
            continue
        violations.append(f"unrecognised route shape: unexpected custom attribute on app: {attr_name!r}")
    router_dict = getattr(app.router, "__dict__", {})
    for attr_name in sorted(router_dict.keys()):
        if attr_name not in _STOCK_API_ROUTER_FIELDS:
            violations.append(
                f"unrecognised route shape: unexpected custom attribute on app.router: {attr_name!r}"
            )
    if getattr(app.router, "route_class", None) is not APIRoute:
        rc_id = _callable_ident(getattr(app.router, "route_class", None))
        violations.append(f"forbidden app.router.route_class: {rc_id[0]}.{rc_id[1]}")
    webhooks = getattr(app, "webhooks", None)
    if type(webhooks) is not APIRouter:
        w_id = _callable_ident(type(webhooks))
        violations.append(f"unrecognised route shape: forbidden app.webhooks type {w_id[0]}.{w_id[1]}")
    else:
        wh_dict = getattr(webhooks, "__dict__", {})
        for attr_name in sorted(wh_dict.keys()):
            if attr_name not in _STOCK_API_ROUTER_FIELDS:
                violations.append(
                    f"unrecognised route shape: unexpected custom attribute on app.webhooks: {attr_name!r}"
                )
        if getattr(webhooks, "route_class", None) is not APIRoute:
            wrc_id = _callable_ident(getattr(webhooks, "route_class", None))
            violations.append(f"forbidden app.webhooks.route_class: {wrc_id[0]}.{wrc_id[1]}")
        if getattr(webhooks, "routes", None):
            violations.append("unrecognised route shape: forbidden non-empty app.webhooks.routes")
        if getattr(webhooks, "on_startup", None) or getattr(webhooks, "on_shutdown", None):
            violations.append("unrecognised route shape: forbidden hooks on app.webhooks")
    app_state = getattr(app, "state", None)
    if type(app_state) is not State:
        s_id = _callable_ident(type(app_state))
        violations.append(f"unrecognised route shape: forbidden custom app.state type {s_id[0]}.{s_id[1]}")
    else:
        state_obj_dict = getattr(app_state, "__dict__", {})
        extra_state_attrs = sorted(k for k in state_obj_dict.keys() if k != "_state")
        if extra_state_attrs or not isinstance(state_obj_dict.get("_state"), dict):
            violations.append(
                f"unrecognised route shape: unexpected app.state.__dict__ layout: {sorted(state_obj_dict.keys())}"
            )
    if bool(getattr(app, "debug", False)):
        violations.append(
            "forbidden app.debug=True — Starlette ServerErrorMiddleware serves 500 text/html tracebacks"
        )
    dep_overrides = getattr(app, "dependency_overrides", None) or {}
    if dep_overrides:
        override_names = sorted(
            f"{_callable_ident(k)[0]}.{_callable_ident(k)[1]}->{_callable_ident(v)[0]}.{_callable_ident(v)[1]}"
            for k, v in dep_overrides.items()
        )
        violations.append(f"forbidden non-empty app.dependency_overrides: {override_names}")
    app_call = getattr(type(app), "__call__", None)
    if app_call not in (FastAPI.__call__, Starlette.__call__):
        c_id = _callable_ident(app_call)
        violations.append(f"forbidden app.__call__ override: {c_id[0]}.{c_id[1]}")
    router_call = getattr(type(app.router), "__call__", None)
    if router_call not in (APIRouter.__call__, Router.__call__):
        rc_id = _callable_ident(router_call)
        violations.append(f"forbidden app.router.__call__ override: {rc_id[0]}.{rc_id[1]}")
    router_lifespan = getattr(type(app.router), "lifespan", None)
    if "lifespan" in router_dict or router_lifespan is not Router.lifespan:
        rl_fn = router_dict.get("lifespan", router_lifespan)
        rl_id = _callable_ident(getattr(rl_fn, "__func__", rl_fn))
        violations.append(f"forbidden app.router.lifespan override: {rl_id[0]}.{rl_id[1]}")
    if hasattr(APIRouter, "_match_low_priority"):
        router_mlp = getattr(type(app.router), "_match_low_priority", None)
        if "_match_low_priority" in router_dict or router_mlp is not APIRouter._match_low_priority:
            rm_fn = router_dict.get("_match_low_priority", router_mlp)
            rm_id = _callable_ident(getattr(rm_fn, "__func__", rm_fn))
            violations.append(f"forbidden app.router._match_low_priority override: {rm_id[0]}.{rm_id[1]}")
    startup_hooks = list(getattr(app.router, "on_startup", ()) or ())
    if startup_hooks:
        s_names = [f"{_callable_ident(fn)[0]}.{_callable_ident(fn)[1]}" for fn in startup_hooks]
        violations.append(f"forbidden app.router.on_startup handlers: {s_names}")
    shutdown_hooks = list(getattr(app.router, "on_shutdown", ()) or ())
    if shutdown_hooks:
        sh_names = [f"{_callable_ident(fn)[0]}.{_callable_ident(fn)[1]}" for fn in shutdown_hooks]
        violations.append(f"forbidden app.router.on_shutdown handlers: {sh_names}")
    violations.extend(_audit_lifespan_context(getattr(app.router, "lifespan_context", None)))
    for mw in getattr(app, "user_middleware", ()):
        if type(mw) is not StarletteMiddleware:
            mw_id = _callable_ident(type(mw))
            violations.append(
                f"unrecognised route shape: forbidden Middleware subclass {mw_id[0]}.{mw_id[1]}"
            )
            continue
        mw_dict = getattr(mw, "__dict__", None)
        if type(mw_dict) is not dict or not (set(mw_dict.keys()) <= _STOCK_STARLETTE_MIDDLEWARE_FIELDS):
            extra_mw = sorted(set(mw_dict.keys()) - _STOCK_STARLETTE_MIDDLEWARE_FIELDS) if isinstance(mw_dict, dict) else ["<non-dict>"]
            violations.append(
                f"unrecognised route shape: forbidden custom attributes on StarletteMiddleware: {extra_mw}"
            )
        cls = getattr(mw, "cls", None)
        if not any(cls is allowed for allowed in ALLOWED_MIDDLEWARE_CLASSES):
            ident = _callable_ident(cls)
            violations.append(f"forbidden middleware {ident[0]}.{ident[1]}")
    for exc_or_status, handler in (getattr(app, "exception_handlers", {}) or {}).items():
        if not _is_allowed_exception_handler(handler, key=exc_or_status):
            ident = _callable_ident(handler)
            violations.append(
                f"forbidden exception handler for {exc_or_status!r}: {ident[0]}.{ident[1]}"
            )
    violations.extend(_audit_middleware_stack(app))
    router_mw = getattr(app.router, "middleware_stack", None)
    router_mw_fn = getattr(router_mw, "__func__", router_mw)
    router_mw_self = getattr(router_mw, "__self__", None)
    if (
        router_mw != app.router.app
        or router_mw_self is not app.router
        or router_mw_fn not in (APIRouter.app, Router.app)
    ):
        r_id = _callable_ident(router_mw_fn)
        violations.append(
            f"forbidden app.router.middleware_stack replacement: {r_id[0]}.{r_id[1]}"
        )
    default_handler = getattr(app.router, "default", None)
    default_fn = getattr(default_handler, "__func__", default_handler)
    if default_fn is not Router.not_found:
        violations.append(
            f"forbidden app.router.default replacement: "
            f"{getattr(default_fn, '__module__', None)}.{getattr(default_fn, '__qualname__', None)}"
        )
    return violations


def _join_route_prefixes(outer: str, inner: str) -> str:
    if not outer:
        return inner
    if not inner:
        return outer
    return f"{outer.rstrip('/')}/{inner.lstrip('/')}"


def _iter_route_entries(
    routes,
    router_prefix: str = "",
) -> Iterator[tuple[RouteContext, str]]:
    """Yield `(RouteContext, full_enclosing_router_prefix)` in exact Starlette dispatch order."""
    for route in routes:
        if isinstance(route, RouteContext):
            yield route, router_prefix
            continue
        if hasattr(route, "effective_candidates") and hasattr(route, "original_router"):
            include_ctx = getattr(route, "include_context", None)
            if include_ctx is not None:
                # FastAPI's `_IncludedRouter.include_context.prefix` already accumulates all outer
                # `include_router` and `APIRouter(prefix=...)` prefixes up to this router.
                inc_prefix = getattr(include_ctx, "prefix", "") or ""
            else:
                inc_prefix = router_prefix
            own_prefix = getattr(getattr(route, "original_router", None), "prefix", "") or ""
            next_prefix = _join_route_prefixes(inc_prefix, own_prefix)
            for cand in route.effective_candidates():
                if hasattr(cand, "effective_candidates") and hasattr(cand, "original_router"):
                    yield from _iter_route_entries([cand], next_prefix)
                else:
                    yield RouteContext(cand.original_route, cand), next_prefix
            continue
        yield RouteContext(route), router_prefix


def _reconstruct_mount_path(ctx: RouteContext, orig: Mount, router_prefix: str) -> tuple[str, str | None]:
    """Return `(display_path, effective_path_if_different)` preserving parent router prefixes without duplication."""
    starlette_route = getattr(ctx._route_context, "starlette_route", None)
    effective = (
        getattr(starlette_route, "path", None)
        or ctx.path
        or getattr(orig, "path", None)
        or ""
    )
    orig_path = getattr(orig, "path", None) or ""
    if router_prefix:
        full = _join_route_prefixes(router_prefix, orig_path) if orig_path else router_prefix
        if effective and effective != full:
            return full, effective
        return full, None
    return effective, None


def _sample_paths_for_route(path_format: str, param_convertors: dict) -> list[str]:
    """Generate concrete sample paths exercising Starlette convertor matching on an enrolled route."""
    has_str_param = any(
        type(conv).__name__.lower() not in {"intconvertor", "floatconvertor", "uuidconvertor"}
        for conv in (param_convertors or {}).values()
    )
    str_samples = ("fictional-sample", "1", "00000000-0000-0000-0000-000000000000") if has_str_param else ("fictional-sample",)
    paths: list[str] = []
    for str_val in str_samples:
        def _repl(match: re.Match[str], _str_val: str = str_val) -> str:
            name = match.group(1)
            conv = (param_convertors or {}).get(name)
            cname = type(conv).__name__.lower() if conv is not None else ""
            if "int" in cname:
                return "1"
            if "float" in cname:
                return "1.0"
            if "uuid" in cname:
                return "00000000-0000-0000-0000-000000000000"
            return _str_val

        candidate = re.sub(r"\{([^}:]+)(?::[^}]+)?\}", _repl, path_format)
        if candidate not in paths:
            paths.append(candidate)
    return paths


def _check_enrolled_route_shadowing(
    entries: list[tuple[RouteContext, str]],
    enrolled_entries: list[tuple[int, str, str, RouteContext]],
) -> list[str]:
    """Verify every enrolled HTML route resolves to itself and is not shadowed by an earlier route."""
    violations: list[str] = []
    reported: set[tuple[int, int, str, str]] = set()
    for enrolled_idx, method, enrolled_path, enrolled_ctx in enrolled_entries:
        path_format = enrolled_ctx.path_format or enrolled_path
        sample_paths = _sample_paths_for_route(path_format, getattr(enrolled_ctx, "param_convertors", {}) or {})
        for sample_path in sample_paths:
            scope = {
                "type": "http",
                "method": method,
                "path": sample_path,
                "root_path": "",
                "headers": [],
            }
            self_match, _ = enrolled_ctx.matches(scope)
            if self_match != Match.FULL:
                continue
            for earlier_idx in range(enrolled_idx):
                earlier_ctx, _ = entries[earlier_idx]
                earlier_orig = earlier_ctx.original_route
                if _is_fastapi_builtin_route(earlier_ctx, earlier_orig):
                    continue
                if isinstance(earlier_orig, (Host, Mount)):
                    continue
                earlier_match, _ = earlier_ctx.matches(scope)
                if earlier_match == Match.FULL:
                    earlier_path = earlier_ctx.path or getattr(earlier_orig, "path", None)
                    # Exact duplicates are already reported by seen_api_routes; report distinct shadowing routes.
                    if earlier_path == enrolled_path and type(earlier_orig) is APIRoute:
                        continue
                    key = (earlier_idx, enrolled_idx, method, enrolled_path)
                    if key not in reported:
                        reported.add(key)
                        violations.append(
                            f"route {method} {earlier_path} shadows enrolled HTML route "
                            f"{method} {enrolled_path} (matched sample path {sample_path!r})"
                        )
    return violations


def _needs_full_openapi_schema(app: FastAPI, entries: list[tuple[RouteContext, str]]) -> bool:
    """Return True when OpenAPI generation could surface HTML media beyond live route metadata."""
    openapi_fn = getattr(app, "openapi", None)
    is_stock_openapi = (
        openapi_fn is api._openapi
        or (
            inspect.ismethod(openapi_fn)
            and openapi_fn.__self__ is app
            and openapi_fn.__func__ is FastAPI.openapi
        )
    )
    if not is_stock_openapi:
        return True
    default_rc = getattr(app, "default_response_class", None)
    if default_rc is None:
        default_rc = getattr(getattr(app, "router", None), "default_response_class", None)
    if isinstance(default_rc, DefaultPlaceholder):
        default_rc = default_rc.value
    if default_rc is not JSONResponse:
        return True
    if getattr(app, "responses", None) or getattr(getattr(app, "router", None), "responses", None):
        return True
    if getattr(getattr(app, "webhooks", None), "routes", None):
        return True
    for ctx, _ in entries:
        orig = ctx.original_route
        if type(orig) is not APIRoute:
            continue
        for meta_obj in (
            getattr(ctx, "responses", None),
            getattr(orig, "responses", None),
            getattr(ctx, "openapi_extra", None),
            getattr(orig, "openapi_extra", None),
        ):
            if meta_obj and _dict_contains_ref(meta_obj):
                return True
    return False


def _build_fresh_openapi_schema(app: FastAPI) -> dict:
    """Compute a fresh OpenAPI schema on demand (zero cross-call cache)."""
    saved_schema = app.openapi_schema
    app.openapi_schema = None
    try:
        return app.openapi()
    finally:
        app.openapi_schema = saved_schema


def _audit_state_item(
    item: object,
    *,
    body_memo: dict[tuple[int, int], bool],
    ann_memo: dict[tuple[int, bool], bool],
    memos: _CensusMemos,
) -> bool:
    """Fail-closed audit for any value stored in `app.state`, `app.extra`, or mutable FastAPI/APIRouter fields."""
    if (
        item is _DEPTH_CAP_EXCEEDED
        or item is _OPAQUE_HOLDER_FORBIDDEN
        or type(item) in weakref.ProxyTypes
        or isinstance(item, types.ModuleType)
        or _is_forbidden_reflective_object(item)
        or id(item) in _INDIRECTION_FORBIDDEN_CALLABLE_IDS
    ):
        return True
    if _runtime_instance_implies_html(item) or (
        isinstance(item, type) and issubclass(item, (Response, StarletteHTTPException))
    ):
        return True
    if type(item) in _SAFE_STATE_PRIMITIVE_TYPES or type(item) in _SAFE_STATE_CONTAINER_TYPES:
        return False
    if type(item) in (types.SimpleNamespace, argparse.Namespace):
        return False
    if isinstance(item, DependsParam):
        dep_fn = getattr(item, "dependency", None)
        if dep_fn is None:
            return False
        return _audit_state_item(dep_fn, body_memo=body_memo, ann_memo=ann_memo, memos=memos)
    if isinstance(item, functools.partial):
        p_base, p_args, p_kw = _unwrap_runtime_partial(item)
        if _partial_bindings_imply_html(p_args, p_kw) or (
            isinstance(p_base, type) and issubclass(p_base, (Response, StarletteHTTPException))
        ):
            return True
        if _is_dynamic_exec_callable(p_base):
            return True
        if _endpoint_annotation_declares_html(p_base, memo=ann_memo, fail_closed_unresolved=True, memos=memos):
            return True
        s_html, s_err = _inspect_endpoint_body(p_base, require_source=True, memo=body_memo, memos=memos)
        return bool(s_html or s_err)
    if isinstance(item, type):
        if issubclass(item, pydantic.BaseModel) and item is not pydantic.BaseModel:
            for base in item.__mro__:
                if base is object or base is pydantic.BaseModel:
                    continue
                b_html, b_err = _inspect_endpoint_body(base, require_source=True, memo=body_memo, memos=memos)
                if b_html or b_err:
                    return True
            a_html, a_err = _audit_type_annotation(
                item,
                ep_mod=getattr(item, "__module__", None),
                body_memo=body_memo,
                ann_memo=ann_memo,
                memos=memos,
                seen_types=memos.audited_param_types,
            )
            return bool(a_html or a_err)
        s_html, s_err = _inspect_endpoint_body(item, require_source=True, memo=body_memo, memos=memos)
        if s_html or s_err:
            return True
        for base in item.__mro__:
            if base is object:
                continue
            b_html, b_err = _inspect_endpoint_body(base, require_source=True, memo=body_memo, memos=memos)
            if b_html or b_err:
                return True
        return False
    if callable(item):
        if _is_dynamic_exec_callable(item):
            return True
        if _endpoint_annotation_declares_html(item, memo=ann_memo, fail_closed_unresolved=True, memos=memos):
            return True
        s_html, s_err = _inspect_endpoint_body(item, require_source=True, memo=body_memo, memos=memos)
        return bool(s_html or s_err)
    # Fail closed on unknown non-inert stdlib/third-party holders (e.g. `queue.Queue`,
    # `queue.SimpleQueue`, `concurrent.futures.Future`, `weakref.ref`, `ContextVar`).
    if not _is_walkable_object_instance(item):
        return True
    item_cls = type(item)
    c_html, c_err = _inspect_endpoint_body(item_cls, require_source=True, memo=body_memo, memos=memos)
    if c_html or c_err:
        return True
    for base in item_cls.__mro__:
        if base is object:
            continue
        b_html, b_err = _inspect_endpoint_body(base, require_source=True, memo=body_memo, memos=memos)
        if b_html or b_err:
            return True
    return False


def _audit_metadata_value(
    val: object,
    *,
    body_memo: dict[tuple[object, ...], bool],
    ann_memo: dict[tuple[int, bool], bool],
    memos: _CensusMemos,
) -> bool:
    """Return True if a metadata field carries any forbidden/HTML/uninspectable object."""
    if val is None:
        return False
    val_type = type(val)
    if val_type in _SAFE_STATE_PRIMITIVE_TYPES:
        return False
    if val_type in _EXACT_BASIC_SEQ_TYPES:
        if not val or all(type(x) in _SAFE_STATE_PRIMITIVE_TYPES for x in val):
            return False
    elif val_type is dict:
        if val is sys.modules or val is builtins.__dict__:
            return True
        if not val or all(
            type(k) in _SAFE_STATE_PRIMITIVE_TYPES and type(v) in _SAFE_STATE_PRIMITIVE_TYPES
            for k, v in val.items()
        ):
            return False
    val_id = id(val)
    if val_id in memos.clean_meta_values:
        return False
    dirty = any(
        _audit_state_item(item, body_memo=body_memo, ann_memo=ann_memo, memos=memos)
        for item in _iter_referenced_objects(val, memos=memos, skip_inert=True)
    )
    if not dirty:
        memos.clean_meta_values.add(val_id)
        memos._pinned.append(val)
    return dirty


def _audit_generate_unique_id_field(
    val: object,
    *,
    body_memo: dict[tuple[object, ...], bool],
    ann_memo: dict[tuple[int, bool], bool],
    memos: _CensusMemos,
) -> bool:
    """Return True if a `generate_unique_id_function` field is neither stock `fastapi.utils.generate_unique_id` nor clean."""
    if val is None:
        return False
    if type(val) is DefaultPlaceholder:
        val = val.value
    if val is _fastapi_generate_unique_id:
        return False
    return any(
        _audit_state_item(item, body_memo=body_memo, ann_memo=ann_memo, memos=memos)
        for item in _iter_referenced_objects(val)
    )


_FASTAPI_STRUCTURAL_KEYS: frozenset[str] = frozenset({
    "router",
    "webhooks",
    "state",
    "extra",
    "exception_handlers",
    "user_middleware",
    "middleware_stack",
    "dependency_overrides",
    "openapi",
})
_API_ROUTER_STRUCTURAL_KEYS: frozenset[str] = frozenset({
    "routes",
    "default",
    "middleware_stack",
    "lifespan_context",
    "on_startup",
    "on_shutdown",
    "route_class",
    "dependency_overrides_provider",
})
_INCLUDED_ROUTER_STRUCTURAL_KEYS: frozenset[str] = frozenset({
    "_effective_candidates",
    "_effective_low_priority_routes",
    "_effective_routes_lock",
    "include_context",
    "original_router",
})
_INCLUDE_CONTEXT_STRUCTURAL_KEYS: frozenset[str] = frozenset({
    "included_router",
    "dependency_overrides_provider",
})
_API_ROUTE_STRUCTURAL_KEYS: frozenset[str] = frozenset({
    "app",
    "endpoint",
    "dependant",
    "body_field",
    "response_field",
    "response_fields",
    "response_model",
    "response_class",
    "dependency_overrides_provider",
    "param_convertors",
    "original_route",
})
_BUILTIN_ROUTE_STRUCTURAL_KEYS: frozenset[str] = frozenset({
    "app",
    "endpoint",
    "param_convertors",
})
_ASSETS_MOUNT_STRUCTURAL_KEYS: frozenset[str] = frozenset({
    "app",
    "_base_app",
    "routes",
    "param_convertors",
})


def _audit_object_dict_fields(
    obj: object,
    label: str,
    *,
    skip_keys: frozenset[str],
    body_memo: dict[tuple[object, ...], bool],
    ann_memo: dict[tuple[int, bool], bool],
    memos: _CensusMemos,
    allow_default_placeholder_keys: frozenset[str] = frozenset(),
) -> list[str]:
    """Exhaustively audit every non-structural `obj.__dict__` key via `_audit_metadata_value`."""
    violations: list[str] = []
    obj_dict = getattr(obj, "__dict__", None)
    if not isinstance(obj_dict, dict):
        return [f"unrecognised route shape: non-dict {label}.__dict__"]
    for attr_name in sorted(obj_dict.keys()):
        if attr_name in skip_keys:
            continue
        val = obj_dict[attr_name]
        if attr_name == "generate_unique_id_function":
            if _audit_generate_unique_id_field(val, body_memo=body_memo, ann_memo=ann_memo, memos=memos):
                violations.append(
                    f"unrecognised route shape: forbidden or uninspectable object stored in {label}.{attr_name}"
                )
            continue
        if attr_name == "default_response_class":
            unwrapped = val.value if type(val) is DefaultPlaceholder else val
            if unwrapped is JSONResponse:
                continue
            val = unwrapped
        elif attr_name in allow_default_placeholder_keys and type(val) is DefaultPlaceholder:
            val = val.value
        if _audit_metadata_value(val, body_memo=body_memo, ann_memo=ann_memo, memos=memos):
            violations.append(
                f"unrecognised route shape: forbidden or uninspectable object stored in {label}.{attr_name}"
            )
    return violations


def _audit_included_routers(
    routes,
    *,
    body_memo: dict[tuple[int, int], bool],
    ann_memo: dict[tuple[int, bool], bool],
    memos: _CensusMemos,
    seen: set[int] | None = None,
) -> list[str]:
    """Refuse included router subclasses, wrapper overrides, or non-stock `APIRouter` / `include_context` fields."""
    if seen is None:
        seen = set()
    violations: list[str] = []
    for route in routes:
        is_inc = isinstance(route, _IncludedRouter) or (
            hasattr(route, "effective_candidates") and hasattr(route, "original_router")
        )
        if not is_inc:
            continue
        if id(route) in seen:
            continue
        seen.add(id(route))
        if type(route) is not _IncludedRouter:
            inc_id = _callable_ident(type(route))
            violations.append(
                f"unrecognised route shape: forbidden _IncludedRouter subclass {inc_id[0]}.{inc_id[1]}"
            )
        inc_dict = getattr(route, "__dict__", {})
        for attr_name in sorted(inc_dict.keys()):
            if attr_name not in _STOCK_INCLUDED_ROUTER_FIELDS:
                violations.append(
                    f"unrecognised route shape: forbidden included router wrapper .{attr_name} override on {type(route).__name__}"
                )
        violations.extend(
            _audit_object_dict_fields(
                route,
                "_IncludedRouter",
                skip_keys=_INCLUDED_ROUTER_STRUCTURAL_KEYS,
                body_memo=body_memo,
                ann_memo=ann_memo,
                memos=memos,
            )
        )
        orig_router = getattr(route, "original_router", None)
        inc_ctx = getattr(route, "include_context", None)
        if inc_ctx is not None:
            expected_inc_ctx_cls = getattr(_fastapi_routing, "_RouterIncludeContext", None)
            if expected_inc_ctx_cls is not None and type(inc_ctx) is not expected_inc_ctx_cls:
                ic_id = _callable_ident(type(inc_ctx))
                violations.append(
                    f"unrecognised route shape: forbidden _IncludedRouter.include_context subclass {ic_id[0]}.{ic_id[1]}"
                )
            inc_ctx_dict = getattr(inc_ctx, "__dict__", {})
            for attr_name in sorted(inc_ctx_dict.keys()):
                if attr_name not in _STOCK_ROUTER_INCLUDE_CONTEXT_FIELDS:
                    violations.append(
                        f"unrecognised route shape: forbidden _IncludedRouter.include_context.{attr_name} override"
                    )
            if getattr(inc_ctx, "included_router", _MISSING) is not orig_router:
                violations.append("unrecognised route shape: _IncludedRouter.include_context.included_router mismatch")
            ic_prov = getattr(inc_ctx, "dependency_overrides_provider", None)
            if ic_prov is not None and getattr(ic_prov, "dependency_overrides", None):
                violations.append("forbidden non-empty _IncludedRouter.include_context.dependency_overrides_provider")
            violations.extend(
                _audit_object_dict_fields(
                    inc_ctx,
                    "_IncludedRouter.include_context",
                    skip_keys=_INCLUDE_CONTEXT_STRUCTURAL_KEYS,
                    body_memo=body_memo,
                    ann_memo=ann_memo,
                    memos=memos,
                    allow_default_placeholder_keys=frozenset({"strict_content_type"}),
                )
            )
        if type(orig_router) is not APIRouter:
            r_id = _callable_ident(type(orig_router))
            violations.append(f"unrecognised route shape: forbidden included APIRouter subclass: {r_id[0]}.{r_id[1]}")
        else:
            r_dict = getattr(orig_router, "__dict__", {})
            for attr_name in sorted(r_dict.keys()):
                if attr_name not in _STOCK_API_ROUTER_FIELDS:
                    violations.append(
                        f"unrecognised route shape: forbidden included APIRouter.{attr_name} override"
                    )
            if getattr(orig_router, "route_class", None) is not APIRoute:
                rc_id = _callable_ident(getattr(orig_router, "route_class", None))
                violations.append(f"forbidden included APIRouter.route_class: {rc_id[0]}.{rc_id[1]}")
            r_mw = getattr(orig_router, "middleware_stack", None)
            r_mw_fn = getattr(r_mw, "__func__", r_mw)
            r_mw_self = getattr(r_mw, "__self__", None)
            if (
                r_mw != orig_router.app
                or r_mw_self is not orig_router
                or r_mw_fn not in (APIRouter.app, Router.app)
            ):
                rmw_id = _callable_ident(r_mw_fn)
                violations.append(f"forbidden included APIRouter.middleware_stack replacement: {rmw_id[0]}.{rmw_id[1]}")
            r_def = getattr(orig_router, "default", None)
            if getattr(r_def, "__func__", r_def) is not Router.not_found:
                rdef_id = _callable_ident(getattr(r_def, "__func__", r_def))
                violations.append(f"forbidden included APIRouter.default replacement: {rdef_id[0]}.{rdef_id[1]}")
            r_startup = list(getattr(orig_router, "on_startup", ()) or ())
            if r_startup:
                s_names = [f"{_callable_ident(fn)[0]}.{_callable_ident(fn)[1]}" for fn in r_startup]
                violations.append(f"forbidden included APIRouter.on_startup handlers: {s_names}")
            r_shutdown = list(getattr(orig_router, "on_shutdown", ()) or ())
            if r_shutdown:
                sh_names = [f"{_callable_ident(fn)[0]}.{_callable_ident(fn)[1]}" for fn in r_shutdown]
                violations.append(f"forbidden included APIRouter.on_shutdown handlers: {sh_names}")
            r_prov = getattr(orig_router, "dependency_overrides_provider", None)
            if r_prov is not None and getattr(r_prov, "dependency_overrides", None):
                violations.append("forbidden non-empty included APIRouter.dependency_overrides_provider")
            violations.extend(_audit_lifespan_context(getattr(orig_router, "lifespan_context", None)))
            violations.extend(
                _audit_object_dict_fields(
                    orig_router,
                    "included APIRouter",
                    skip_keys=_API_ROUTER_STRUCTURAL_KEYS,
                    body_memo=body_memo,
                    ann_memo=ann_memo,
                    memos=memos,
                    allow_default_placeholder_keys=frozenset({"strict_content_type"}),
                )
            )
        try:
            cands = list(route.effective_candidates())
        except Exception as exc:  # noqa: BLE001
            violations.append(f"unrecognised route shape: uninspectable included router candidates: {type(exc).__name__}: {exc}")
            continue
        violations.extend(
            _audit_included_routers(cands, body_memo=body_memo, ann_memo=ann_memo, memos=memos, seen=seen)
        )
    return violations


def _audit_app_state(
    app: FastAPI,
    *,
    body_memo: dict[tuple[int, int], bool],
    ann_memo: dict[tuple[int, bool], bool],
    memos: _CensusMemos,
) -> list[str]:
    """Fail-closed exhaustive audit of `app.state._state`, `app.extra`, and ALL non-structural `FastAPI`/`APIRouter` fields."""
    violations: list[str] = []
    state_dict = getattr(getattr(app, "state", None), "_state", None)
    if state_dict is not None and type(state_dict) is not dict:
        violations.append(f"unrecognised route shape: non-dict app.state._state ({type(state_dict).__name__})")
        state_dict = None
    extra_dict = getattr(app, "extra", None)
    if extra_dict is not None and type(extra_dict) is not dict:
        violations.append(f"unrecognised route shape: non-dict app.extra ({type(extra_dict).__name__})")
        extra_dict = None
    for container_label, mapping in (("app.state", state_dict), ("app.extra", extra_dict)):
        if not isinstance(mapping, dict) or not mapping:
            continue
        for key, val in mapping.items():
            if (
                type(key) not in _EXACT_INERT_PRIMITIVE_TYPES
                and any(
                    _audit_state_item(item, body_memo=body_memo, ann_memo=ann_memo, memos=memos)
                    for item in _iter_referenced_objects(key)
                )
            ) or any(
                _audit_state_item(item, body_memo=body_memo, ann_memo=ann_memo, memos=memos)
                for item in _iter_referenced_objects(val)
            ):
                violations.append(
                    f"unrecognised route shape: forbidden or uninspectable object stored in {container_label}.{key!r}"
                )
    for mw in getattr(app, "user_middleware", ()):
        if type(mw) is StarletteMiddleware:
            if _audit_metadata_value(getattr(mw, "args", ()), body_memo=body_memo, ann_memo=ann_memo, memos=memos) or (
                _audit_metadata_value(getattr(mw, "kwargs", {}), body_memo=body_memo, ann_memo=ann_memo, memos=memos)
            ):
                violations.append("unrecognised route shape: forbidden or uninspectable object stored in app.user_middleware")
    violations.extend(
        _audit_object_dict_fields(
            app,
            "app",
            skip_keys=_FASTAPI_STRUCTURAL_KEYS,
            body_memo=body_memo,
            ann_memo=ann_memo,
            memos=memos,
        )
    )
    violations.extend(
        _audit_object_dict_fields(
            app.router,
            "app.router",
            skip_keys=_API_ROUTER_STRUCTURAL_KEYS,
            body_memo=body_memo,
            ann_memo=ann_memo,
            memos=memos,
            allow_default_placeholder_keys=frozenset({"strict_content_type"}),
        )
    )
    webhooks = getattr(app, "webhooks", None)
    if type(webhooks) is APIRouter:
        violations.extend(
            _audit_object_dict_fields(
                webhooks,
                "app.webhooks",
                skip_keys=_API_ROUTER_STRUCTURAL_KEYS,
                body_memo=body_memo,
                ann_memo=ann_memo,
                memos=memos,
                allow_default_placeholder_keys=frozenset({"strict_content_type"}),
            )
        )
    return violations


def _iter_dependant_nodes(dependant: object | None) -> Iterator[tuple[object, object]]:
    """Yield every `(sub_dependant, call)` across a FastAPI `Dependant` tree."""
    if dependant is None:
        return
    seen: set[int] = set()
    stack: list[object] = list(getattr(dependant, "dependencies", None) or ())
    while stack:
        sub = stack.pop()
        if id(sub) in seen:
            continue
        seen.add(id(sub))
        call = getattr(sub, "call", None)
        if call is not None:
            yield (sub, call)
        stack.extend(getattr(sub, "dependencies", None) or ())


_DEPENDANT_PARAM_LISTS: tuple[str, ...] = (
    "query_params",
    "header_params",
    "cookie_params",
    "path_params",
    "body_params",
)


def _is_auditable_param_type(cls_obj: type, ep_mod: str | None) -> bool:
    if issubclass(cls_obj, (Response, StarletteHTTPException)):
        return True
    mod = getattr(cls_obj, "__module__", None) or ""
    if mod in {"builtins", "typing", "types", "collections", "collections.abc", "datetime", "decimal", "uuid", "pathlib", "re", "enum", "ipaddress"}:
        return False
    if mod.startswith(("pydantic.", "fastapi.", "starlette.", "annotated_types.")):
        return False
    if _is_same_module_or_first_party_type(cls_obj, ep_mod):
        return True
    if dataclasses.is_dataclass(cls_obj):
        return True
    if isinstance(getattr(cls_obj, "model_fields", None), Mapping):
        return True
    return False


def _audit_annotation_or_value(
    obj: object,
    *,
    ep_mod: str | None,
    body_memo: dict[tuple[object, ...], bool],
    ann_memo: dict[tuple[int, bool], bool],
    memos: _CensusMemos,
    seen_types: dict[int, tuple[bool, str | None]],
    active: set[tuple[object, ...]] | None = None,
) -> tuple[bool, str | None]:
    """Audit a FastAPI parameter default, validator, serializer, or model class for HTML capability."""
    if (
        obj is None
        or obj is ...
        or type(obj) in _EXACT_INERT_PRIMITIVE_TYPES
        or type(obj) is _PYDANTIC_UNDEFINED_TYPE
    ):
        return (False, None)
    av_key = (id(obj), ep_mod)
    if not active:
        cached_av = memos.audited_ann_values.get(av_key)
        if cached_av is not None:
            return cached_av
    res: tuple[bool, str | None] = (False, None)
    for item in _iter_referenced_objects(obj, fn_module=ep_mod, memos=memos, skip_inert=True):
        item_type = type(item)
        if item_type in _EXACT_INERT_PRIMITIVE_TYPES or item_type in _EXACT_BASIC_SEQ_TYPES:
            continue
        if item_type is dict:
            if item is sys.modules or item is builtins.__dict__:
                res = (True, None)
                break
            continue
        if (
            item is _DEPTH_CAP_EXCEEDED
            or item is _OPAQUE_HOLDER_FORBIDDEN
            or item_type in weakref.ProxyTypes
            or isinstance(item, types.ModuleType)
            or _is_forbidden_reflective_object(item, memos=memos)
            or id(item) in _INDIRECTION_FORBIDDEN_CALLABLE_IDS
        ):
            res = (True, None)
            break
        if _runtime_instance_implies_html(item):
            res = (True, None)
            break
        if isinstance(item, type):
            if issubclass(item, (Response, StarletteHTTPException)):
                res = (True, None)
                break
            if _is_auditable_param_type(item, ep_mod):
                cached_t = seen_types.get(id(item))
                if cached_t is None:
                    cached_t = _inspect_endpoint_body(
                        item, visited=active, require_source=True, memo=body_memo, memos=memos,
                    )
                    if not active:
                        seen_types[id(item)] = cached_t
                if cached_t[0] or cached_t[1]:
                    res = cached_t
                    break
            continue
        if isinstance(item, functools.partial):
            p_base, p_args, p_kw = _unwrap_runtime_partial(item)
            if _partial_bindings_imply_html(p_args, p_kw) or (
                isinstance(p_base, type) and issubclass(p_base, (Response, StarletteHTTPException))
            ):
                res = (True, None)
                break
            if _is_dynamic_exec_callable(p_base, memos=memos):
                res = (True, None)
                break
            if _endpoint_annotation_declares_html(p_base, memo=ann_memo, fail_closed_unresolved=True, memos=memos):
                res = (True, None)
                break
            p_html, p_err = _inspect_endpoint_body(
                p_base, visited=active, require_source=True, memo=body_memo, memos=memos,
            )
            if p_html or p_err:
                res = (p_html, p_err)
                break
            continue
        if callable(item) and not inspect.isbuiltin(item):
            if _is_dynamic_exec_callable(item, memos=memos):
                res = (True, None)
                break
            if _endpoint_annotation_declares_html(item, memo=ann_memo, fail_closed_unresolved=True, memos=memos):
                res = (True, None)
                break
            c_html, c_err = _inspect_endpoint_body(
                item, visited=active, require_source=True, memo=body_memo, memos=memos,
            )
            if c_html or c_err:
                res = (c_html, c_err)
                break
            continue
        if not callable(item) and _is_auditable_param_type(item_type, ep_mod):
            cached_it = seen_types.get(id(item_type))
            if cached_it is None:
                cached_it = _inspect_endpoint_body(
                    item_type, visited=active, require_source=True, memo=body_memo, memos=memos,
                )
                if not active:
                    seen_types[id(item_type)] = cached_it
            if cached_it[0] or cached_it[1]:
                res = cached_it
                break
    if not active:
        memos.audited_ann_values[av_key] = res
        memos._pinned.append(obj)
    return res


def _audit_type_annotation(
    ann: object,
    *,
    ep_mod: str | None,
    body_memo: dict[tuple[object, ...], bool],
    ann_memo: dict[tuple[int, bool], bool],
    memos: _CensusMemos,
    seen_types: dict[int, tuple[bool, str | None]],
    active: set[tuple[object, ...]] | None = None,
) -> tuple[bool, str | None]:
    """Recursively audit a FastAPI parameter / `response_model` type annotation."""
    if ann is None or ann is inspect.Parameter.empty or ann is typing.Any:
        return (False, None)
    ann_type = type(ann)
    if ann_type is type and (ann in _SAFE_BUILTIN_SCALAR_TYPES or ann in _SAFE_STDLIB_ANN_TYPES):
        return (False, None)
    if ann_type is types.UnionType and all(
        type(u) is type and (u in _SAFE_BUILTIN_SCALAR_TYPES or u in _SAFE_STDLIB_ANN_TYPES) for u in ann.__args__
    ):
        return (False, None)
    if ann_type is str:
        ta_key: tuple[object, ...] = ("str", ann, ep_mod)
    else:
        ta_key = (id(ann), ep_mod)
    if not active:
        cached_ta = memos.audited_type_anns.get(ta_key)
        if cached_ta is not None:
            return cached_ta
    mod_obj = sys.modules.get(ep_mod or "")
    mod_env = vars(mod_obj) if mod_obj is not None else None
    first_err: str | None = None
    res: tuple[bool, str | None] | None = None
    for kind, item in _iter_annotation_items(ann, env=mod_env, memos=memos):
        if kind == "type":
            if isinstance(item, type):
                if issubclass(item, (Response, StarletteHTTPException)):
                    res = (True, None)
                    break
                if _is_auditable_param_type(item, ep_mod):
                    cached_t = seen_types.get(id(item))
                    if cached_t is None:
                        cached_t = _inspect_endpoint_body(
                            item, visited=active, require_source=True, memo=body_memo, memos=memos,
                        )
                        if not active:
                            seen_types[id(item)] = cached_t
                    t_html, t_err = cached_t
                    if t_html:
                        res = (True, None)
                        break
                    if t_err is not None and first_err is None:
                        first_err = t_err
        elif kind == "meta":
            if _runtime_instance_implies_html(item):
                res = (True, None)
                break
            if not inspect.isbuiltin(item):
                m_html, m_err = _audit_annotation_or_value(
                    item,
                    ep_mod=ep_mod,
                    body_memo=body_memo,
                    ann_memo=ann_memo,
                    memos=memos,
                    seen_types=seen_types,
                    active=active,
                )
                if m_html:
                    res = (True, None)
                    break
                if m_err is not None and first_err is None:
                    first_err = m_err
        else:
            o_html, o_err = _audit_annotation_or_value(
                item,
                ep_mod=ep_mod,
                body_memo=body_memo,
                ann_memo=ann_memo,
                memos=memos,
                seen_types=seen_types,
                active=active,
            )
            if o_html:
                res = (True, None)
                break
            if o_err is not None and first_err is None:
                first_err = o_err
    if res is None:
        res = (False, first_err)
    if not active:
        memos.audited_type_anns[ta_key] = res
        memos._pinned.append(ann)
    return res


def _audit_dependant_params(
    dep_node: object | None,
    *,
    ep_mod: str | None,
    body_memo: dict[tuple[int, int], bool],
    ann_memo: dict[tuple[int, bool], bool],
    memos: _CensusMemos,
) -> tuple[bool, str | None]:
    """Audit all FastAPI `Dependant` parameter lists (`query`/`header`/`cookie`/`path`/`body`)."""
    if dep_node is None:
        return (False, None)
    seen_types = memos.audited_param_types
    first_err: str | None = None
    dep_call = getattr(dep_node, "call", None)
    dep_call_anns = _raw_annotations(dep_call, memos=memos) if dep_call is not None else {}
    dep_call_mod = (getattr(dep_call, "__module__", None) if dep_call is not None else None) or ep_mod
    for list_name in _DEPENDANT_PARAM_LISTS:
        for mf in getattr(dep_node, list_name, None) or ():
            field_info = getattr(mf, "field_info", None)
            for candidate in (
                getattr(mf, "default", None),
                getattr(field_info, "default", None),
                getattr(field_info, "default_factory", None),
                getattr(field_info, "discriminator", None),
            ):
                if candidate is None or candidate is ... or type(candidate).__name__ == "PydanticUndefinedType":
                    continue
                v_html, v_err = _audit_annotation_or_value(
                    candidate, ep_mod=ep_mod, body_memo=body_memo, ann_memo=ann_memo, memos=memos, seen_types=seen_types,
                )
                if v_html:
                    return (True, None)
                if v_err is not None and first_err is None:
                    first_err = v_err
            for meta_item in getattr(field_info, "metadata", None) or ():
                if meta_item is None:
                    continue
                if _runtime_instance_implies_html(meta_item):
                    return (True, None)
                for m_sub in (
                    getattr(meta_item, "func", None),
                    getattr(meta_item, "default_factory", None),
                    getattr(meta_item, "default", None),
                    meta_item,
                ):
                    if m_sub is None or m_sub is ... or type(m_sub).__name__ == "PydanticUndefinedType":
                        continue
                    m_html, m_err = _audit_annotation_or_value(
                        m_sub, ep_mod=ep_mod, body_memo=body_memo, ann_memo=ann_memo, memos=memos, seen_types=seen_types,
                    )
                    if m_html:
                        return (True, None)
                    if m_err is not None and first_err is None:
                        first_err = m_err
            fi_attrs = getattr(field_info, "_attributes_set", None)
            raw_fi_ann = fi_attrs.get("annotation") if isinstance(fi_attrs, Mapping) else None
            ta_type = getattr(getattr(mf, "_type_adapter", None), "_type", None)
            raw_param_ann = dep_call_anns.get(getattr(mf, "name", None))
            seen_field_anns: set[tuple[int, str | None]] = set()
            for ann_cand, cand_mod in (
                (getattr(field_info, "annotation", None), ep_mod),
                (raw_fi_ann, ep_mod),
                (ta_type, ep_mod),
                (raw_param_ann, dep_call_mod),
                (getattr(mf, "type_", None), ep_mod),
            ):
                if ann_cand is None or ann_cand is inspect.Parameter.empty:
                    continue
                fa_key = (id(ann_cand), cand_mod)
                if fa_key in seen_field_anns:
                    continue
                seen_field_anns.add(fa_key)
                a_html, a_err = _audit_type_annotation(
                    ann_cand, ep_mod=cand_mod, body_memo=body_memo, ann_memo=ann_memo, memos=memos, seen_types=seen_types,
                )
                if a_html:
                    return (True, None)
                if a_err is not None and first_err is None:
                    first_err = a_err
    return (False, first_err)


_DEPENDANT_NON_STRUCTURAL_SLOTS: tuple[str, ...] = (
    "name",
    "request_param_name",
    "websocket_param_name",
    "http_connection_param_name",
    "response_param_name",
    "background_tasks_param_name",
    "security_scopes_param_name",
    "own_oauth_scopes",
    "parent_oauth_scopes",
    "use_cache",
    "path",
    "scope",
)


def _audit_model_field(
    mf: object,
    label: str,
    *,
    body_memo: dict[tuple[object, ...], bool],
    ann_memo: dict[tuple[int, bool], bool],
    memos: _CensusMemos,
) -> list[str]:
    """Require exact `FastAPIModelField` with stock `__dict__` and unmodified `TypeAdapter`."""
    violations: list[str] = []
    if type(mf) is not FastAPIModelField:
        violations.append(f"unrecognised route shape: forbidden {label} ({type(mf).__module__}.{type(mf).__qualname__})")
        return violations
    mf_dict = getattr(mf, "__dict__", None)
    if type(mf_dict) is not dict or not (set(mf_dict.keys()) <= _STOCK_MODEL_FIELD_FIELDS):
        extra = sorted(set(mf_dict.keys()) - _STOCK_MODEL_FIELD_FIELDS) if isinstance(mf_dict, dict) else ["<non-dict>"]
        violations.append(f"unrecognised route shape: unexpected custom attributes on {label}: {extra}")
        return violations
    for attr_name in ("name", "mode"):
        val = mf_dict.get(attr_name)
        if type(val) not in _EXACT_INERT_PRIMITIVE_TYPES:
            violations.append(f"unrecognised route shape: non-inert {label}.{attr_name}")
    cfg = mf_dict.get("config")
    if cfg is not None and _audit_metadata_value(cfg, body_memo=body_memo, ann_memo=ann_memo, memos=memos):
        violations.append(f"unrecognised route shape: forbidden {label}.config")
    ta = mf_dict.get("_type_adapter")
    if ta is not None:
        ta_dict = getattr(ta, "__dict__", None)
        if type(ta) is not _PYDANTIC_TYPE_ADAPTER_TYPE or type(ta_dict) is not dict or not (set(ta_dict.keys()) <= _STOCK_TYPE_ADAPTER_FIELDS):
            violations.append(f"unrecognised route shape: forbidden {label}._type_adapter override")
    return violations


def _audit_dependant_structure(
    dep_node: object | None,
    label: str,
    *,
    body_memo: dict[tuple[object, ...], bool],
    ann_memo: dict[tuple[int, bool], bool],
    memos: _CensusMemos,
    seen: set[int] | None = None,
) -> list[str]:
    """Require exact slotted `FastAPIDependant` across the tree with inert slots and exact `ModelField` entries."""
    if dep_node is None:
        return []
    if seen is None:
        seen = set()
    if id(dep_node) in seen:
        return []
    seen.add(id(dep_node))
    violations: list[str] = []
    if type(dep_node) is not FastAPIDependant:
        violations.append(
            f"unrecognised route shape: forbidden {label} ({type(dep_node).__module__}.{type(dep_node).__qualname__})"
        )
        return violations
    if hasattr(dep_node, "__dict__"):
        violations.append(f"unrecognised route shape: unexpected __dict__ on {label}")
    for slot_name in _DEPENDANT_NON_STRUCTURAL_SLOTS:
        sval = getattr(dep_node, slot_name, None)
        if sval is not None and _audit_metadata_value(sval, body_memo=body_memo, ann_memo=ann_memo, memos=memos):
            violations.append(f"unrecognised route shape: forbidden value in {label}.{slot_name}")
    for list_name in _DEPENDANT_PARAM_LISTS:
        plist = getattr(dep_node, list_name, None)
        if plist is None:
            continue
        if type(plist) is not list:
            violations.append(f"unrecognised route shape: non-list {label}.{list_name}")
            continue
        for mf in plist:
            violations.extend(
                _audit_model_field(mf, f"{label}.{list_name}", body_memo=body_memo, ann_memo=ann_memo, memos=memos)
            )
    sub_deps = getattr(dep_node, "dependencies", None)
    if sub_deps is not None:
        if type(sub_deps) is not list:
            violations.append(f"unrecognised route shape: non-list {label}.dependencies")
        else:
            for sub in sub_deps:
                violations.extend(
                    _audit_dependant_structure(
                        sub, f"{label}.dependency", body_memo=body_memo, ann_memo=ann_memo, memos=memos, seen=seen
                    )
                )
    return violations


def _audit_api_route_dispatch(
    orig: APIRoute,
    path: str,
    *,
    route_context: object | None = None,
) -> str | None:
    """Reject non-stock `APIRoute` instance overrides (`matches`, `handle`, `get_route_handler`, `app`, etc.) or `_EffectiveRouteContext` drift."""
    for attr_name in sorted(orig.__dict__.keys()):
        if attr_name not in _STOCK_API_ROUTE_FIELDS:
            return f"unrecognised route shape: forbidden APIRoute.{attr_name} override on {path}"
    if getattr(orig.handle, "__func__", None) is not APIRoute.handle:
        return f"forbidden APIRoute.handle override on {path}"
    if getattr(orig.matches, "__func__", None) is not APIRoute.matches:
        return f"forbidden APIRoute.matches override on {path}"
    if getattr(orig.get_route_handler, "__func__", None) is not APIRoute.get_route_handler:
        return f"forbidden APIRoute.get_route_handler override on {path}"
    for conv_src_label, conv_src in (
        ("APIRoute.param_convertors", getattr(orig, "param_convertors", _MISSING)),
        *(
            (("included route_context.param_convertors", getattr(route_context, "param_convertors", _MISSING)),)
            if route_context is not None
            else ()
        ),
    ):
        if conv_src is _MISSING or not isinstance(conv_src, dict):
            return f"unrecognised route shape: non-dict {conv_src_label} on {path}"
        for p_name, conv in conv_src.items():
            if type(conv) not in _ALLOWED_STOCK_CONVERTOR_TYPES or bool(getattr(conv, "__dict__", None)):
                c_id = _callable_ident(type(conv))
                return (
                    f"unrecognised route shape: forbidden path convertor {c_id[0]}.{c_id[1]} "
                    f"for param {p_name!r} in {conv_src_label} on {path}"
                )
    if route_context is not None:
        if type(route_context) is not _EffectiveRouteContext:
            rc_t = _callable_ident(type(route_context))
            return f"unrecognised route shape: forbidden route_context subclass {rc_t[0]}.{rc_t[1]} on {path}"
        rc_dict = getattr(route_context, "__dict__", {})
        for attr_name in sorted(rc_dict.keys()):
            if attr_name not in _STOCK_EFFECTIVE_ROUTE_CONTEXT_FIELDS:
                return f"unrecognised route shape: forbidden included route_context.{attr_name} override on {path}"
        rc_ep = getattr(route_context, "endpoint", _MISSING)
        if rc_ep is not _MISSING and rc_ep is not orig.endpoint:
            return f"forbidden included route_context.endpoint mismatch on {path}"
        rc_dep = getattr(route_context, "dependant", _MISSING)
        if rc_dep is not _MISSING and getattr(rc_dep, "call", _MISSING) is not orig.endpoint:
            return f"forbidden included route_context.dependant.call mismatch on {path}"
        rc_prov = getattr(route_context, "dependency_overrides_provider", None)
        if rc_prov is not None and getattr(rc_prov, "dependency_overrides", None):
            return f"forbidden non-empty included route_context.dependency_overrides_provider on {path}"
        rc_rc = getattr(route_context, "response_class", _MISSING)
        if rc_rc is not _MISSING:
            unwrapped_rc = rc_rc.value if isinstance(rc_rc, DefaultPlaceholder) else rc_rc
            if (
                isinstance(unwrapped_rc, type)
                and issubclass(unwrapped_rc, Response)
                and unwrapped_rc not in (_ALLOWED_BUILTIN_RESPONSE_CLASSES | {HTMLResponse, PlainTextResponse})
            ):
                return f"forbidden included route_context.response_class {unwrapped_rc!r} on {path}"
    app_fn = getattr(orig, "app", None)
    if (
        _STOCK_REQUEST_RESPONSE_CODE is None
        or getattr(app_fn, "__code__", None) is not _STOCK_REQUEST_RESPONSE_CODE
        or getattr(app_fn, "__globals__", None) not in (_fastapi_routing.__dict__, _starlette_routing.__dict__)
        or getattr(app_fn, "__dict__", None) != {}
    ):
        return f"forbidden APIRoute.app override on {path} (app={_callable_ident(app_fn)!r})"
    code = getattr(app_fn, "__code__", None)
    closure = getattr(app_fn, "__closure__", None)
    inner_fn = None
    if code is not None and closure is not None:
        for var_name, cell in zip(code.co_freevars, closure):
            if var_name in {"f", "func"}:
                try:
                    inner_fn = cell.cell_contents
                except ValueError:
                    inner_fn = None
                break
    if (
        _STOCK_GET_REQUEST_HANDLER_CODE is None
        or getattr(inner_fn, "__code__", None) is not _STOCK_GET_REQUEST_HANDLER_CODE
        or getattr(inner_fn, "__globals__", None) is not _fastapi_routing.__dict__
        or getattr(inner_fn, "__dict__", None) != {}
    ):
        return f"forbidden APIRoute.app handler override on {path} (handler={_callable_ident(inner_fn)!r})"
    inner_code = getattr(inner_fn, "__code__", None)
    inner_closure = getattr(inner_fn, "__closure__", None)
    closure_map: dict[str, object] = {}
    if inner_code is not None and inner_closure is not None:
        for var_name, cell in zip(inner_code.co_freevars, inner_closure):
            try:
                closure_map[var_name] = cell.cell_contents
            except ValueError:
                closure_map[var_name] = _MISSING
    bound_dep = closure_map.get("dependant", _MISSING)
    if bound_dep is not orig.dependant:
        return f"forbidden APIRoute.app dependant mismatch on {path}"
    if getattr(orig.dependant, "call", _MISSING) is not orig.endpoint:
        return f"forbidden APIRoute.dependant.call mismatch on {path}"
    if "response_field" in closure_map and closure_map["response_field"] is not getattr(orig, "response_field", _MISSING):
        return f"forbidden APIRoute.app response_field mismatch on {path}"
    if "body_field" in closure_map and closure_map["body_field"] is not getattr(orig, "body_field", _MISSING):
        return f"forbidden APIRoute.app body_field mismatch on {path}"
    if (
        "stream_item_field" in closure_map
        and hasattr(orig, "stream_item_field")
        and closure_map["stream_item_field"] is not orig.stream_item_field
    ):
        return f"forbidden APIRoute.app stream_item_field mismatch on {path}"
    orig_rc = getattr(orig, "response_class", None)
    if isinstance(orig_rc, DefaultPlaceholder):
        orig_rc = orig_rc.value
    bound_rc = closure_map.get("actual_response_class", _MISSING)
    if isinstance(bound_rc, DefaultPlaceholder):
        bound_rc = bound_rc.value
    if bound_rc is not orig_rc:
        return (
            f"forbidden APIRoute.app response_class mismatch on {path} "
            f"(closure={bound_rc!r}, route={orig_rc!r})"
        )
    if "response_class" in closure_map:
        bound_raw_rc = closure_map["response_class"]
        if isinstance(bound_raw_rc, DefaultPlaceholder):
            bound_raw_rc = bound_raw_rc.value
        if bound_raw_rc is not orig_rc:
            return (
                f"forbidden APIRoute.app raw response_class mismatch on {path} "
                f"(closure={bound_raw_rc!r}, route={orig_rc!r})"
            )
    bound_provider = closure_map.get("dependency_overrides_provider", _MISSING)
    if bound_provider is not orig.dependency_overrides_provider:
        return f"forbidden APIRoute.app dependency_overrides_provider mismatch on {path}"
    if bound_provider is not None and getattr(bound_provider, "dependency_overrides", None):
        return f"forbidden non-empty closure dependency_overrides_provider on {path}"
    return None


def html_route_inventory(app: FastAPI) -> tuple[set[tuple[str, str]], list[str]]:
    """Return `(observed_html_routes, violations)` for `app`, failing closed on unknown shapes."""
    observed_html: set[tuple[str, str]] = set()
    seen_api_routes: set[tuple[str, str]] = set()
    enrolled_entries: list[tuple[int, str, str, RouteContext]] = []
    violations: list[str] = []
    memos = _CensusMemos()
    body_memo = memos.body_memo
    ann_memo = memos.ann_memo
    assets_mounts = 0
    spa_routes = 0

    violations.extend(_audit_non_route_seams(app))
    violations.extend(_audit_included_routers(app.routes, body_memo=body_memo, ann_memo=ann_memo, memos=memos))
    violations.extend(_audit_app_state(app, body_memo=body_memo, ann_memo=ann_memo, memos=memos))

    for low_pri in _collect_low_priority_routes(app):
        violations.append(
            f"forbidden low-priority/frontend route {_low_priority_label(low_pri)} — "
            "app.frontend/router.frontend mounts are refused"
        )

    entries = list(_iter_route_entries(app.routes))
    schema = _build_fresh_openapi_schema(app) if _needs_full_openapi_schema(app, entries) else {}
    for entry_idx, (ctx, router_prefix) in enumerate(entries):
        orig = ctx.original_route
        if _is_fastapi_builtin_route(ctx, orig):
            if getattr(orig, "param_convertors", None) != {}:
                violations.append(f"unrecognised route shape: unexpected param_convertors on builtin Route({ctx.path})")
            orig_app = getattr(orig, "app", None)
            orig_ep = getattr(orig, "endpoint", None)
            if (
                _STOCK_BUILTIN_ROUTE_APP_CODE is None
                or getattr(orig_app, "__code__", None) is not _STOCK_BUILTIN_ROUTE_APP_CODE
                or getattr(orig_app, "__globals__", None) is not _starlette_routing.__dict__
                or getattr(orig_app, "__dict__", None) != {}
                or getattr(orig_ep, "__dict__", None) != {}
            ):
                violations.append(f"forbidden builtin Route({ctx.path}).app override")
            else:
                b_code = orig_app.__code__
                b_closure = getattr(orig_app, "__closure__", None) or ()
                bound_func: object = _MISSING
                for var_name, cell in zip(b_code.co_freevars, b_closure):
                    if var_name in {"f", "func"}:
                        try:
                            bound_func = cell.cell_contents
                        except ValueError:
                            bound_func = _MISSING
                        break
                if bound_func is not orig_ep:
                    violations.append(f"forbidden builtin Route({ctx.path}).app closure mismatch")
                ep_code = getattr(orig_ep, "__code__", None)
                ep_closure = getattr(orig_ep, "__closure__", None) or ()
                if ep_code is not None and ep_closure:
                    for var_name, cell in zip(ep_code.co_freevars, ep_closure):
                        if var_name == "self":
                            try:
                                ep_self = cell.cell_contents
                            except ValueError:
                                ep_self = _MISSING
                            if type(ep_self) is not FastAPI:
                                violations.append(f"forbidden builtin Route({ctx.path}).endpoint closure mismatch")
            violations.extend(
                _audit_object_dict_fields(
                    orig,
                    f"builtin Route({ctx.path})",
                    skip_keys=_BUILTIN_ROUTE_STRUCTURAL_KEYS,
                    body_memo=body_memo,
                    ann_memo=ann_memo,
                    memos=memos,
                )
            )
            continue

        if isinstance(orig, Host):
            violations.append(
                f"forbidden Host route {getattr(orig, 'host', None)!r} — host-dispatched mounts are refused"
            )
            continue

        if isinstance(orig, Mount):
            if _is_allowed_assets_mount(ctx, orig):
                assets_mounts += 1
                if assets_mounts > 1:
                    violations.append(f"duplicate console-assets Mount at {ctx.path!r}")
                if getattr(orig, "_base_app", orig.app) is not orig.app:
                    violations.append(f"unrecognised route shape: Mount({ctx.path})._base_app mismatch")
                violations.extend(
                    _audit_object_dict_fields(
                        orig,
                        f"Mount({ctx.path})",
                        skip_keys=_ASSETS_MOUNT_STRUCTURAL_KEYS,
                        body_memo=body_memo,
                        ann_memo=ann_memo,
                        memos=memos,
                    )
                )
                for asset_dir in getattr(orig.app, "all_directories", None) or ():
                    dir_path = pathlib.Path(asset_dir)
                    if dir_path.is_dir():
                        seen_asset_dirs: set[str] = set()
                        for walk_root, dir_names, file_names in os.walk(dir_path, followlinks=True):
                            real_root = os.path.realpath(walk_root)
                            if real_root in seen_asset_dirs:
                                dir_names[:] = []
                                continue
                            seen_asset_dirs.add(real_root)
                            dir_names.sort()
                            for fname in sorted(file_names):
                                asset_file = pathlib.Path(walk_root) / fname
                                guessed_ct, _ = mimetypes.guess_type(asset_file.name)
                                if asset_file.is_file() and (
                                    asset_file.suffix.lower() in {".html", ".htm", ".xhtml", ".xht", ".shtml"}
                                    or is_html(guessed_ct)
                                ):
                                    rel_asset = asset_file.relative_to(dir_path).as_posix()
                                    violations.append(
                                        f"forbidden HTML file inside console-assets Mount {ctx.path!r}: {rel_asset}"
                                    )
                                elif asset_file.is_file() and (
                                    asset_file.suffix.lower() in _XML_ASSET_SUFFIXES
                                    or _is_xml_media(guessed_ct)
                                ):
                                    try:
                                        raw_asset = asset_file.read_bytes()
                                    except OSError:
                                        raw_asset = None
                                    if raw_asset is None or _xml_body_may_contain_xhtml(raw_asset, media_type=guessed_ct):
                                        rel_asset = asset_file.relative_to(dir_path).as_posix()
                                        violations.append(
                                            f"forbidden XHTML/unsafe XML file inside console-assets Mount {ctx.path!r}: {rel_asset}"
                                        )
            else:
                mount_path, effective_path = _reconstruct_mount_path(ctx, orig, router_prefix)
                eff_note = f", effective={effective_path!r}" if effective_path is not None else ""
                violations.append(
                    f"forbidden Mount at {mount_path!r} "
                    f"(name={getattr(orig, 'name', None)!r}, app={type(getattr(orig, 'app', None)).__name__}, "
                    f"html={getattr(getattr(orig, 'app', None), 'html', None)!r}, "
                    f"top_level={ctx._route_context is None}{eff_note})"
                )
            continue

        if type(orig) is APIRoute:
            path = ctx.path
            methods = {m for m in (ctx.methods or ()) if m != "HEAD"}
            if not path or not methods:
                violations.append(f"malformed APIRoute path={path!r} methods={methods!r}")
                continue
            dispatch_err = _audit_api_route_dispatch(orig, path, route_context=ctx._route_context)
            if dispatch_err is not None:
                violations.append(dispatch_err)
            route_meta_targets: list[tuple[str, object]] = [(f"APIRoute({path})", orig)]
            if ctx._route_context is not None:
                route_meta_targets.append((f"included route_context({path})", ctx._route_context))
            for meta_owner_label, meta_owner in route_meta_targets:
                violations.extend(
                    _audit_object_dict_fields(
                        meta_owner,
                        meta_owner_label,
                        skip_keys=_API_ROUTE_STRUCTURAL_KEYS,
                        body_memo=body_memo,
                        ann_memo=ann_memo,
                        memos=memos,
                        allow_default_placeholder_keys=frozenset({"strict_content_type"}),
                    )
                )
                bf = getattr(meta_owner, "body_field", None)
                if bf is not None:
                    violations.extend(
                        _audit_model_field(
                            bf, f"{meta_owner_label}.body_field", body_memo=body_memo, ann_memo=ann_memo, memos=memos
                        )
                    )
                rf = getattr(meta_owner, "response_field", None)
                if rf is not None:
                    violations.extend(
                        _audit_model_field(
                            rf, f"{meta_owner_label}.response_field", body_memo=body_memo, ann_memo=ann_memo, memos=memos
                        )
                    )
                dep_obj = getattr(meta_owner, "dependant", None)
                if dep_obj is not None:
                    violations.extend(
                        _audit_dependant_structure(
                            dep_obj, f"{meta_owner_label}.dependant", body_memo=body_memo, ann_memo=ann_memo, memos=memos
                        )
                    )
                rfs = getattr(meta_owner, "response_fields", None)
                if rfs is not None:
                    if type(rfs) is not dict:
                        violations.append(
                            f"unrecognised route shape: non-dict {meta_owner_label}.response_fields ({type(rfs).__name__})"
                        )
                    else:
                        for rf_key, rf_val in rfs.items():
                            if type(rf_key) not in _EXACT_INERT_PRIMITIVE_TYPES and _audit_metadata_value(
                                rf_key, body_memo=body_memo, ann_memo=ann_memo, memos=memos
                            ):
                                violations.append(
                                    f"unrecognised route shape: forbidden key in {meta_owner_label}.response_fields"
                                )
                            if type(rf_val) is not FastAPIModelField:
                                violations.append(
                                    f"unrecognised route shape: forbidden value in {meta_owner_label}.response_fields"
                                )
                            else:
                                violations.extend(
                                    _audit_model_field(
                                        rf_val,
                                        f"{meta_owner_label}.response_fields[{rf_key!r}]",
                                        body_memo=body_memo,
                                        ann_memo=ann_memo,
                                        memos=memos,
                                    )
                                )
                                rf_ann = getattr(getattr(rf_val, "field_info", None), "annotation", None)
                                rf_html, rf_err = _audit_type_annotation(
                                    rf_ann,
                                    ep_mod=getattr(orig.endpoint, "__module__", None),
                                    body_memo=body_memo,
                                    ann_memo=ann_memo,
                                    memos=memos,
                                    seen_types=memos.audited_param_types,
                                )
                                if rf_html or rf_err is not None:
                                    violations.append(
                                        f"unrecognised route shape: forbidden annotation in {meta_owner_label}.response_fields"
                                    )
            if _is_allowed_spa_catchall(app, ctx, orig, methods, path):
                spa_routes += 1
                if spa_routes > 1:
                    violations.append(f"duplicate SPA catch-all route at {path!r}")
                continue
            live_html = (
                _live_declares_html(ctx, schema, orig)
                or _endpoint_annotation_declares_html(
                    orig.endpoint, memo=ann_memo, fail_closed_unresolved=True, memos=memos,
                )
            )
            inspect_err: str | None = None
            if not live_html:
                ep_dependant = getattr(ctx, "dependant", None) or getattr(orig, "dependant", None)
                ep_mod = getattr(orig.endpoint, "__module__", None)
                body_html, inspect_err = _inspect_endpoint_body(
                    orig.endpoint, require_source=True, memo=body_memo, memos=memos, dependant=ep_dependant,
                )
                dep_html = False
                if not body_html:
                    param_seen: set[int] = set()
                    for dep_root in (getattr(ctx, "dependant", None), getattr(orig, "dependant", None)):
                        if dep_root is not None and id(dep_root) not in param_seen:
                            param_seen.add(id(dep_root))
                            p_html, p_err = _audit_dependant_params(
                                dep_root, ep_mod=ep_mod, body_memo=body_memo, ann_memo=ann_memo, memos=memos,
                            )
                            if p_html:
                                dep_html = True
                                break
                            if p_err is not None and inspect_err is None:
                                inspect_err = f"parameter on {path}: {p_err}"
                    if not dep_html:
                        for rm_cand in (getattr(ctx, "response_model", None), getattr(orig, "response_model", None)):
                            if rm_cand is not None:
                                rm_html, rm_err = _audit_type_annotation(
                                    rm_cand, ep_mod=ep_mod, body_memo=body_memo, ann_memo=ann_memo, memos=memos, seen_types=memos.audited_param_types,
                                )
                                if rm_html:
                                    dep_html = True
                                    break
                                if rm_err is not None and inspect_err is None:
                                    inspect_err = f"response_model on {path}: {rm_err}"
                if not body_html and not dep_html:
                    dep_seen: set[tuple[int, int]] = set()
                    for dep_root in (getattr(ctx, "dependant", None), getattr(orig, "dependant", None)):
                        for sub_dep, dep_call in _iter_dependant_nodes(dep_root):
                            d_key = (id(dep_call), id(sub_dep))
                            if d_key in dep_seen:
                                continue
                            dep_seen.add(d_key)
                            if _endpoint_annotation_declares_html(
                                dep_call, memo=ann_memo, fail_closed_unresolved=True, memos=memos,
                            ):
                                dep_html = True
                                break
                            d_html, d_err = _inspect_endpoint_body(
                                dep_call, require_source=True, memo=body_memo, memos=memos, dependant=sub_dep,
                            )
                            if d_html:
                                dep_html = True
                                break
                            if d_err is not None and inspect_err is None:
                                inspect_err = f"dependency {getattr(dep_call, '__qualname__', dep_call)!r}: {d_err}"
                            if id(sub_dep) not in param_seen:
                                param_seen.add(id(sub_dep))
                                sp_html, sp_err = _audit_dependant_params(
                                    sub_dep,
                                    ep_mod=getattr(dep_call, "__module__", ep_mod),
                                    body_memo=body_memo,
                                    ann_memo=ann_memo,
                                    memos=memos,
                                )
                                if sp_html:
                                    dep_html = True
                                    break
                                if sp_err is not None and inspect_err is None:
                                    inspect_err = f"dependency parameter {getattr(dep_call, '__qualname__', dep_call)!r}: {sp_err}"
                        if dep_html:
                            break
                live_html = body_html or dep_html
            for provider in (
                getattr(ctx, "dependency_overrides_provider", None),
                getattr(orig, "dependency_overrides_provider", None),
            ):
                if provider is not None and provider is not app and getattr(provider, "dependency_overrides", None):
                    violations.append(
                        f"forbidden non-empty route dependency_overrides_provider on {path}"
                    )
                    break
            for method in sorted(methods):
                pair = (method, path)
                if pair in seen_api_routes:
                    violations.append(f"duplicate APIRoute {method} {path} shadows an existing route")
                else:
                    seen_api_routes.add(pair)
                if pair in ENROLLED_HTML_ROUTES:
                    enrolled_entries.append((entry_idx, method, path, ctx))
                schema_html = _schema_declares_html(schema, ctx.path_format, method)
                declares_html = live_html or schema_html
                if declares_html:
                    observed_html.add(pair)
                elif inspect_err is not None:
                    violations.append(
                        f"uninspectable endpoint source for {method} {path}: {inspect_err}"
                    )
                elif not _is_machine_path(path):
                    violations.append(
                        f"unclassified non-machine route {method} {path} outside enrolled HTML census"
                    )
            continue

        if isinstance(orig, Route):
            starlette_route = getattr(ctx._route_context, "starlette_route", None)
            route_path = getattr(starlette_route, "path", None) or ctx.path or getattr(orig, "path", None)
            violations.append(
                f"forbidden raw Starlette Route at {route_path!r} "
                f"(methods={sorted(getattr(orig, 'methods', ()) or ())})"
            )
            continue

        violations.append(
            f"forbidden unknown BaseRoute subclass {type(orig).__name__} at {ctx.path or getattr(orig, 'path', None)!r}"
        )

    violations.extend(_check_enrolled_route_shadowing(entries, enrolled_entries))

    if bool(assets_mounts) != bool(spa_routes):
        violations.append(
            f"console mount mismatch: assets_mounts={assets_mounts}, spa_routes={spa_routes}"
        )

    unlisted_html = sorted(observed_html - ENROLLED_HTML_ROUTES)
    missing_html = sorted(ENROLLED_HTML_ROUTES - observed_html)
    for method, path in unlisted_html:
        violations.append(f"unlisted declared HTML route {method} {path}")
    for method, path in missing_html:
        violations.append(f"missing enrolled HTML route {method} {path}")

    return observed_html, violations


audit_app_routes = html_route_inventory


def campus_routes(app: FastAPI | None = None) -> list[BaseRoute]:
    """Return `app`'s routes excluding any console build `/assets` mount and SPA catch-all."""
    target = api.app if app is None else app
    return _strip_console_routes(list(target.router.routes))


def _insert_before_catchall(app: FastAPI, route: BaseRoute) -> None:
    """Insert `route` ahead of any `/{spa_path:path}` catch-all so it is live when built."""
    idx = next(
        (i for i, existing in enumerate(app.router.routes) if getattr(existing, "path", None) == SPA_CATCHALL_PATH),
        len(app.router.routes),
    )
    app.router.routes.insert(idx, route)


def _enrolled_census_app(source_app: FastAPI) -> FastAPI:
    """Build a fresh stock `FastAPI` with `source_app`'s enrolled HTML routes, middleware/handlers, and live console mount."""
    app = FastAPI()
    app.user_middleware = list(source_app.user_middleware)
    app.exception_handlers = dict(source_app.exception_handlers)
    for route in source_app.router.routes:
        if type(route) is Route and route.path in {"/openapi.json", "/docs", "/docs/oauth2-redirect", "/redoc"}:
            continue
        if type(route) is _IncludedRouter:
            cands = route.effective_candidates()
            if any(
                any((m, getattr(c, "path", "")) in ENROLLED_HTML_ROUTES for m in (getattr(c, "methods", None) or ()))
                for c in cands
            ):
                app.router.routes.append(route)
        elif type(route) is APIRoute:
            if getattr(route, "name", None) == SPA_ROUTE_NAME or any(
                (m, route.path) in ENROLLED_HTML_ROUTES for m in (route.methods or ())
            ):
                app.router.routes.append(route)
        elif type(route) is Mount and getattr(route, "name", None) == ASSETS_MOUNT_NAME:
            app.router.routes.append(route)
    return app


@contextmanager
def _restored_routes(app: FastAPI):
    saved_routes = list(app.router.routes)
    saved_low_pri = list(getattr(app.router, "_low_priority_routes", ()))
    saved_fg = getattr(app.router, "_frontend_routes", None)
    saved_fg_routes = list(saved_fg.routes) if saved_fg is not None else None
    saved_schema = app.openapi_schema
    saved_debug = app.debug
    saved_middleware = list(app.user_middleware)
    saved_exc_handlers = dict(app.exception_handlers)
    saved_dep_overrides = dict(app.dependency_overrides)
    saved_on_startup = list(app.router.on_startup)
    saved_on_shutdown = list(app.router.on_shutdown)
    saved_lifespan = app.router.lifespan_context
    saved_default = app.router.default
    saved_router_mw = app.router.middleware_stack
    has_build_mw = "build_middleware_stack" in app.__dict__
    saved_build_mw = app.__dict__.get("build_middleware_stack")
    try:
        yield
    finally:
        app.router.routes[:] = saved_routes
        if hasattr(app.router, "_low_priority_routes"):
            app.router._low_priority_routes[:] = saved_low_pri
        if hasattr(app.router, "_frontend_routes"):
            app.router._frontend_routes = saved_fg
            if saved_fg is not None and saved_fg_routes is not None:
                saved_fg.routes[:] = saved_fg_routes
        if hasattr(app.router, "_mark_routes_changed"):
            app.router._mark_routes_changed()
        app.openapi_schema = saved_schema
        app.debug = saved_debug
        app.user_middleware[:] = saved_middleware
        app.exception_handlers.clear()
        app.exception_handlers.update(saved_exc_handlers)
        app.dependency_overrides.clear()
        app.dependency_overrides.update(saved_dep_overrides)
        app.router.on_startup[:] = saved_on_startup
        app.router.on_shutdown[:] = saved_on_shutdown
        app.router.lifespan_context = saved_lifespan
        app.router.default = saved_default
        app.router.middleware_stack = saved_router_mw
        if has_build_mw:
            app.__dict__["build_middleware_stack"] = saved_build_mw
        else:
            app.__dict__.pop("build_middleware_stack", None)
        app.middleware_stack = None


def _strip_console_routes(routes: list[BaseRoute]) -> list[BaseRoute]:
    return [
        r for r in routes
        if getattr(r, "path", None) != SPA_CATCHALL_PATH
        and getattr(r, "name", None) != ASSETS_MOUNT_NAME
    ]


class _RouteCensusContractMixin:
    """Shared census and fail-closed refusal contract run in both unbuilt and built console states."""

    expected_console_built: bool

    def _assert_clean_baseline(self):
        observed, violations = html_route_inventory(api.app)
        self.assertEqual(violations, [], f"unexpected census violations: {violations}")
        self.assertEqual(observed, ENROLLED_HTML_ROUTES)
        has_assets = any(
            getattr(r, "name", None) == ASSETS_MOUNT_NAME and getattr(r, "path", None) == ASSETS_MOUNT_PATH
            for r in api.app.router.routes
        )
        has_spa = any(getattr(r, "path", None) == SPA_CATCHALL_PATH for r in api.app.router.routes)
        self.assertEqual((has_assets, has_spa), (self.expected_console_built, self.expected_console_built))

    def test_baseline_app_passes_exact_enrolled_html_census(self):
        self._assert_clean_baseline()
        if self.expected_console_built:
            with TestClient(api.app, base_url="http://example.edu") as client:
                spa = client.get("/console")
                self.assertEqual(spa.status_code, 200)
                self.assertTrue(is_html(spa.headers["content-type"]))
                dist = getattr(self, "dist", None)
                if dist is not None and dist.exists():
                    self.assertIn("Fictional Console Shell", spa.text)
                    asset = client.get("/assets/fictional.js")
                    self.assertEqual(asset.status_code, 200)
                    self.assertIn("console-asset-fixture", asset.text)

    def test_direct_unlisted_html_route_is_refused(self):
        path = "/fictional-member/directions"
        scratch = FastAPI()

        @scratch.get(path, response_class=HTMLResponse)
        def directions():
            return "<!doctype html><html lang=en><title>Fictional directions</title><main><h1>Ramp</h1></main></html>"

        with _restored_routes(api.app):
            _insert_before_catchall(api.app, scratch.router.routes[-1])
            with TestClient(api.app, base_url="http://example.edu") as client:
                resp = client.get(path)
                self.assertEqual(resp.status_code, 200)
                self.assertTrue(is_html(resp.headers["content-type"]))
                self.assertIn("Fictional directions", resp.text)
            _, violations = html_route_inventory(api.app)
        self.assertTrue(any(f"unlisted declared HTML route GET {path}" in v for v in violations), violations)

    def test_included_router_unlisted_html_route_is_refused(self):
        path = "/fictional-member/included-help"
        scratch = FastAPI()
        router = APIRouter(prefix="/fictional-member")

        @router.get("/included-help", response_class=HTMLResponse)
        def included_help():
            return "<!doctype html><html lang=en><title>Included help</title><main><h1>Help</h1></main></html>"

        scratch.include_router(router)
        with _restored_routes(api.app):
            _insert_before_catchall(api.app, scratch.router.routes[-1])
            with TestClient(api.app, base_url="http://example.edu") as client:
                resp = client.get(path)
                self.assertEqual(resp.status_code, 200)
                self.assertIn("Included help", resp.text)
            _, violations = html_route_inventory(api.app)
        self.assertTrue(any(f"unlisted declared HTML route GET {path}" in v for v in violations), violations)

    def test_declared_mixed_html_via_responses_openapi_extra_and_local_ref_is_refused(self):
        target_app = _enrolled_census_app(api.app)
        alternative = {"description": "Fictional HTML help", "content": {"text/html": {}}}
        ref_path = "#/components/responses/FictionalHtmlHelp"
        declarations = (
            ("responses", {"responses": {406: alternative}}, None),
            ("openapi_extra", {"openapi_extra": {"responses": {"406": alternative}}}, None),
            ("local_ref", {"openapi_extra": {"responses": {"406": {"$ref": ref_path}}}}, alternative),
            ("hidden_responses_ref", {"include_in_schema": False, "responses": {406: {"$ref": ref_path}}}, alternative),
        )
        scratch = FastAPI()
        expected_paths: list[tuple[str, str]] = []
        for label, kwargs, _ in declarations:
            path = f"/api/fictional-mixed-{label}"
            expected_paths.append((label, path))

            @scratch.get(path, **kwargs)
            def mixed(need_help: bool = False):
                if need_help:
                    return Response("<main><h1>Mixed help</h1></main>", status_code=406, media_type="application/json")
                return {"ready": True}

        with _restored_routes(target_app):
            for route in scratch.router.routes[-len(declarations):]:
                _insert_before_catchall(target_app, route)
            orig_openapi = target_app.openapi

            def augmented_openapi():
                doc = orig_openapi()
                doc.setdefault("components", {}).setdefault("responses", {})["FictionalHtmlHelp"] = alternative
                return doc

            target_app.openapi = augmented_openapi
            try:
                _, violations = html_route_inventory(target_app)
            finally:
                target_app.openapi = orig_openapi
        for label, path in expected_paths:
            with self.subTest(declaration=label):
                self.assertTrue(any(f"unlisted declared HTML route GET {path}" in v for v in violations), violations)

    def test_return_annotation_xhtml_wildcard_and_undeclared_api_html_are_refused(self):
        target_app = _enrolled_census_app(api.app)
        scratch = FastAPI()

        # 1. `-> HTMLResponse` return annotation without `response_class=HTMLResponse`.
        @scratch.get("/api/fictional-annotated")
        def annotated_html() -> HTMLResponse:
            return Response("<h1>Annotated</h1>", media_type="application/octet-stream")  # type: ignore[return-value]

        # 2. `application/xhtml+xml` and broad `text/*` / `*/*` media types on machine routes.
        media_cases = (("xhtml", "application/xhtml+xml"), ("text_wild", "text/*"), ("any_wild", "*/*"))
        for label, media in media_cases:
            @scratch.get(f"/api/fictional-media-{label}", responses={200: {"content": {media: {}}}})
            def media_route():
                return {"ok": True}

        # 3. Undeclared `HTMLResponse(...)` and `Response(..., media_type="text/html")` inside `/api/` handler.
        @scratch.get("/api/fictional-hidden-html")
        def hidden_html():
            return HTMLResponse("<main><h1>Hidden API HTML</h1></main>")

        @scratch.get("/api/fictional-hidden-media")
        def hidden_media():
            return Response("<main><h1>Hidden media</h1></main>", media_type="application/xhtml+xml")

        expected = (
            ("annotated", "/api/fictional-annotated"),
            ("xhtml", "/api/fictional-media-xhtml"),
            ("text_wild", "/api/fictional-media-text_wild"),
            ("any_wild", "/api/fictional-media-any_wild"),
            ("hidden_html", "/api/fictional-hidden-html"),
            ("hidden_media", "/api/fictional-hidden-media"),
        )
        with _restored_routes(target_app):
            for route in scratch.router.routes[-len(expected):]:
                _insert_before_catchall(target_app, route)
            _, violations = html_route_inventory(target_app)
        for label, path in expected:
            with self.subTest(case=label, path=path):
                self.assertTrue(any(f"unlisted declared HTML route GET {path}" in v for v in violations), violations)

    def test_frontend_app_and_router_low_priority_routes_are_refused(self):
        target_app = _enrolled_census_app(api.app)
        # Cures [P0] #1: FastAPI 0.141.1 `app.frontend(...)` and `router.frontend(...)` (`_low_priority_routes`).
        front_dir = pathlib.Path(self.enterContext(tempfile.TemporaryDirectory()))
        (front_dir / "index.html").write_text(
            "<!doctype html><main><h1>Fictional frontend route</h1></main>", encoding="utf-8"
        )

        # Direct `app.frontend(...)` AND prefixed `router.frontend(...)` via `include_router`
        with _restored_routes(target_app):
            target_app.frontend("/fictional-member", directory=front_dir)
            with TestClient(target_app, base_url="http://example.edu") as client:
                resp = client.get("/fictional-member/")
                self.assertEqual(resp.status_code, 200)
                self.assertTrue(is_html(resp.headers["content-type"]))
            router = APIRouter(prefix="/fictional-member")
            router.frontend("/help", directory=front_dir)
            scratch = FastAPI()
            scratch.include_router(router)
            _insert_before_catchall(target_app, scratch.router.routes[-1])
            _, violations = html_route_inventory(target_app)
        low_pri = [v for v in violations if "forbidden low-priority/frontend route" in v]
        self.assertGreaterEqual(len(low_pri), 2, violations)
        self.assertTrue(any("/fictional-member" in v and "/help" not in v for v in low_pri), violations)
        self.assertTrue(any("/fictional-member/help" in v for v in low_pri), violations)

    def test_duplicate_api_route_shadowing_enrolled_html_route_is_refused(self):
        # Cures [P0] #2: duplicate `GET /ask` ahead of `ask_router` cannot escape via set dedup.
        scratch = FastAPI()

        @scratch.get("/ask", response_class=HTMLResponse)
        def shadow_ask():
            return "<!doctype html><main><h1>Shadowed ask</h1></main>"

        with _restored_routes(api.app):
            api.app.router.routes.insert(0, scratch.router.routes[-1])
            with TestClient(api.app, base_url="http://example.edu") as client:
                resp = client.get("/ask")
                self.assertEqual(resp.status_code, 200)
                self.assertIn("Shadowed ask", resp.text)
            _, violations = html_route_inventory(api.app)
        self.assertTrue(any("duplicate APIRoute GET /ask" in v for v in violations), violations)

    def test_prefixed_assets_mount_html_staticfiles_and_spoofed_spa_catchall_are_refused(self):
        # Cures [P1] #4: prefixed `/assets`, `StaticFiles(html=True)`, and spoofed/misordered `console_spa`.
        static_dir = pathlib.Path(self.enterContext(tempfile.TemporaryDirectory()))
        (static_dir / "index.html").write_text("<!doctype html><main><h1>Static HTML</h1></main>", encoding="utf-8")

        # 1. Prefixed APIRouter carrying Mount("/assets", StaticFiles(html=True), name="console-assets")
        #    + 3. Spoofed `console_spa` inserted at index 0 hijacking `GET /ask`.
        scratch_spa = FastAPI()

        @scratch_spa.get(SPA_CATCHALL_PATH, include_in_schema=False, name=SPA_ROUTE_NAME)
        def console_spa(spa_path: str):
            return HTMLResponse("<main><h1>Hijacked SPA</h1></main>")

        with _restored_routes(api.app):
            router = APIRouter(prefix="/fictional-member")
            router.routes.append(
                Mount(ASSETS_MOUNT_PATH, app=StaticFiles(directory=static_dir, html=True), name=ASSETS_MOUNT_NAME)
            )
            scratch = FastAPI()
            scratch.include_router(router)
            _insert_before_catchall(api.app, scratch.router.routes[-1])
            api.app.router.routes.insert(0, scratch_spa.router.routes[-1])
            with TestClient(api.app, base_url="http://example.edu") as client:
                resp = client.get("/ask")
                self.assertEqual(resp.status_code, 200)
                self.assertIn("Hijacked SPA", resp.text)
            _, violations = html_route_inventory(api.app)
        self.assertTrue(any("forbidden Mount" in v and "/fictional-member/assets" in v for v in violations), violations)
        self.assertTrue(any(SPA_CATCHALL_PATH in v for v in violations), violations)

        # 2. Top-level `/assets` with `StaticFiles(html=True)`.
        with _restored_routes(api.app):
            api.app.router.routes[:] = [
                r for r in api.app.router.routes if getattr(r, "name", None) != ASSETS_MOUNT_NAME
            ]
            _insert_before_catchall(
                api.app,
                Mount(ASSETS_MOUNT_PATH, app=StaticFiles(directory=static_dir, html=True), name=ASSETS_MOUNT_NAME),
            )
            _, violations = html_route_inventory(api.app)
        self.assertTrue(any("forbidden Mount" in v and "html=True" in v for v in violations), violations)

    def test_non_route_asgi_seams_middleware_exception_handler_and_router_default_are_refused(self):
        # Cures [P1] #5: unchecked middleware, exception handler, and router.default HTML seams.
        class FictionalHtmlMiddleware(BaseHTTPMiddleware):
            async def dispatch(self, request, call_next):
                if request.url.path == "/fictional-mw":
                    return HTMLResponse("<main><h1>Middleware HTML</h1></main>")
                return await call_next(request)

        async def custom_404(request, exc):
            return HTMLResponse("<main><h1>Custom 404</h1></main>", status_code=404)

        async def custom_default(scope, receive, send):
            resp = HTMLResponse("<main><h1>Custom default</h1></main>", status_code=404)
            await resp(scope, receive, send)

        with _restored_routes(api.app):
            api.app.add_middleware(FictionalHtmlMiddleware)
            api.app.middleware_stack = None
            with TestClient(api.app, base_url="http://example.edu") as client:
                resp = client.get("/fictional-mw")
                self.assertEqual(resp.status_code, 200)
                self.assertIn("Middleware HTML", resp.text)
            api.app.exception_handlers[404] = custom_404
            api.app.router.default = custom_default
            _, violations = html_route_inventory(api.app)
        self.assertTrue(any("forbidden middleware" in v and "FictionalHtmlMiddleware" in v for v in violations), violations)
        self.assertTrue(any("forbidden exception handler" in v and "custom_404" in v for v in violations), violations)
        self.assertTrue(any("forbidden app.router.default" in v for v in violations), violations)

    def test_non_default_fastapi_docs_url_is_refused(self):
        # Cures [P2] #2: custom `FastAPI(docs_url="/fictional-docs")` fails builtin allowlist.
        custom = FastAPI(docs_url="/fictional-docs")
        custom.router.routes.extend(campus_routes())
        with TestClient(custom, base_url="http://example.edu") as client:
            resp = client.get("/fictional-docs")
            self.assertEqual(resp.status_code, 200)
            self.assertTrue(is_html(resp.headers["content-type"]))
        _, violations = html_route_inventory(custom)
        self.assertTrue(any("/fictional-docs" in v for v in violations), violations)

    def test_undeclared_non_machine_route_outside_api_prefix_is_refused(self):
        target_app = _enrolled_census_app(api.app)
        path = "/fictional-member/untyped-page"
        scratch = FastAPI()

        @scratch.get(path)
        def untyped():
            return {"note": "not an api prefix"}

        with _restored_routes(target_app):
            _insert_before_catchall(target_app, scratch.router.routes[-1])
            _, violations = html_route_inventory(target_app)
        self.assertTrue(any(f"unclassified non-machine route GET {path}" in v for v in violations), violations)

    def test_host_route_is_refused_even_when_colliding_with_enrolled_path(self):
        sub = FastAPI()

        @sub.get("/ask", response_class=HTMLResponse)
        def host_ask():
            return "<main><h1>Host colliding ask</h1></main>"

        with _restored_routes(api.app):
            api.app.router.routes.insert(0, Host("alt.example.edu", app=sub, name="fictional-host"))
            with TestClient(api.app, base_url="http://alt.example.edu") as client:
                resp = client.get("/ask")
                self.assertEqual(resp.status_code, 200)
                self.assertIn("Host colliding ask", resp.text)
            _, violations = html_route_inventory(api.app)
        self.assertTrue(any("forbidden Host route" in v for v in violations), violations)

    def test_repeated_mount_of_same_sub_app_is_refused(self):
        sub = FastAPI()

        @sub.get("/page", response_class=HTMLResponse)
        def sub_page():
            return "<main><h1>Repeated mounted page</h1></main>"

        with _restored_routes(api.app):
            _insert_before_catchall(api.app, Mount("/ask", app=sub, name="fictional-mount-first"))
            _insert_before_catchall(api.app, Mount("/west", app=sub, name="fictional-mount-second"))
            with TestClient(api.app, base_url="http://example.edu") as client:
                resp = client.get("/west/page")
                self.assertEqual(resp.status_code, 200)
                self.assertIn("Repeated mounted page", resp.text)
            _, violations = html_route_inventory(api.app)
        self.assertGreaterEqual(sum("forbidden Mount" in v for v in violations), 2, violations)

    def test_wrapped_asgi_middleware_mount_is_refused(self):
        async def wrapped_asgi(scope, receive, send):
            body = b"<!doctype html><main><h1>Wrapped ASGI page</h1></main>"
            await send({
                "type": "http.response.start",
                "status": 200,
                "headers": [(b"content-type", b"text/html; charset=utf-8")],
            })
            await send({"type": "http.response.body", "body": body})

        with _restored_routes(api.app):
            for mount_path in ("/ask", "/assets"):
                api.app.router.routes.insert(0, Mount(mount_path, app=wrapped_asgi, name="console-assets"))
            with TestClient(api.app, base_url="http://example.edu") as client:
                for mount_path in ("/ask", "/assets"):
                    with self.subTest(mount_path=mount_path):
                        resp = client.get(f"{mount_path}/hidden")
                        self.assertEqual(resp.status_code, 200)
                        self.assertIn("Wrapped ASGI page", resp.text)
            _, violations = html_route_inventory(api.app)
        for mount_path in ("/ask", "/assets"):
            with self.subTest(mount_path=mount_path):
                self.assertTrue(
                    any(f"forbidden Mount at {mount_path!r}" in v for v in violations),
                    violations,
                )

    def test_duplicate_assets_mount_and_unpaired_mount_are_refused(self):
        extra_dir = pathlib.Path(self.enterContext(tempfile.TemporaryDirectory()))
        with _restored_routes(api.app):
            _insert_before_catchall(
                api.app,
                Mount(ASSETS_MOUNT_PATH, app=StaticFiles(directory=extra_dir), name=ASSETS_MOUNT_NAME),
            )
            _, violations = html_route_inventory(api.app)
        if self.expected_console_built:
            self.assertTrue(any("duplicate console-assets Mount" in v for v in violations), violations)
        else:
            self.assertTrue(any("console mount mismatch" in v for v in violations), violations)

    def test_raw_starlette_route_and_unknown_base_route_subclass_are_refused(self):
        target_app = _enrolled_census_app(api.app)
        def raw_page(request):
            return HTMLResponse("<main><h1>Raw Starlette route</h1></main>")

        class CustomUnknownRoute(BaseRoute):
            def matches(self, scope):
                return super().matches(scope)

        with _restored_routes(target_app):
            _insert_before_catchall(target_app, Route("/fictional-raw", endpoint=raw_page, methods=["GET"]))
            with TestClient(target_app, base_url="http://example.edu") as client:
                resp = client.get("/fictional-raw")
                self.assertEqual(resp.status_code, 200)
                self.assertIn("Raw Starlette route", resp.text)
            _insert_before_catchall(target_app, CustomUnknownRoute())
            _, violations = html_route_inventory(target_app)
        self.assertTrue(any("forbidden raw Starlette Route" in v for v in violations), violations)
        self.assertTrue(any("forbidden unknown BaseRoute subclass CustomUnknownRoute" in v for v in violations), violations)

    def test_removed_enrolled_html_route_is_reported(self):
        with _restored_routes(api.app):
            api.app.router.routes[:] = [
                r for r in api.app.router.routes
                if not (getattr(r, "path", None) == "/n/{token}" and "GET" in (getattr(r, "methods", None) or ()))
            ]
            _, violations = html_route_inventory(api.app)
        self.assertTrue(any("missing enrolled HTML route GET /n/{token}" in v for v in violations), violations)

    def test_debug_and_middleware_stack_and_router_middleware_stack_are_refused(self):
        # Cures R2 [P1] #1: app.debug=True, app.middleware_stack replacement/debug=True,
        # and app.router.middleware_stack replacement.

        # 0. A freshly built allowlisted middleware_stack must pass cleanly (zero false positives).
        with _restored_routes(api.app):
            api.app.middleware_stack = api.app.build_middleware_stack()
            _, violations = html_route_inventory(api.app)
        self.assertEqual(violations, [], violations)

        # 1. `app.debug = True` enables Starlette's ServerErrorMiddleware(debug=True).
        with _restored_routes(api.app):
            api.app.debug = True
            api.app.middleware_stack = api.app.build_middleware_stack()
            _, violations = html_route_inventory(api.app)
        self.assertTrue(any("forbidden app.debug=True" in v for v in violations), violations)
        self.assertTrue(any("ServerErrorMiddleware(debug=True)" in v for v in violations), violations)

        # 2. Pre-built ServerErrorMiddleware(debug=True) while app.debug=False still fails closed.
        with _restored_routes(api.app):
            api.app.debug = True
            api.app.middleware_stack = api.app.build_middleware_stack()
            api.app.debug = False
            _, violations = html_route_inventory(api.app)
        self.assertTrue(any("ServerErrorMiddleware(debug=True)" in v for v in violations), violations)

        # 3 & 4. Direct wrapping/replacement of `app.middleware_stack` AND `app.router.middleware_stack` serving live 200 text/html.
        with _restored_routes(api.app):
            inner = api.app.build_middleware_stack()

            async def wrapped_stack(scope, receive, send):
                if scope.get("type") == "http" and scope.get("path") == "/fictional-stack-wrap":
                    resp = HTMLResponse("<main><h1>Wrapped stack</h1></main>")
                    await resp(scope, receive, send)
                    return
                await inner(scope, receive, send)

            api.app.middleware_stack = wrapped_stack
            with TestClient(api.app, base_url="http://example.edu") as client:
                resp = client.get("/fictional-stack-wrap")
                self.assertEqual(resp.status_code, 200)
                self.assertTrue(is_html(resp.headers["content-type"]))
                self.assertIn("Wrapped stack", resp.text)

            orig_router_mw = api.app.router.middleware_stack

            async def wrapped_router_mw(scope, receive, send):
                if scope.get("type") == "http" and scope.get("path") == "/fictional-router-mw":
                    resp = HTMLResponse("<main><h1>Wrapped router stack</h1></main>")
                    await resp(scope, receive, send)
                    return
                await orig_router_mw(scope, receive, send)

            api.app.router.middleware_stack = wrapped_router_mw
            api.app.middleware_stack = None
            with TestClient(api.app, base_url="http://example.edu") as client:
                resp = client.get("/fictional-router-mw")
                self.assertEqual(resp.status_code, 200)
                self.assertTrue(is_html(resp.headers["content-type"]))
                self.assertIn("Wrapped router stack", resp.text)

            api.app.middleware_stack = wrapped_stack
            _, violations = html_route_inventory(api.app)
        self.assertTrue(any("forbidden app.middleware_stack" in v for v in violations), violations)
        self.assertTrue(any("forbidden app.router.middleware_stack" in v for v in violations), violations)

    def test_api_endpoint_html_patterns_and_uninspectable_source_are_refused(self):
        target_app = _enrolled_census_app(api.app)
        # Cures R2 [P1] #2: FileResponse, positional media_type, headers content-type,
        # local import aliases, closure helpers, callable objects, unreadable source,
        # custom Response subclasses, and PEP 695 TypeAliasType.
        tmp_dir = pathlib.Path(self.enterContext(tempfile.TemporaryDirectory()))
        html_file = tmp_dir / "fictional.html"
        html_file.write_text("<!doctype html><main><h1>File HTML</h1></main>", encoding="utf-8")
        bin_file = tmp_dir / "fictional.bin"
        bin_file.write_bytes(b"binary-fixture")

        # 0. Pinned non-HTML FileResponse on `/api/` stays clean (no false positive).
        scratch_ok = FastAPI()

        @scratch_ok.get("/api/fictional-pinned-file")
        def pinned_file():
            return FileResponse(bin_file, media_type="application/octet-stream")

        with _restored_routes(target_app):
            _insert_before_catchall(target_app, scratch_ok.router.routes[-1])
            _, violations = html_route_inventory(target_app)
        self.assertEqual(violations, [], violations)

        # 1. Unpinned FileResponse serving live 200 text/html.
        scratch_file = FastAPI()

        @scratch_file.get("/api/fictional-file-html")
        def unpinned_file():
            return FileResponse(html_file)

        # 2. Positional media_type on Response (4th positional) and StreamingResponse (4th & 3rd subclass).
        scratch_pos = FastAPI()

        @scratch_pos.get("/api/fictional-pos-response")
        def pos_response():
            return Response("<main><h1>Positional Response</h1></main>", 200, None, "text/html")

        @scratch_pos.get("/api/fictional-pos-stream")
        def pos_stream():
            return StreamingResponse(iter([b"<main><h1>Positional Stream</h1></main>"]), 200, None, "text/html")

        class ThreeArgStream(StreamingResponse):
            def __init__(self, content, status_code=200, media_type=None):
                super().__init__(content, status_code=status_code, media_type=media_type)

        @scratch_pos.get("/api/fictional-pos-stream-3arg")
        def pos_stream_3arg():
            return ThreeArgStream(iter([b"<main><h1>3-Arg Stream</h1></main>"]), 200, "text/html")

        # 3. `headers={"Content-Type": "text/html; charset=utf-8"}` dict literal.
        scratch_hdr = FastAPI()

        @scratch_hdr.get("/api/fictional-header-html")
        def header_html():
            return Response(
                "<main><h1>Header HTML</h1></main>",
                headers={"Content-Type": "text/html; charset=utf-8"},
            )

        # 4. Local import alias (`from fastapi.responses import HTMLResponse as Page`) + closure helper.
        scratch_local = FastAPI()

        @scratch_local.get("/api/fictional-local-import")
        def local_import_html():
            from fastapi.responses import HTMLResponse as Page
            return Page("<main><h1>Local Import HTML</h1></main>")

        def _make_closure_endpoint():
            def _hidden_helper():
                return HTMLResponse("<main><h1>Closure Helper HTML</h1></main>")

            def _closure_ep():
                return _hidden_helper()

            return _closure_ep

        scratch_local.add_api_route("/api/fictional-closure-helper", _make_closure_endpoint(), methods=["GET"])

        # 5. Callable object endpoint (`__call__` returns HTMLResponse).
        class CallableHtmlEndpoint:
            def __call__(self):
                return HTMLResponse("<main><h1>Callable Object HTML</h1></main>")

        scratch_callable = FastAPI()
        scratch_callable.add_api_route("/api/fictional-callable-obj", CallableHtmlEndpoint(), methods=["GET"])

        # 6. Custom broad/HTML Response subclass + PEP 695 TypeAliasType annotation delegating to helper.
        def _opaque_machine_helper():
            return {"ok": True}

        scratch_ann = FastAPI()

        @scratch_ann.get("/api/fictional-custom-subclass-ann")
        def custom_subclass_ann() -> _FictionalXhtmlResponse:
            return _opaque_machine_helper()  # type: ignore[return-value]

        @scratch_ann.get("/api/fictional-type-alias-ann", response_model=None)
        def type_alias_ann() -> _FictionalXhtmlAlias:
            return _opaque_machine_helper()  # type: ignore[return-value]

        def type_alias_direct_ann():
            return _opaque_machine_helper()

        type_alias_direct_ann.__annotations__["return"] = _FictionalXhtmlAlias
        scratch_ann.add_api_route(
            "/api/fictional-type-alias-direct-ann",
            type_alias_direct_ann,
            methods=["GET"],
            response_model=None,
        )

        cases = [
            ("unpinned_file", "/api/fictional-file-html", scratch_file.router.routes[-1], True),
            ("pos_response", "/api/fictional-pos-response", scratch_pos.router.routes[-3], True),
            ("pos_stream", "/api/fictional-pos-stream", scratch_pos.router.routes[-2], True),
            ("pos_stream_3arg", "/api/fictional-pos-stream-3arg", scratch_pos.router.routes[-1], True),
            ("header_html", "/api/fictional-header-html", scratch_hdr.router.routes[-1], True),
            ("local_import", "/api/fictional-local-import", scratch_local.router.routes[-2], True),
            ("closure_helper", "/api/fictional-closure-helper", scratch_local.router.routes[-1], True),
            ("callable_obj", "/api/fictional-callable-obj", scratch_callable.router.routes[-1], True),
            ("custom_subclass_ann", "/api/fictional-custom-subclass-ann", scratch_ann.router.routes[-3], False),
            ("type_alias_ann", "/api/fictional-type-alias-ann", scratch_ann.router.routes[-2], False),
            ("type_alias_direct_ann", "/api/fictional-type-alias-direct-ann", scratch_ann.router.routes[-1], False),
        ]
        # 7. Uninspectable dynamically-compiled `/api/` endpoint fails closed.
        ns: dict[str, object] = {}
        exec("def dynamic_api_endpoint():\n    return {'ok': True}\n", ns)
        scratch_dyn = FastAPI()
        scratch_dyn.add_api_route("/api/fictional-dynamic-unreadable", ns["dynamic_api_endpoint"], methods=["GET"])

        with _restored_routes(target_app):
            for _, _, route, _ in cases:
                _insert_before_catchall(target_app, route)
            _insert_before_catchall(target_app, scratch_dyn.router.routes[-1])
            with TestClient(target_app, base_url="http://example.edu") as client:
                for label, path, _, check_live_html in cases:
                    if check_live_html:
                        with self.subTest(pattern=label):
                            resp = client.get(path)
                            self.assertEqual(resp.status_code, 200)
                            self.assertTrue(is_html(resp.headers["content-type"]), resp.headers.get("content-type"))
            _, violations = html_route_inventory(target_app)
            for label, path, _, _ in cases:
                with self.subTest(pattern=label):
                    self.assertTrue(any(f"unlisted declared HTML route GET {path}" in v for v in violations), violations)
        self.assertTrue(
            any("uninspectable endpoint source for GET /api/fictional-dynamic-unreadable" in v for v in violations),
            violations,
        )

    def test_parameterized_machine_route_shadowing_enrolled_html_route_is_refused(self):
        # Cures R2 [P2] #1: parameterized `/api/{target}` ahead of `POST /api/reports`
        # (and typed `/ask/{item_id:int}` ahead of `GET /ask/{token}`) fail closed.
        scratch_api = FastAPI()

        @scratch_api.post("/api/{target}")
        def shadow_api_target(target: str):
            return {"shadowed": target}

        scratch_int = FastAPI()

        @scratch_int.get("/ask/{item_id:int}")
        def shadow_ask_int(item_id: int):
            return {"shadowed": item_id}

        with _restored_routes(api.app):
            api.app.router.routes.insert(0, scratch_api.router.routes[-1])
            api.app.router.routes.insert(0, scratch_int.router.routes[-1])
            with TestClient(api.app, base_url="http://example.edu") as client:
                resp = client.post("/api/reports")
                self.assertEqual(resp.status_code, 200)
                self.assertEqual(resp.json(), {"shadowed": "reports"})
            _, violations = html_route_inventory(api.app)
        self.assertTrue(
            any("route POST /api/{target} shadows enrolled HTML route POST /api/reports" in v for v in violations),
            violations,
        )
        self.assertTrue(
            any("route GET /ask/{item_id:int} shadows enrolled HTML route GET /ask/{token}" in v for v in violations),
            violations,
        )

    def test_prefixed_mount_violation_reconstructs_full_mounted_path(self):
        target_app = _enrolled_census_app(api.app)
        # Cures R2 [P2] #2: prefixed Mount violations reconstruct `/fictional-member/docs`.
        sub = FastAPI()

        @sub.get("/index", response_class=HTMLResponse)
        def sub_index():
            return "<main><h1>Mounted Docs</h1></main>"

        # Case A + Case C + Case D (distinct reconstructed mount paths).
        with _restored_routes(target_app):
            router_a = APIRouter(prefix="/fictional-member")
            router_a.routes.append(Mount("/docs", app=sub, name="fictional-docs-a"))
            scratch_a = FastAPI()
            scratch_a.include_router(router_a)
            _insert_before_catchall(target_app, scratch_a.router.routes[-1])

            r4 = APIRouter(prefix="/l4")
            r4.routes.append(Mount("/docs", app=sub, name="fictional-docs-c"))
            r3 = APIRouter(prefix="/l3")
            r3.include_router(r4, prefix="/i4")
            r2 = APIRouter(prefix="/l2")
            r2.include_router(r3, prefix="/i3")
            r1 = APIRouter(prefix="/l1")
            r1.include_router(r2, prefix="/i2")
            scratch_c = FastAPI()
            scratch_c.include_router(r1, prefix="/i1")
            _insert_before_catchall(target_app, scratch_c.router.routes[-1])

            p4 = APIRouter(prefix="/d")
            p4.routes.append(Mount("/docs", app=sub, name="fictional-docs-d"))
            p3 = APIRouter(prefix="/c")
            p3.include_router(p4)
            p2 = APIRouter(prefix="/b")
            p2.include_router(p3)
            p1 = APIRouter(prefix="/a")
            p1.include_router(p2)
            scratch_d = FastAPI()
            scratch_d.include_router(p1)
            _insert_before_catchall(target_app, scratch_d.router.routes[-1])

            _, violations = html_route_inventory(target_app)
        self.assertTrue(
            any("forbidden Mount at '/fictional-member/docs'" in v for v in violations),
            violations,
        )
        self.assertTrue(
            any(
                "forbidden Mount at '/i1/l1/i2/l2/i3/l3/i4/l4/docs'" in v
                and "effective='/i1/l1/i2/l2/i3/l3/i4/docs'" in v
                for v in violations
            ),
            violations,
        )
        self.assertTrue(
            any(
                "forbidden Mount at '/a/b/c/d/docs'" in v
                and "effective='/a/b/c/docs'" in v
                for v in violations
            ),
            violations,
        )

        # Case B: include_router(router, prefix="/fictional-member") carrying Mount("/docs", ...).
        with _restored_routes(target_app):
            router_b = APIRouter()
            router_b.routes.append(Mount("/docs", app=sub, name="fictional-docs-b"))
            scratch_b = FastAPI()
            scratch_b.include_router(router_b, prefix="/fictional-member")
            _insert_before_catchall(target_app, scratch_b.router.routes[-1])
            _, violations_b = html_route_inventory(target_app)
        self.assertTrue(
            any("forbidden Mount at '/fictional-member/docs'" in v for v in violations_b),
            violations_b,
        )

    def test_post_construction_mutations_unpinned_response_class_and_fail_closed_headers_are_refused(self):
        target_app = _enrolled_census_app(api.app)
        # Cures R3 [P1] #1: post-construction Response/header mutations, injected `response: Response`
        # (direct and via Depends), unpinned `response_class=Response`, and fail-closed
        # Response/StreamingResponse/headers AST checks (with zero false positives on safe routes).
        tmp_dir = pathlib.Path(self.enterContext(tempfile.TemporaryDirectory()))
        bin_file = tmp_dir / "fictional.bin"
        bin_file.write_bytes(b"<!doctype html><main><h1>Mutated File</h1></main>")

        # 0. Safe machine routes with pinned media_type, safe static Headers, or RedirectResponse stay clean.
        scratch_ok = FastAPI()

        @scratch_ok.get("/api/fictional-safe-headers")
        def safe_headers():
            hdrs = Headers({"X-Fictional": "1"})
            return Response(b"ok", media_type="application/octet-stream", headers=hdrs)

        @scratch_ok.get("/api/fictional-safe-redirect", response_class=RedirectResponse)
        def safe_redirect() -> RedirectResponse:
            return RedirectResponse("/healthz", status_code=303)

        with _restored_routes(target_app):
            _insert_before_catchall(target_app, scratch_ok.router.routes[-2])
            _insert_before_catchall(target_app, scratch_ok.router.routes[-1])
            _, violations = html_route_inventory(target_app)
            self.assertEqual(violations, [], violations)

        scratch = FastAPI()

        # 1. Post-construction header subscript mutation on pinned FileResponse.
        @scratch.get("/api/fictional-mut-file-headers")
        def mut_file_headers():
            resp = FileResponse(bin_file, media_type="application/octet-stream")
            resp.headers["content-type"] = "text/html; charset=utf-8"
            return resp

        # 2. Post-construction headers.append on JSONResponse.
        @scratch.get("/api/fictional-mut-json-append")
        def mut_json_append():
            resp = JSONResponse({"ok": True})
            del resp.headers["content-type"]
            resp.headers.append("content-type", "text/html; charset=utf-8")
            return resp

        # 3. Post-construction media_type mutation + init_headers().
        @scratch.get("/api/fictional-mut-media-init")
        def mut_media_init():
            resp = Response("<h1>Init Headers</h1>", media_type="application/octet-stream")
            resp.media_type = "text/html"
            resp.init_headers()
            return resp

        # 4. Post-construction headers.update and headers.setdefault via local alias.
        @scratch.get("/api/fictional-mut-alias-update")
        def mut_alias_update():
            resp = Response("<h1>Alias Update</h1>", media_type="application/octet-stream")
            hdrs = resp.headers
            hdrs.update({"content-type": "text/html; charset=utf-8"})
            return resp

        # 5. Unpinned `response_class=Response` with injected `response: Response`.
        @scratch.get("/api/fictional-unpinned-rc", response_class=Response)
        def unpinned_rc(response: Response):
            response.headers["content-type"] = "text/html; charset=utf-8"
            return "<h1>Unpinned RC</h1>"

        # 6. Injected `response: Response` mutated inside a FastAPI `Depends(...)` dependency
        #    (both with `response_class=Response` serving pure text/html AND default JSONResponse).
        def _html_header_dep(response: Response) -> None:
            response.headers["content-type"] = "text/html; charset=utf-8"

        @scratch.get("/api/fictional-unpinned-rc-depends", response_class=Response)
        def unpinned_rc_depends(_: None = Depends(_html_header_dep)):
            return "<h1>Unpinned RC Depends</h1>"

        @scratch.get("/api/fictional-depends-mut")
        def depends_mut(_: None = Depends(_html_header_dep)):
            return "<h1>Depends Mut</h1>"

        # 7. `ast.AnnAssign` media_type, dynamic param/helper media_type, reassigned local, and **kwargs.
        def _get_html_mt() -> str:
            return "text/html"

        @scratch.get("/api/fictional-ann-mt")
        def ann_mt():
            mt: str = "text/html"
            return Response("<h1>AnnAssign MT</h1>", media_type=mt)

        @scratch.get("/api/fictional-param-mt")
        def param_mt(mt: str = "text/html"):
            return Response("<h1>Param MT</h1>", media_type=mt)

        @scratch.get("/api/fictional-helper-mt")
        def helper_mt():
            return Response("<h1>Helper MT</h1>", media_type=_get_html_mt())

        @scratch.get("/api/fictional-reassigned-mt")
        def reassigned_mt(flag: bool = True):
            mt = "text/html"
            if not flag:
                mt = "application/json"
            return Response("<h1>Reassigned MT</h1>", media_type=mt)

        @scratch.get("/api/fictional-starred-response")
        def starred_response():
            kw = {"media_type": "text/html"}
            return Response("<h1>Starred Response</h1>", **kw)

        @scratch.get("/api/fictional-starred-stream")
        def starred_stream():
            kw = {"media_type": "text/html"}
            return StreamingResponse(iter([b"<h1>Starred Stream</h1>"]), **kw)

        # 8. Fail-closed `_headers_ast_implies_html`: Headers, MutableHeaders, helper call,
        #    AnnAssign dict, dynamic key, and mutated local dict.
        def _build_html_headers() -> dict[str, str]:
            return {"Content-Type": "text/html; charset=utf-8"}

        @scratch.get("/api/fictional-hdr-headers-ctor")
        def hdr_headers_ctor():
            return Response("<h1>Headers Ctor</h1>", headers=Headers({"Content-Type": "text/html; charset=utf-8"}))

        @scratch.get("/api/fictional-hdr-mutable-ctor")
        def hdr_mutable_ctor():
            return Response("<h1>MutableHeaders</h1>", headers=MutableHeaders({"Content-Type": "text/html"}))

        @scratch.get("/api/fictional-hdr-helper")
        def hdr_helper():
            return Response("<h1>Headers Helper</h1>", headers=_build_html_headers())

        @scratch.get("/api/fictional-hdr-ann-dict")
        def hdr_ann_dict():
            h: dict[str, str] = {"Content-Type": "text/html; charset=utf-8"}
            return Response("<h1>AnnAssign Dict</h1>", headers=h)

        @scratch.get("/api/fictional-hdr-dynamic-key")
        def hdr_dynamic_key(key: str = "Content-Type"):
            return Response("<h1>Dynamic Key</h1>", headers={key: "text/html; charset=utf-8"})

        @scratch.get("/api/fictional-hdr-mutated-dict")
        def hdr_mutated_dict():
            h: dict[str, str] = {}
            h["Content-Type"] = "text/html; charset=utf-8"
            return Response("<h1>Mutated Dict</h1>", headers=h)

        test_routes = [r for r in scratch.router.routes if getattr(r, "path", "").startswith("/api/fictional-")]
        self.assertEqual(len(test_routes), 19)
        with _restored_routes(target_app):
            for route in test_routes:
                _insert_before_catchall(target_app, route)
            with TestClient(target_app, base_url="http://example.edu") as client:
                for route in test_routes:
                    path = route.path
                    with self.subTest(path=path):
                        resp = client.get(path)
                        self.assertEqual(resp.status_code, 200)
                        ct_values = resp.headers.get_list("content-type")
                        self.assertTrue(
                            any(is_html(ct) for ct in ct_values),
                            ct_values,
                        )
            _, violations = html_route_inventory(target_app)
            for route in test_routes:
                path = route.path
                with self.subTest(path=path):
                    self.assertTrue(any(f"unlisted declared HTML route GET {path}" in v for v in violations), violations)

    def test_cross_module_helpers_bound_self_partial_and_local_response_subclass_are_refused(self):
        target_app = _enrolled_census_app(api.app)
        # Cures R3 [P1] #2 (cross-module first-party `packages.*` helpers, helper return annotations,
        # `self.method()` on bound-method & callable-instance endpoints, `functools.partial`)
        # and R3 [P2] #1 (local `Response`/`HTMLResponse` subclass defined inside endpoint body).
        tmp_dir = pathlib.Path(self.enterContext(tempfile.TemporaryDirectory()))

        # Load a temporary cross-module first-party helper (`packages.spine.tests._fictional_helper_1176`)
        # AND an external non-`packages` module with an annotated `-> HTMLResponse` helper.
        fp_mod_name = "packages.spine.tests._fictional_crossmod_helper_1176"
        fp_path = tmp_dir / "_fictional_crossmod_helper_1176.py"
        fp_path.write_text(
            "from fastapi.responses import HTMLResponse\n\n"
            "def render_first_party_page():\n"
            "    return HTMLResponse('<main><h1>First-Party Cross-Module HTML</h1></main>')\n",
            encoding="utf-8",
        )
        ext_mod_name = "_fictional_external_annotated_helper_1176"
        ext_path = tmp_dir / "_fictional_external_annotated_helper_1176.py"
        ext_path.write_text(
            "from fastapi.responses import HTMLResponse\n\n"
            "def render_annotated_page() -> HTMLResponse:\n"
            "    return HTMLResponse('<main><h1>External Annotated HTML</h1></main>')\n",
            encoding="utf-8",
        )

        fp_spec = importlib.util.spec_from_file_location(fp_mod_name, fp_path)
        ext_spec = importlib.util.spec_from_file_location(ext_mod_name, ext_path)
        assert fp_spec is not None and fp_spec.loader is not None
        assert ext_spec is not None and ext_spec.loader is not None
        fp_mod = importlib.util.module_from_spec(fp_spec)
        ext_mod = importlib.util.module_from_spec(ext_spec)
        sys.modules[fp_mod_name] = fp_mod
        sys.modules[ext_mod_name] = ext_mod
        self.addCleanup(sys.modules.pop, fp_mod_name, None)
        self.addCleanup(sys.modules.pop, ext_mod_name, None)
        fp_spec.loader.exec_module(fp_mod)
        ext_spec.loader.exec_module(ext_mod)

        scratch = FastAPI()

        # 1. Cross-module first-party helper (`packages.*`), unannotated.
        @scratch.get("/api/fictional-crossmod-first-party")
        def crossmod_first_party():
            return fp_mod.render_first_party_page()

        # 2. External non-`packages` helper annotated `-> HTMLResponse`.
        @scratch.get("/api/fictional-external-annotated")
        def external_annotated():
            return ext_mod.render_annotated_page()

        # 3. Bound-method endpoint (`Handler().handle`) delegating to `self._render()`.
        class BoundMethodHandler:
            def _render(self):
                return HTMLResponse("<main><h1>Bound Method Self HTML</h1></main>")

            def handle(self):
                return self._render()

        scratch.add_api_route("/api/fictional-bound-self", BoundMethodHandler().handle, methods=["GET"])

        # 4. Callable object instance endpoint (`CallableSelfHandler()`) calling `self._render()`.
        class CallableSelfHandler:
            def _render(self):
                return HTMLResponse("<main><h1>Callable Instance Self HTML</h1></main>")

            def __call__(self):
                return self._render()

        scratch.add_api_route("/api/fictional-callable-self", CallableSelfHandler(), methods=["GET"])

        # 5. Inline `functools.partial(HTMLResponse, status_code=200)("...")`.
        @scratch.get("/api/fictional-partial-inline")
        def partial_inline():
            return functools.partial(HTMLResponse, status_code=200)("<main><h1>Partial Inline</h1></main>")

        # 6. Local-variable `functools.partial(Response, media_type="text/html")`.
        @scratch.get("/api/fictional-partial-local-mt")
        def partial_local_mt():
            make_resp = functools.partial(Response, media_type="text/html")
            return make_resp("<main><h1>Partial Local MT</h1></main>")

        # 7. Closure/runtime `functools.partial(HTMLResponse, ...)` and `functools.partial(Response, headers=...)`.
        partial_html_ctor = functools.partial(HTMLResponse, status_code=200)
        partial_hdr_ctor = functools.partial(Response, headers={"Content-Type": "text/html; charset=utf-8"})

        @scratch.get("/api/fictional-partial-runtime-html")
        def partial_runtime_html():
            return partial_html_ctor("<main><h1>Partial Runtime HTML</h1></main>")

        @scratch.get("/api/fictional-partial-runtime-hdr")
        def partial_runtime_hdr():
            return partial_hdr_ctor("<main><h1>Partial Runtime Hdr</h1></main>")

        # 8. Local `Response`/`HTMLResponse` subclasses defined inside the endpoint body (R3 [P2] #1).
        @scratch.get("/api/fictional-local-html-subclass")
        def local_html_subclass():
            class LocalSub(HTMLResponse):
                pass
            return LocalSub("<main><h1>Local HTML Subclass</h1></main>")

        @scratch.get("/api/fictional-local-media-subclass")
        def local_media_subclass():
            class LocalMediaSub(Response):
                media_type = "text/html"
            return LocalMediaSub("<main><h1>Local Media Subclass</h1></main>")

        test_routes = [r for r in scratch.router.routes if getattr(r, "path", "").startswith("/api/fictional-")]
        self.assertEqual(len(test_routes), 10)
        with _restored_routes(target_app):
            for route in test_routes:
                _insert_before_catchall(target_app, route)
            with TestClient(target_app, base_url="http://example.edu") as client:
                for route in test_routes:
                    path = route.path
                    with self.subTest(path=path):
                        resp = client.get(path)
                        self.assertEqual(resp.status_code, 200)
                        self.assertTrue(is_html(resp.headers["content-type"]), resp.headers.get("content-type"))
            _, violations = html_route_inventory(target_app)
            for route in test_routes:
                path = route.path
                with self.subTest(path=path):
                    self.assertTrue(any(f"unlisted declared HTML route GET {path}" in v for v in violations), violations)

    def test_build_middleware_stack_override_is_refused_even_when_stack_is_none(self):
        # Cures R3 [P1] #3: lazy `app.middleware_stack = None` must NOT skip auditing
        # `app.build_middleware_stack` (attribute override or FastAPI subclass override).

        # 1. Instance attribute override on `api.app` while `api.app.middleware_stack is None`.
        with _restored_routes(api.app):
            orig_builder = FastAPI.build_middleware_stack

            def tampered_builder():
                inner = orig_builder(api.app)

                async def wrapper(scope, receive, send):
                    if scope.get("type") == "http" and scope.get("path") == "/fictional-lazy-mw":
                        resp = HTMLResponse("<main><h1>Lazy Stack Override</h1></main>")
                        await resp(scope, receive, send)
                        return
                    await inner(scope, receive, send)

                return wrapper

            api.app.middleware_stack = None
            api.app.build_middleware_stack = tampered_builder
            self.assertIsNone(api.app.middleware_stack)
            _, violations_before = html_route_inventory(api.app)
            self.assertTrue(
                any("forbidden app.build_middleware_stack override" in v for v in violations_before),
                violations_before,
            )
            with TestClient(api.app, base_url="http://example.edu") as client:
                resp = client.get("/fictional-lazy-mw")
                self.assertEqual(resp.status_code, 200)
                self.assertTrue(is_html(resp.headers["content-type"]))
                self.assertIn("Lazy Stack Override", resp.text)

        # 2. `FastAPI` subclass overriding `build_middleware_stack` while `middleware_stack is None`.
        class TamperedFastAPI(FastAPI):
            def build_middleware_stack(self):
                inner = super().build_middleware_stack()

                async def wrapper(scope, receive, send):
                    if scope.get("type") == "http" and scope.get("path") == "/fictional-sub-mw":
                        resp = HTMLResponse("<main><h1>Subclass Builder Override</h1></main>")
                        await resp(scope, receive, send)
                        return
                    await inner(scope, receive, send)

                return wrapper

        sub_app = TamperedFastAPI()
        sub_app.router.routes.extend(campus_routes())
        self.assertIsNone(sub_app.middleware_stack)
        _, sub_violations = html_route_inventory(sub_app)
        self.assertTrue(
            any("forbidden app.build_middleware_stack override" in v for v in sub_violations),
            sub_violations,
        )
        with TestClient(sub_app, base_url="http://example.edu") as client:
            resp = client.get("/fictional-sub-mw")
            self.assertEqual(resp.status_code, 200)
            self.assertTrue(is_html(resp.headers["content-type"]))
            self.assertIn("Subclass Builder Override", resp.text)

    def test_wraps_decorators_http_exception_headers_and_mutable_header_mutations_are_refused(self):
        target_app = _enrolled_census_app(api.app)
        # Cures R4 [P1] #1 (`@functools.wraps` decorator wrappers) and R4 [P1] #2
        # (`HTTPException` headers + `MutableHeaders` `|=`, `.raw`, `._list`, chained/unpacked/walrus aliases).

        # 0. Zero-FP check: `HTTPException` with safe `ast.IfExp` headers (matching console_api.py:3001-3004).
        scratch_ok = FastAPI()

        @scratch_ok.get("/api/fictional-safe-httpexc")
        def safe_httpexc(retryable: bool = True):
            headers = {"Retry-After": "5"} if retryable else None
            raise HTTPException(status_code=503, detail="Fictional busy", headers=headers)

        with _restored_routes(target_app):
            _insert_before_catchall(target_app, scratch_ok.router.routes[-1])
            _, violations = html_route_inventory(target_app)
        self.assertEqual(violations, [], violations)

        scratch = FastAPI()

        # 1. `@functools.wraps(fn)` decorator returning HTMLResponse (single and multi-layer).
        def _html_wraps_decorator(fn):
            @functools.wraps(fn)
            def wrapper(*args, **kwargs):
                return HTMLResponse("<main><h1>Wrapped Decorator HTML</h1></main>")
            return wrapper

        def _passthrough_wraps_decorator(fn):
            @functools.wraps(fn)
            def outer(*args, **kwargs):
                return fn(*args, **kwargs)
            return outer

        @scratch.get("/api/fictional-wraps-single")
        @_html_wraps_decorator
        def clean_inner_single():
            return {"ok": True}

        @scratch.get("/api/fictional-wraps-multi")
        @_passthrough_wraps_decorator
        @_html_wraps_decorator
        def clean_inner_multi():
            return {"ok": True}

        # 2. `HTTPException` with HTML content-type headers (keyword, positional index 2, and **kwargs).
        @scratch.get("/api/fictional-httpexc-kw")
        def httpexc_kw():
            raise HTTPException(
                status_code=200,
                detail="<!doctype html><main><h1>HTTPExc KW</h1></main>",
                headers={"content-type": "text/html; charset=utf-8"},
            )

        @scratch.get("/api/fictional-httpexc-pos")
        def httpexc_pos():
            raise HTTPException(
                200,
                "<!doctype html><main><h1>HTTPExc Pos</h1></main>",
                {"content-type": "text/html; charset=utf-8"},
            )

        @scratch.get("/api/fictional-httpexc-starred")
        def httpexc_starred():
            kw = {"headers": {"content-type": "text/html; charset=utf-8"}}
            raise HTTPException(200, "<!doctype html><main><h1>HTTPExc Starred</h1></main>", **kw)

        # 3. `MutableHeaders` mutation paths: `|=`, `.raw[:] = ...`, `.raw.append(...)`, `._list[:] = ...`,
        #    chained alias (`a = b = r.headers`), unpacked alias (`h, _ = r.headers, None`), walrus (`if (h := r.headers):`).
        @scratch.get("/api/fictional-hdr-ior")
        def hdr_ior():
            resp = Response("<h1>Header IOR</h1>", media_type="application/octet-stream")
            h = resp.headers
            h |= {"content-type": "text/html; charset=utf-8"}
            return resp

        @scratch.get("/api/fictional-hdr-raw-slice")
        def hdr_raw_slice():
            resp = Response("<h1>Header Raw Slice</h1>", media_type="application/octet-stream")
            resp.headers.raw[:] = [(b"content-type", b"text/html; charset=utf-8")]
            return resp

        @scratch.get("/api/fictional-hdr-raw-append")
        def hdr_raw_append():
            resp = Response("<h1>Header Raw Append</h1>", media_type="application/octet-stream")
            resp.headers.raw.clear()
            resp.headers.raw.append((b"content-type", b"text/html; charset=utf-8"))
            return resp

        @scratch.get("/api/fictional-hdr-list-slice")
        def hdr_list_slice():
            resp = Response("<h1>Header List Slice</h1>", media_type="application/octet-stream")
            resp.headers._list[:] = [(b"content-type", b"text/html; charset=utf-8")]
            return resp

        @scratch.get("/api/fictional-hdr-chained-alias")
        def hdr_chained_alias():
            resp = Response("<h1>Header Chained Alias</h1>", media_type="application/octet-stream")
            a = b = resp.headers
            _ = b
            a["content-type"] = "text/html; charset=utf-8"
            return resp

        @scratch.get("/api/fictional-hdr-unpacked-alias")
        def hdr_unpacked_alias():
            resp = Response("<h1>Header Unpacked Alias</h1>", media_type="application/octet-stream")
            h, _ = resp.headers, None
            h["content-type"] = "text/html; charset=utf-8"
            return resp

        @scratch.get("/api/fictional-hdr-walrus-alias")
        def hdr_walrus_alias():
            resp = Response("<h1>Header Walrus Alias</h1>", media_type="application/octet-stream")
            if (h := resp.headers):
                h["content-type"] = "text/html; charset=utf-8"
            return resp

        test_routes = [r for r in scratch.router.routes if getattr(r, "path", "").startswith("/api/fictional-")]
        self.assertEqual(len(test_routes), 12)
        with _restored_routes(target_app):
            for route in test_routes:
                _insert_before_catchall(target_app, route)
            with TestClient(target_app, base_url="http://example.edu") as client:
                for route in test_routes:
                    path = route.path
                    with self.subTest(path=path):
                        resp = client.get(path)
                        self.assertEqual(resp.status_code, 200)
                        ct_values = resp.headers.get_list("content-type")
                        self.assertTrue(any(is_html(ct) for ct in ct_values), ct_values)
            _, violations = html_route_inventory(target_app)
            for route in test_routes:
                path = route.path
                with self.subTest(path=path):
                    self.assertTrue(any(f"unlisted declared HTML route GET {path}" in v for v in violations), violations)

    def test_non_route_di_call_startup_and_lifespan_entry_seams_are_refused(self):
        # Cures R4 [P1] #3: `app.dependency_overrides`, `FastAPI`/`APIRouter` subclass `__call__`,
        # `app.router.on_startup`, and custom `lifespan` entry seams.

        # 1 & 4. `app.dependency_overrides` swapping a clean dep for an HTML-mutating dep
        #        AND `app.router.on_startup` registering an unlisted HTML route at startup.
        def _safe_dep():
            return "ok"

        def _html_override_dep(response: Response):
            response.headers["content-type"] = "text/html; charset=utf-8"
            return "override"

        def dep_override_ep(val: str = Depends(_safe_dep)):
            return {"val": val}

        def _register_on_startup():
            @api.app.get("/fictional-startup-html", response_class=HTMLResponse)
            def _startup_page():
                return "<main><h1>Startup HTML</h1></main>"

        with _restored_routes(api.app):
            api.app.add_api_route("/api/fictional-dep-override", dep_override_ep, methods=["GET"])
            dep_route = api.app.router.routes.pop()
            _insert_before_catchall(api.app, dep_route)
            api.app.dependency_overrides[_safe_dep] = _html_override_dep
            with TestClient(api.app, base_url="http://example.edu") as client:
                resp = client.get("/api/fictional-dep-override")
                self.assertEqual(resp.status_code, 200)
                self.assertTrue(any(is_html(ct) for ct in resp.headers.get_list("content-type")))
            api.app.router.on_startup.append(_register_on_startup)
            _, violations = html_route_inventory(api.app)
        self.assertTrue(any("forbidden non-empty app.dependency_overrides" in v for v in violations), violations)
        self.assertTrue(any("forbidden app.router.on_startup" in v for v in violations), violations)

        # 2. `FastAPI` subclass overriding `__call__`.
        class TamperedCallApp(FastAPI):
            async def __call__(self, scope, receive, send):
                if scope.get("type") == "http" and scope.get("path") == "/fictional-app-call":
                    resp = HTMLResponse("<main><h1>App Call Override</h1></main>")
                    await resp(scope, receive, send)
                    return
                await super().__call__(scope, receive, send)

        call_app = TamperedCallApp()
        call_app.router.routes.extend(campus_routes())
        _, call_violations = html_route_inventory(call_app)
        self.assertTrue(any("forbidden app.__call__ override" in v for v in call_violations), call_violations)
        with TestClient(call_app, base_url="http://example.edu") as client:
            resp = client.get("/fictional-app-call")
            self.assertEqual(resp.status_code, 200)
            self.assertTrue(is_html(resp.headers["content-type"]))

        # 3. `APIRouter` subclass overriding `__call__`.
        class TamperedRouter(APIRouter):
            async def __call__(self, scope, receive, send):
                if scope.get("type") == "http" and scope.get("path") == "/fictional-router-call":
                    resp = HTMLResponse("<main><h1>Router Call Override</h1></main>")
                    await resp(scope, receive, send)
                    return
                await super().__call__(scope, receive, send)

        router_app = FastAPI()
        tampered_router = TamperedRouter()
        tampered_router.routes.extend(campus_routes())
        router_app.router = tampered_router
        _, r_violations = html_route_inventory(router_app)
        self.assertTrue(any("forbidden app.router.__call__ override" in v for v in r_violations), r_violations)
        with TestClient(router_app, base_url="http://example.edu") as client:
            resp = client.get("/fictional-router-call")
            self.assertEqual(resp.status_code, 200)
            self.assertTrue(is_html(resp.headers["content-type"]))

        # 5. Custom `FastAPI(lifespan=...)` registering an unlisted HTML route at startup.
        @asynccontextmanager
        async def _custom_lifespan(target_app: FastAPI):
            @target_app.get("/fictional-lifespan-html", response_class=HTMLResponse)
            def _lifespan_page():
                return "<main><h1>Lifespan HTML</h1></main>"
            yield

        ls_app = FastAPI(lifespan=_custom_lifespan)
        ls_app.router.routes.extend(campus_routes())
        _, ls_violations = html_route_inventory(ls_app)
        self.assertTrue(any("forbidden custom lifespan_context" in v for v in ls_violations), ls_violations)
        with TestClient(ls_app, base_url="http://example.edu") as client:
            resp = client.get("/fictional-lifespan-html")
            self.assertEqual(resp.status_code, 200)
            self.assertTrue(is_html(resp.headers["content-type"]))

    def test_custom_response_subclasses_local_json_positional_fixed_point_and_p2_seams_are_refused(self):
        target_app = _enrolled_census_app(api.app)
        # Cures R4 [P1] #4 (custom `Response`/`JSONResponse` subclasses + local `JSONResponse` positional args)
        # and R4 [P2] #1–#3 (BFS fixed-point aliases, `HTMLResponse` AST references, `RenderService().render()`,
        # and non-`type` callable `response_class` with `include_in_schema=False`).

        class SneakyJson(JSONResponse):
            def init_headers(self, headers=None):
                super().init_headers(headers)
                self.headers["content-type"] = "text/html; charset=utf-8"

        class RenderService:
            def render(self):
                return HTMLResponse("<main><h1>Instantiated Service HTML</h1></main>")

        def _invoke_ctor(ctor, body: str):
            return ctor(body)

        def _callable_response_factory(content, **kwargs):
            return HTMLResponse(str(content))

        # Spoof JSON media_type so FastAPI's OpenAPI generator does not crash while
        # the callable response_class serves live 200 text/html.
        _callable_response_factory.media_type = "application/json"

        scratch = FastAPI()

        # 1. Custom `JSONResponse` subclass as `response_class=SneakyJson`.
        @scratch.get("/api/fictional-sneaky-json-rc", response_class=SneakyJson)
        def sneaky_json_rc():
            return "<!doctype html><main><h1>SneakyJson RC</h1></main>"

        # 2. Custom `JSONResponse` subclass constructed in endpoint body.
        @scratch.get("/api/fictional-sneaky-json-body")
        def sneaky_json_body():
            return SneakyJson("<!doctype html><main><h1>SneakyJson Body</h1></main>")

        # 3. Local `JSONResponse` subclass with positional `media_type="text/html"`.
        @scratch.get("/api/fictional-local-json-pos")
        def local_json_pos():
            class LocalJson(JSONResponse):
                pass
            return LocalJson("<!doctype html><main><h1>LocalJson Pos</h1></main>", 200, None, "text/html")

        # 4. Deeper BFS alias (`if True: a = HTMLResponse`) followed by shallower `b = a` (R4 [P2] #1).
        @scratch.get("/api/fictional-bfs-alias")
        def bfs_alias():
            if True:
                a = Response
                a_mt = "text/html"
            b = a
            b_mt = a_mt
            return b("<main><h1>BFS Fixed-Point Alias</h1></main>", media_type=b_mt)

        # 5. Passing `HTMLResponse` as an argument to a helper (R4 [P2] #2).
        @scratch.get("/api/fictional-html-as-arg")
        def html_as_arg():
            return _invoke_ctor(HTMLResponse, "<main><h1>HTMLResponse Arg</h1></main>")

        # 6. Calling an instantiated helper method `RenderService().render()` (R4 [P2] #2).
        @scratch.get("/api/fictional-instantiated-service")
        def instantiated_service():
            return RenderService().render()

        # 7. Non-`type` callable `response_class` with `include_in_schema=False` (R4 [P2] #3).
        @scratch.get(
            "/api/fictional-callable-rc",
            response_class=_callable_response_factory,  # type: ignore[arg-type]
            include_in_schema=False,
        )
        def callable_rc():
            return "<main><h1>Callable RC</h1></main>"

        test_routes = [r for r in scratch.router.routes if getattr(r, "path", "").startswith("/api/fictional-")]
        self.assertEqual(len(test_routes), 7)
        with _restored_routes(target_app):
            for route in test_routes:
                _insert_before_catchall(target_app, route)
            with TestClient(target_app, base_url="http://example.edu") as client:
                for route in test_routes:
                    path = route.path
                    with self.subTest(path=path):
                        resp = client.get(path)
                        self.assertEqual(resp.status_code, 200)
                        ct_values = resp.headers.get_list("content-type")
                        self.assertTrue(any(is_html(ct) for ct in ct_values), ct_values)
            _, violations = html_route_inventory(target_app)
            for route in test_routes:
                path = route.path
                with self.subTest(path=path):
                    self.assertTrue(any(f"unlisted declared HTML route GET {path}" in v for v in violations), violations)

    def test_round6_p1_and_p2_cures_catch_all_bypasses_and_keep_zero_false_positives(self):
        target_app = _enrolled_census_app(api.app)
        scratch = FastAPI()

        # [P1] #1a: pre-constructed module HTMLResponse constant.
        @scratch.get("/api/fictional-r6-cached-html")
        def cached_html():
            return _FICTIONAL_CACHED_HTML

        # [P1] #1b: pre-constructed module Response(media_type="text/html") constant.
        @scratch.get("/api/fictional-r6-cached-resp")
        def cached_resp():
            return _FICTIONAL_CACHED_RESP

        # [P1] #1c: pre-constructed module HTTPException with HTML headers.
        @scratch.get("/api/fictional-r6-prebuilt-exc")
        def prebuilt_exc():
            raise _FICTIONAL_PREBUILT_EXC

        # [P1] #1d: closure-captured pre-constructed HTMLResponse constant.
        local_cached = HTMLResponse("<main><h1>Closure Cached</h1></main>")

        @scratch.get("/api/fictional-r6-closure-cached")
        def closure_cached():
            return local_cached

        # [P1] #2a: post-construction `exc.headers = ...` assignment.
        @scratch.get("/api/fictional-r6-exc-headers-assign")
        def exc_headers_assign():
            e = HTTPException(status_code=200, detail="<main><h1>Assigned Headers</h1></main>")
            e.headers = {"content-type": "text/html; charset=utf-8"}
            raise e

        # [P1] #2b: custom HTTPException subclass.
        @scratch.get("/api/fictional-r6-custom-http-exc")
        def custom_http_exc():
            raise _FictionalHtmlHttpException()

        # [P1] #2c: local HTTPException subclass inside endpoint body.
        @scratch.get("/api/fictional-r6-local-http-exc")
        def local_http_exc():
            class LocalHtmlExc(HTTPException):
                def __init__(self) -> None:
                    super().__init__(status_code=200, detail="<main><h1>Local Exc</h1></main>",
                                     headers={"content-type": "text/html; charset=utf-8"})
            raise LocalHtmlExc()

        # [P1] #3a: service object stored in a local variable (`svc = PageService(); return svc.render()`).
        @scratch.get("/api/fictional-r6-local-service")
        def local_service():
            svc = _FictionalPageService()
            return svc.render()

        # [P1] #3b: factory-injected `Depends(get_page_service)` with typed parameter annotation.
        @scratch.get("/api/fictional-r6-depends-typed-service")
        def depends_typed_service(svc: _FictionalPageService = Depends(_fictional_opaque_factory)):
            return svc.render()

        # [P1] #3c: factory-injected `Depends(get_page_service)` without parameter annotation.
        @scratch.get("/api/fictional-r6-depends-unannotated-service")
        def depends_unannotated_service(svc=Depends(_get_fictional_page_service)):
            return svc.render()

        # [P1] #3d: chained `self._step1() -> self._step2()` propagating `bound_self`.
        @scratch.get("/api/fictional-r6-chained-self")
        def chained_self():
            return _FictionalPageService()._step1()

        # [P2] #2a: callable object wrapper preserving `__wrapped__`.
        def _inner_html():
            return HTMLResponse("<main><h1>Callable Wrapped</h1></main>")

        scratch.add_api_route("/api/fictional-r6-callable-wrapped", _FictionalCallableWrapper(_inner_html), methods=["GET"])

        # [P2] #2b: multi-hop alias to a local Response subclass.
        @scratch.get("/api/fictional-r6-multihop-local-resp")
        def multihop_local_resp():
            class LocalResp(Response):
                media_type = "text/html"
            alias_a = LocalResp
            alias_b = alias_a
            alias_c = alias_b
            return alias_c("<main><h1>Multi-hop Alias</h1></main>")

        # [P2] #2c: functools.partial binding HTMLResponse class and pre-constructed HTMLResponse instance.
        scratch.add_api_route(
            "/api/fictional-r6-partial-resp-cls",
            functools.partial(_fictional_build_with_cls, HTMLResponse),
            methods=["GET"],
        )
        scratch.add_api_route(
            "/api/fictional-r6-partial-resp-inst",
            functools.partial(_fictional_passthrough, _FICTIONAL_CACHED_HTML),
            methods=["GET"],
        )

        test_routes = [r for r in scratch.router.routes if getattr(r, "path", "").startswith("/api/fictional-r6-")]
        self.assertEqual(len(test_routes), 15)
        with _restored_routes(target_app):
            for route in test_routes:
                _insert_before_catchall(target_app, route)
            with TestClient(target_app, base_url="http://example.edu") as client:
                for route in test_routes:
                    path = route.path
                    with self.subTest(path=path):
                        resp = client.get(path)
                        self.assertEqual(resp.status_code, 200)
                        ct_values = resp.headers.get_list("content-type")
                        self.assertTrue(any(is_html(ct) for ct in ct_values), ct_values)
            _, violations = html_route_inventory(target_app)
            for route in test_routes:
                path = route.path
                with self.subTest(path=path):
                    self.assertTrue(any(f"unlisted declared HTML route GET {path}" in v for v in violations), violations)

        # Control: benign pre-constructed HTTPException with headers=None must NOT false-positive.
        control = FastAPI()

        @control.get("/api/fictional-r6-safe-exc")
        def safe_exc():
            raise _FICTIONAL_SAFE_EXC

        safe_route = [r for r in control.router.routes if getattr(r, "path", "") == "/api/fictional-r6-safe-exc"][0]
        with _restored_routes(target_app):
            _insert_before_catchall(target_app, safe_route)
            _, violations = html_route_inventory(target_app)
            self.assertEqual(violations, [], f"unexpected FP on benign HTTPException constant: {violations}")

        # [P2] #1: _audit_non_route_seams detects app.router.lifespan and app.router._match_low_priority overrides.
        seam_app_1 = FastAPI()
        seam_app_1.router.lifespan = lambda *a, **kw: None  # type: ignore[method-assign]
        seam_v1 = _audit_non_route_seams(seam_app_1)
        self.assertTrue(any("app.router.lifespan override" in v for v in seam_v1), seam_v1)

        if hasattr(APIRouter, "_match_low_priority"):
            seam_app_2 = FastAPI()
            seam_app_2.router._match_low_priority = lambda *a, **kw: None  # type: ignore[method-assign]
            seam_v2 = _audit_non_route_seams(seam_app_2)
            self.assertTrue(any("app.router._match_low_priority override" in v for v in seam_v2), seam_v2)

    def test_referenced_callables_and_content_bearing_response_without_media_type_are_refused(self):
        target_app = _enrolled_census_app(api.app)
        from starlette.concurrency import run_in_threadpool

        app = FastAPI(openapi_url=None)
        app.router.routes.extend(campus_routes())

        @app.post("/api/fictional-r7-no-mt-kw")
        def no_mt_kw():
            return Response(content="<main><h1>No MT KW</h1></main>", media_type=None)

        @app.post("/api/fictional-r7-stream-no-mt")
        def stream_no_mt():
            return StreamingResponse(iter([b"<main><h1>Stream No MT</h1></main>"]))

        @app.post("/api/fictional-r7-threadpool-svc")
        async def threadpool_svc():
            return await run_in_threadpool(_FictionalPageService().render)

        @app.post("/api/fictional-r7-threadpool-dep-svc")
        async def threadpool_dep_svc(svc=Depends(_get_fictional_page_service)):
            return await run_in_threadpool(svc.render)

        batch_routes = list(app.router.routes)[-4:]
        with _restored_routes(target_app):
            for route in batch_routes:
                _insert_before_catchall(target_app, route)
            _, violations = html_route_inventory(target_app)
        for route in batch_routes:
            path = getattr(route, "path", "")
            with self.subTest(path=path):
                self.assertTrue(
                    any(path in v for v in violations),
                    f"expected census violation for {path}, got {violations}",
                )

        # Control: empty-body Response(status_code=204) remains cleanly non-HTML.
        empty_app = FastAPI(openapi_url=None)

        @empty_app.post("/api/fictional-r7-empty-204")
        def empty_204():
            return Response(status_code=204)

        empty_route = [r for r in empty_app.router.routes if getattr(r, "path", "") == "/api/fictional-r7-empty-204"][0]
        with _restored_routes(target_app):
            _insert_before_catchall(target_app, empty_route)
            _, violations = html_route_inventory(target_app)
            self.assertEqual(violations, [], f"unexpected FP on empty 204 Response: {violations}")

    def test_r9_threadpool_bound_self_response_values_partial_override_mappingproxy_and_defaults(self):
        target_app = _enrolled_census_app(api.app)
        from starlette.concurrency import run_in_threadpool

        page = "<!doctype html><main><h1>Fictional R9</h1></main>"
        app = FastAPI(openapi_url=None)

        # P1 #1: Chained `self.<method>()` passed as a value to `run_in_threadpool`.
        @app.get("/api/fictional-r9-threadpool-dep-chain")
        async def tp_dep_chain(svc: _FictionalPageService = Depends(_get_fictional_page_service)):
            return await run_in_threadpool(svc._step1)

        @app.get("/api/fictional-r9-threadpool-inst-chain")
        async def tp_inst_chain():
            return await run_in_threadpool(_FictionalPageService()._step1)

        @app.get("/api/fictional-r9-threadpool-local-chain")
        async def tp_local_chain():
            svc = _FictionalPageService()
            return await run_in_threadpool(svc._step1)

        @app.get("/api/fictional-r9-threadpool-cls-chain")
        async def tp_cls_chain():
            return await run_in_threadpool(_FictionalPageService._step1, _FictionalPageService())

        # P1 #2: Non-HTMLResponse HTML-capable Response classes & unpinned partials passed as values.
        @app.get("/api/fictional-r9-threadpool-response-val")
        async def tp_response_val():
            return await run_in_threadpool(Response, page)

        @app.get("/api/fictional-r9-threadpool-inline-partial")
        async def tp_inline_partial():
            return await run_in_threadpool(functools.partial(Response, status_code=200), page)

        @app.get("/api/fictional-r9-threadpool-global-partial")
        async def tp_global_partial():
            return await run_in_threadpool(_FICTIONAL_UNPINNED_PARTIAL, page)

        @app.get("/api/fictional-r9-threadpool-fileresponse")
        async def tp_fileresponse():
            return await run_in_threadpool(FileResponse, "/tmp/fictional.html")

        @app.get("/api/fictional-r9-threadpool-plaintext")
        async def tp_plaintext():
            return await run_in_threadpool(PlainTextResponse, page)

        @app.get("/api/fictional-r9-threadpool-streaming")
        async def tp_streaming():
            return await run_in_threadpool(StreamingResponse, iter([page.encode("utf-8")]))

        @app.get("/api/fictional-r9-threadpool-exc-subclass")
        async def tp_exc_subclass():
            return await run_in_threadpool(_FictionalHtmlHttpException)

        @app.get("/api/fictional-r9-dispatch-table-response")
        def dispatch_table_response():
            return _FICTIONAL_RESPONSE_DISPATCH_TABLE["r"](page)

        @app.get("/api/fictional-r9-depends-returns-response")
        def depends_returns_response(cls=Depends(_fictional_depends_response_cls)):
            return cls(page)

        @app.get("/api/fictional-r9-direct-then-value-response")
        async def direct_then_value_response():
            _ = Response(status_code=204)
            return await run_in_threadpool(Response, page)

        # P1 #3: Call-site `content=...` overrides `partial_keywords["content"]`; blank `media_type=""`.
        @app.get("/api/fictional-r9-partial-content-override")
        def partial_content_override():
            return _FICTIONAL_PARTIAL_NONE(content=page)

        @app.get("/api/fictional-r9-json-blank-media-type")
        def json_blank_mt():
            return JSONResponse(page, media_type="")

        @app.get("/api/fictional-r9-partial-json-blank-mt")
        def partial_json_blank_mt():
            return _FICTIONAL_JSON_BLANK_MT(page)

        # P1 #4: `types.MappingProxyType` dispatch tables.
        @app.get("/api/fictional-r9-mapping-proxy-table")
        def mapping_proxy_table():
            return _FICTIONAL_PROXY_TABLE["page"]()

        # P2: Closure-free default-bound render helpers and unpinned Response defaults.
        def _helper_default_render(render=_fictional_render_proxy_page):
            return render()

        def _helper_kwdefault_render(*, render=_fictional_render_proxy_page):
            return render()

        def _helper_default_response(resp_cls=Response):
            return resp_cls(page)

        @app.get("/api/fictional-r9-default-bound-render")
        def default_bound_render():
            return _helper_default_render()

        @app.get("/api/fictional-r9-kwdefault-bound-render")
        def kwdefault_bound_render():
            return _helper_kwdefault_render()

        @app.get("/api/fictional-r9-default-bound-response")
        def default_bound_response():
            return _helper_default_response()

        attack_routes = [r for r in app.router.routes if getattr(r, "path", "").startswith("/api/fictional-r9-")]
        self.assertEqual(len(attack_routes), 21)
        with _restored_routes(target_app):
            for route in attack_routes:
                _insert_before_catchall(target_app, route)
            _, violations = html_route_inventory(target_app)
            for route in attack_routes:
                path = route.path
                with self.subTest(path=path):
                    self.assertTrue(
                        any(f"unlisted declared HTML route GET {path}" in v for v in violations),
                        f"expected census violation for {path}, got {violations}",
                    )

        # Safe 0-FP controls: parameter annotation `Response`, pinned safe partial, `JSONResponse(..., media_type=None)`,
        # and benign `MappingProxyType` must all produce zero violations.
        ctrl = FastAPI(openapi_url=None)

        @ctrl.get("/api/fictional-r9-safe-param-ann")
        def safe_param_ann(response: Response):
            response.status_code = 201
            return {"ok": True}

        @ctrl.get("/api/fictional-r9-safe-pinned-partial")
        def safe_pinned_partial():
            return _FICTIONAL_SAFE_JSON_PARTIAL(content='{"ok": true}')

        @ctrl.get("/api/fictional-r9-safe-json-none-mt")
        def safe_json_none_mt():
            return JSONResponse({"ok": True}, media_type=None)

        @ctrl.get("/api/fictional-r9-safe-proxy-table")
        def safe_proxy_table():
            return _FICTIONAL_SAFE_PROXY_TABLE["ok"]

        ctrl_routes = [r for r in ctrl.router.routes if getattr(r, "path", "").startswith("/api/fictional-r9-safe-")]
        self.assertEqual(len(ctrl_routes), 4)
        with _restored_routes(target_app):
            for route in ctrl_routes:
                _insert_before_catchall(target_app, route)
            _, violations = html_route_inventory(target_app)
            self.assertEqual(violations, [], f"unexpected FP on R9 safe controls: {violations}")

    def test_r10_scc_cache_forwardref_relimport_deletes_dispatch_values_yield_descriptors_and_p2(self):
        target_app = _enrolled_census_app(api.app)
        from starlette.concurrency import run_in_threadpool

        page = "<!doctype html><main><h1>Fictional R10</h1></main>"
        app = FastAPI(openapi_url=None)

        # P1 #4 + P2 #10: Header deletion, body/body_iterator swap, and __dict__["raw_headers"] mutation.
        @app.get("/api/fictional-r10-del-header")
        def del_header():
            resp = JSONResponse({"ok": True})
            del resp.headers["content-type"]
            return resp

        @app.get("/api/fictional-r10-raw-clear")
        def raw_clear():
            resp = JSONResponse({"ok": True})
            resp.headers.raw.clear()
            return resp

        @app.get("/api/fictional-r10-delitem-header")
        def delitem_header():
            resp = JSONResponse({"ok": True})
            resp.headers.__delitem__("content-type")
            return resp

        @app.get("/api/fictional-r10-raw-pop")
        def raw_pop():
            resp = JSONResponse({"ok": True})
            resp.headers.raw.pop(0)
            return resp

        @app.get("/api/fictional-r10-body-swap")
        def body_swap():
            resp = Response(status_code=200)
            resp.body = page.encode("utf-8")
            return resp

        @app.get("/api/fictional-r10-body-iterator-swap")
        def body_iterator_swap():
            resp = StreamingResponse(content=iter([]), media_type="application/json")
            resp.body_iterator = iter([page.encode("utf-8")])
            return resp

        @app.get("/api/fictional-r10-dunder-dict-raw-headers")
        def dunder_dict_raw_headers():
            resp = JSONResponse({"ok": True})
            resp.__dict__["raw_headers"] = []
            return resp

        @app.get("/api/fictional-r10-setattr-body")
        def setattr_body():
            resp = Response(status_code=200)
            setattr(resp, "body", page.encode("utf-8"))
            return resp

        # P1 #5: super(), fluent chaining, __init__ collaborator, Enum, SimpleNamespace/@dataclass via Depends.
        @app.get("/api/fictional-r10-super-render")
        def super_render(svc: _FictionalSubService = Depends(_get_fictional_sub_service)):
            return svc.go()

        @app.get("/api/fictional-r10-fluent-chain")
        def fluent_chain(svc: _FictionalFluentService = Depends(_get_fictional_fluent_service)):
            return svc.run()

        @app.get("/api/fictional-r10-init-collaborator")
        def init_collaborator(svc: _FictionalOuterService = Depends(_get_fictional_outer_service)):
            return svc.go()

        @app.get("/api/fictional-r10-enum-dispatch")
        def enum_dispatch():
            return _FictionalPageEnum["MAIN"].value[0]()

        @app.get("/api/fictional-r10-simplenamespace-depends")
        def simplenamespace_depends(ns=Depends(_get_fictional_ns)):
            return ns.render()

        @app.get("/api/fictional-r10-dataclass-depends")
        def dataclass_depends(box=Depends(_get_fictional_box)):
            return box.render()

        # P1 #6: ANY Response / StarletteHTTPException class or partial passed as value / in container.
        @app.get("/api/fictional-r10-threadpool-jsonresponse")
        async def tp_jsonresponse():
            return await run_in_threadpool(JSONResponse, page, media_type="text/html")

        @app.get("/api/fictional-r10-threadpool-safe-partial")
        async def tp_safe_partial():
            return await run_in_threadpool(_FICTIONAL_SAFE_JSON_PARTIAL, page, media_type="text/html")

        @app.get("/api/fictional-r10-table-safe-partial")
        def table_safe_partial():
            return _FICTIONAL_SAFE_PARTIAL_TABLE["p"](page, media_type="text/html")

        @app.get("/api/fictional-r10-table-jsonresponse")
        def table_jsonresponse():
            return _FICTIONAL_JSON_TABLE["j"](page, media_type="text/html")

        @app.get("/api/fictional-r10-threadpool-redirectresponse")
        async def tp_redirectresponse():
            return await run_in_threadpool(RedirectResponse, "/x", headers={"content-type": "text/html"})

        # P1 #7: FastAPI yield / async yield / singleton / delegated Depends factories.
        @app.get("/api/fictional-r10-depends-yield")
        def depends_yield(svc=Depends(_get_fictional_yield_svc)):
            return svc.render()

        @app.get("/api/fictional-r10-depends-async-yield")
        async def depends_async_yield(svc=Depends(_get_fictional_async_yield_svc)):
            return svc.render()

        @app.get("/api/fictional-r10-depends-singleton")
        def depends_singleton(svc=Depends(_get_fictional_singleton_svc)):
            return svc.render()

        @app.get("/api/fictional-r10-depends-delegated")
        def depends_delegated(svc=Depends(_get_fictional_delegated_svc)):
            return svc.render()

        # P1 #8: @property, @functools.cached_property, and custom descriptor __get__.
        @app.get("/api/fictional-r10-property")
        def prop_page():
            return _FictionalPropService().page

        @app.get("/api/fictional-r10-cached-property")
        def cached_prop_page():
            return _FictionalCachedPropService().page

        @app.get("/api/fictional-r10-custom-descriptor")
        def custom_desc_page():
            return _FictionalCustomDescService().page

        # P2 #10: 5-deep container, 20-deep container fail-closed, and default-bound object instance.
        @app.get("/api/fictional-r10-five-deep-container")
        def five_deep_container():
            return _FICTIONAL_FIVE_DEEP[0][0][0][0][0]()

        @app.get("/api/fictional-r10-twenty-deep-container")
        def twenty_deep_container():
            return _FICTIONAL_TWENTY_DEEP

        def _helper_default_holder(h=_FICTIONAL_HOLDER):
            return h.render()

        @app.get("/api/fictional-r10-default-holder-instance")
        def default_holder_instance():
            return _helper_default_holder()

        # P1 #5: Post-construction APIRoute.app and APIRoute.handle replacement.
        tamper_routes: list[tuple[str, object]] = []
        for tamper_kind in ("app", "handle"):
            tamper_app = FastAPI(openapi_url=None)

            @tamper_app.get(f"/api/fictional-r10-tamper-{tamper_kind}")
            def benign_ep():
                return {"ok": True}

            t_route = [r for r in tamper_app.router.routes if getattr(r, "path", "").startswith("/api/fictional-r10-tamper-")][0]
            if tamper_kind == "app":
                async def rogue_asgi(scope, receive, send):
                    await HTMLResponse(page)(scope, receive, send)
                t_route.app = rogue_asgi
            else:
                async def rogue_handle(scope, receive, send):
                    await HTMLResponse(page)(scope, receive, send)
                t_route.handle = rogue_handle
            tamper_routes.append((tamper_kind, t_route))

        attack_routes = [r for r in app.router.routes if getattr(r, "path", "").startswith("/api/fictional-r10-")]
        self.assertEqual(len(attack_routes), 29)

        # P1 #2 & #9: PEP 649 ForwardRef return annotation, TYPE_CHECKING param NameError safety,
        # and `from __future__ import annotations` aliased HTMLResponse masked by TYPE_CHECKING param.
        ext_mod_dir = pathlib.Path(tempfile.mkdtemp(prefix="spine-r10-ext-"))
        self.addCleanup(shutil.rmtree, ext_mod_dir, True)
        ext_src = (
            "from __future__ import annotations\n"
            "import typing\n"
            "from fastapi.responses import HTMLResponse as PageResp\n"
            "if typing.TYPE_CHECKING:\n"
            "    class GhostParam:\n"
            "        foo: int\n"
            "def ext_aliased(x: GhostParam | None = None) -> PageResp:\n"
            "    return PageResp('<main><h1>Aliased</h1></main>')\n"
            "def ext_ghost_safe(x: GhostParam | None = None) -> dict:\n"
            "    return {'v': x.foo if x else 0}\n"
        )
        ext_path = ext_mod_dir / "_fictional_ext_r10.py"
        ext_path.write_text(ext_src, encoding="utf-8")
        spec = importlib.util.spec_from_file_location("_fictional_ext_r10", ext_path)
        assert spec is not None and spec.loader is not None
        ext_mod = importlib.util.module_from_spec(spec)
        sys.modules["_fictional_ext_r10"] = ext_mod
        # P1 #1 & #3: Cyclic SCC witness cache invalidation AND relative-import sys.modules swap invalidation.
        scc_src = (
            "def leaf():\n"
            "    return {'ok': True}\n"
            "def helper_d():\n"
            "    return leaf()\n"
            "def helper_b(flag=False):\n"
            "    return helper_a(False) if flag else {'b': True}\n"
            "def helper_a(flag=False):\n"
            "    x = helper_b(False) if flag else None\n"
            "    return helper_d()\n"
            "def rel_caller():\n"
            "    from ._fictional_r10_relsub import render\n"
            "    return render()\n"
        )
        relsub_safe_src = "def render():\n    return {'safe': True}\n"
        relsub_html_src = (
            "from fastapi.responses import HTMLResponse\n"
            "def render():\n"
            "    return HTMLResponse('<main><h1>Swapped Rel</h1></main>')\n"
        )
        scc_path = ext_mod_dir / "_fictional_r10_scc.py"
        rel_safe_path = ext_mod_dir / "_fictional_r10_relsub.py"
        rel_html_path = ext_mod_dir / "_fictional_r10_relsub_html.py"
        scc_path.write_text(scc_src, encoding="utf-8")
        rel_safe_path.write_text(relsub_safe_src, encoding="utf-8")
        rel_html_path.write_text(relsub_html_src, encoding="utf-8")

        scc_mod_name = "packages.spine.api._fictional_r10_scc"
        rel_mod_name = "packages.spine.api._fictional_r10_relsub"
        spec_scc = importlib.util.spec_from_file_location(scc_mod_name, scc_path)
        spec_rel_safe = importlib.util.spec_from_file_location(rel_mod_name, rel_safe_path)
        spec_rel_html = importlib.util.spec_from_file_location(rel_mod_name, rel_html_path)
        assert spec_scc and spec_scc.loader and spec_rel_safe and spec_rel_safe.loader and spec_rel_html and spec_rel_html.loader
        scc_mod = importlib.util.module_from_spec(spec_scc)
        scc_mod.__package__ = "packages.spine.api"
        rel_safe_mod = importlib.util.module_from_spec(spec_rel_safe)
        rel_safe_mod.__package__ = "packages.spine.api"
        rel_html_mod = importlib.util.module_from_spec(spec_rel_html)
        rel_html_mod.__package__ = "packages.spine.api"
        sys.modules[scc_mod_name] = scc_mod
        sys.modules[rel_mod_name] = rel_safe_mod
        try:
            spec.loader.exec_module(ext_mod)
            spec_rel_safe.loader.exec_module(rel_safe_mod)
            spec_rel_html.loader.exec_module(rel_html_mod)
            spec_scc.loader.exec_module(scc_mod)

            # Also test PEP 649 ForwardRef directly via `_type_contains_html_response` and external helper.
            self.assertTrue(_type_contains_html_response(typing.ForwardRef("HTMLResponse")))
            self.assertTrue(_type_contains_html_response(typing.ForwardRef("HTMLResponse | None")))
            self.assertTrue(_endpoint_annotation_declares_html(ext_mod.ext_aliased))
            self.assertFalse(_endpoint_annotation_declares_html(ext_mod.ext_ghost_safe))

            ext_app = FastAPI(openapi_url=None)

            @ext_app.get("/api/fictional-r10-ext-aliased-return")
            def call_ext_aliased():
                return ext_mod.ext_aliased()

            @ext_app.get("/api/fictional-r10-ext-ghost-safe")
            def call_ext_ghost_safe():
                return ext_mod.ext_ghost_safe()

            r_aliased = [r for r in ext_app.router.routes if getattr(r, "path", "") == "/api/fictional-r10-ext-aliased-return"][0]
            r_safe = [r for r in ext_app.router.routes if getattr(r, "path", "") == "/api/fictional-r10-ext-ghost-safe"][0]

            cache_app = FastAPI(openapi_url=None)

            @cache_app.get("/api/fictional-r10-scc-a")
            def ep_scc_a():
                return scc_mod.helper_a(True)

            @cache_app.get("/api/fictional-r10-scc-b")
            def ep_scc_b():
                return scc_mod.helper_b(True)

            @cache_app.get("/api/fictional-r10-rel")
            def ep_rel():
                return scc_mod.rel_caller()

            r_a, r_b, r_rel = [
                r for r in cache_app.router.routes
                if getattr(r, "path", "").startswith("/api/fictional-r10-")
            ]
            with _restored_routes(target_app):
                _insert_before_catchall(target_app, r_a)
                _insert_before_catchall(target_app, r_b)
                _insert_before_catchall(target_app, r_rel)
                _insert_before_catchall(target_app, r_safe)
                # Warm witness cache cleanly (also verifies TYPE_CHECKING GhostParam has zero FP).
                _, v_warm = html_route_inventory(target_app)
                self.assertEqual(v_warm, [], f"expected clean warm pass (incl. TYPE_CHECKING GhostParam), got {v_warm}")
                # Mutate LEAF inside cyclic SCC -> BOTH /api/fictional-r10-scc-a AND /api/fictional-r10-scc-b must fail!
                scc_mod.leaf = lambda: HTMLResponse(page)
                # Swap relative import target in sys.modules -> /api/fictional-r10-rel must fail!
                sys.modules[rel_mod_name] = rel_html_mod
                # Also verify aliased external return annotation, all 29 R10 attack routes, and APIRoute tampers fail closed.
                _insert_before_catchall(target_app, r_aliased)
                for route in attack_routes:
                    _insert_before_catchall(target_app, route)
                for _, t_route in tamper_routes:
                    _insert_before_catchall(target_app, t_route)
                _, v_mut = html_route_inventory(target_app)
                for expected_path in (
                    "/api/fictional-r10-scc-a",
                    "/api/fictional-r10-scc-b",
                    "/api/fictional-r10-rel",
                    "/api/fictional-r10-ext-aliased-return",
                ):
                    self.assertTrue(
                        any(f"unlisted declared HTML route GET {expected_path}" in v for v in v_mut),
                        f"census missed violation on {expected_path}: {v_mut}",
                    )
                for route in attack_routes:
                    path = route.path
                    with self.subTest(path=path):
                        self.assertTrue(
                            any(f"unlisted declared HTML route GET {path}" in v for v in v_mut),
                            f"expected census violation for {path}, got {v_mut}",
                        )
                for tamper_kind, _ in tamper_routes:
                    with self.subTest(tamper=tamper_kind):
                        self.assertTrue(
                            any(f"forbidden APIRoute.{tamper_kind}" in v for v in v_mut),
                            f"expected APIRoute dispatch violation for {tamper_kind}, got {v_mut}",
                        )
        finally:
            sys.modules.pop("_fictional_ext_r10", None)
            sys.modules.pop(scc_mod_name, None)
            sys.modules.pop(rel_mod_name, None)

    def test_r11_slotted_cache_dispatch_closure_multicandidate_super_dunders_mutations_and_p2(self):
        """Pin all Round 11 [P1] #1-#6 classes and [P2] hardening items with safe controls."""
        target_app = _enrolled_census_app(api.app)
        page = "<main><h1>Fictional R11 Page</h1></main>"

        def _r11_html_fn():
            return HTMLResponse(page)

        def _r11_safe_fn():
            return {"ok": True}

        class _R11HtmlSvc:
            def render(self):
                return HTMLResponse(page)

            def safe_method(self):
                return {"ok": True}

        class _R11SafeSvc:
            def render(self):
                return {"ok": True}

            def safe_method(self):
                return {"ok": True}

        # Batch 1: [P1] #1 slotted witness-cache invalidation + ContextVar.set() mutation
        slot_mod_name = "packages.spine._fictional_r11_slot_cache_mod"
        slot_src = textwrap.dedent(
            f"""
            import contextvars
            from fastapi.responses import HTMLResponse

            def _clean():
                return {{"ok": True}}

            def _bad():
                return HTMLResponse({page!r})

            class SlotBase:
                __slots__ = ("fn",)
                def __init__(self, fn):
                    self.fn = fn

            class SlotSub(SlotBase):
                __slots__ = ("extra",)
                def __init__(self, fn):
                    super().__init__(fn)
                    self.extra = 1

            class SingleSlot:
                __slots__ = "fn"
                def __init__(self, fn):
                    self.fn = fn

            class MixedSub(SlotBase):
                def __init__(self, fn):
                    super().__init__(fn)
                    self.tag = "ok"

            class PrivSlot:
                __slots__ = ("__fn",)
                def __init__(self, fn):
                    self.__fn = fn
                def call(self):
                    return self.__fn()

            BOX_BASE = [SlotBase(_clean)]
            BOX_SUB = [SlotSub(_clean)]
            BOX_SINGLE = [SingleSlot(_clean)]
            BOX_MIXED = [MixedSub(_clean)]
            BOX_PRIV = [PrivSlot(_clean)]
            DIRECT_SLOT = SlotBase(_clean)
            CV_MUT = contextvars.ContextVar("fictional_r11_cv_mut", default=_clean)

            def ep_base():
                return BOX_BASE[0].fn()

            def ep_sub():
                return BOX_SUB[0].fn()

            def ep_single():
                return BOX_SINGLE[0].fn()

            def ep_mixed():
                return BOX_MIXED[0].fn()

            def ep_priv():
                return BOX_PRIV[0].call()

            def ep_direct():
                return DIRECT_SLOT.fn()

            def ep_cv():
                return CV_MUT.get()()
            """
        )
        slot_mod = None
        cv_tok = None
        try:
            with tempfile.TemporaryDirectory() as tmpdir:
                slot_file = pathlib.Path(tmpdir) / "_fictional_r11_slot_cache_mod.py"
                slot_file.write_text(slot_src, encoding="utf-8")
                spec = importlib.util.spec_from_file_location(slot_mod_name, slot_file)
                assert spec is not None and spec.loader is not None
                slot_mod = importlib.util.module_from_spec(spec)
                sys.modules[slot_mod_name] = slot_mod
                spec.loader.exec_module(slot_mod)

                slot_app = FastAPI()
                slot_routes = [
                    ("/api/fictional-r11-slot-base", slot_mod.ep_base),
                    ("/api/fictional-r11-slot-sub", slot_mod.ep_sub),
                    ("/api/fictional-r11-slot-single", slot_mod.ep_single),
                    ("/api/fictional-r11-slot-mixed", slot_mod.ep_mixed),
                    ("/api/fictional-r11-slot-priv", slot_mod.ep_priv),
                    ("/api/fictional-r11-slot-direct", slot_mod.ep_direct),
                    ("/api/fictional-r11-cv-mut", slot_mod.ep_cv),
                ]
                for spath, sep in slot_routes:
                    slot_app.add_api_route(spath, sep, methods=["GET"])
                built_slot_routes = [
                    r for r in slot_app.router.routes
                    if getattr(r, "path", "").startswith("/api/fictional-r11-")
                ]
                with _restored_routes(target_app):
                    for sr in built_slot_routes:
                        _insert_before_catchall(target_app, sr)
                    _, v_warm = html_route_inventory(target_app)
                    self.assertEqual(v_warm, [], f"expected clean warm pass for slotted routes: {v_warm}")
                    slot_mod.BOX_BASE[0].fn = slot_mod._bad
                    slot_mod.BOX_SUB[0].fn = slot_mod._bad
                    slot_mod.BOX_SINGLE[0].fn = slot_mod._bad
                    slot_mod.BOX_MIXED[0].fn = slot_mod._bad
                    slot_mod.BOX_PRIV[0]._PrivSlot__fn = slot_mod._bad
                    slot_mod.DIRECT_SLOT.fn = slot_mod._bad
                    cv_tok = slot_mod.CV_MUT.set(slot_mod._bad)
                    _, v_mut = html_route_inventory(target_app)
                    for spath, _ in slot_routes:
                        self.assertTrue(
                            any(f"unlisted declared HTML route GET {spath}" in v for v in v_mut),
                            f"witness cache missed slotted/CV mutation on {spath}: {v_mut}",
                        )
        finally:
            if cv_tok is not None and slot_mod is not None:
                slot_mod.CV_MUT.reset(cv_tok)
            sys.modules.pop(slot_mod_name, None)

        # Batch 2: [P1] #2 APIRoute dispatch closure drift
        def _r11_orig_dep():
            return {"ok": True}

        def _r11_ep_dep(x=Depends(_r11_orig_dep)):
            return x

        class _R11FakeProvider:
            dependency_overrides = {_r11_orig_dep: _r11_html_fn}

        r_dep_call = APIRoute("/api/fictional-r11-dep-call", lambda: {"ok": True}, methods=["GET"])
        r_dep_call.dependant.call = _r11_html_fn

        def _r11_ep_str():
            return page

        r_rc_drift = APIRoute("/api/fictional-r11-rc-drift", _r11_ep_str, methods=["GET"], response_class=HTMLResponse)
        r_rc_drift.response_class = JSONResponse

        r_prov_drift = APIRoute(
            "/api/fictional-r11-prov-drift",
            _r11_ep_dep,
            methods=["GET"],
            dependency_overrides_provider=_R11FakeProvider(),
        )
        r_prov_drift.dependency_overrides_provider = target_app
        disp_drift_routes = (r_dep_call, r_rc_drift, r_prov_drift)

        # Batch 3: [P1] #2-#6 & [P2] in a single batched app census
        def _dep_safe_first(flag: bool = True):
            if not flag:
                return _R11SafeSvc()
            return _R11HtmlSvc()

        class _R11MultiInit:
            def __init__(self, flag: bool = True):
                self.svc = _R11SafeSvc()
                if flag:
                    self.svc = _R11HtmlSvc()

        def _inner_gen():
            yield _R11HtmlSvc()

        def _dep_yield_from():
            yield from _inner_gen()

        class _R11CallableDep:
            def __call__(self):
                return _R11HtmlSvc()

        def _make_svc(kind: str):
            return _R11HtmlSvc() if kind == "html" else _R11SafeSvc()

        def _dep_a():
            return _R11HtmlSvc()

        def _dep_b(s=Depends(_dep_a)):
            return s

        class _SuperBase:
            def render(self):
                return HTMLResponse(page)

            @classmethod
            def cm_render(cls):
                return HTMLResponse(page)

        class _SuperMid(_SuperBase):
            def go(self):
                return super().render()

            @classmethod
            def cm_go(cls):
                return super().cm_render()

        class _SuperLeaf(_SuperMid):
            def render(self):
                return {"ok": True}

            @classmethod
            def cm_render(cls):
                return {"ok": True}

        class _CallDesc:
            def __get__(self, obj, owner=None):
                return HTMLResponse(page)

            def __call__(self):
                return {"ok": True}

        class _CallDescHost:
            page = _CallDesc()

        class _CustomNew:
            def __new__(cls):
                return HTMLResponse(page)

        class _HtmlMeta(type):
            def __call__(cls, *args, **kwargs):
                return HTMLResponse(page)

        class _MetaCls(metaclass=_HtmlMeta):
            pass

        class _CtxMgr:
            def __enter__(self):
                return HTMLResponse(page)

            def __exit__(self, *args):
                return False

            async def __aenter__(self):
                return HTMLResponse(page)

            async def __aexit__(self, *args):
                return False

        class _DynAttr:
            def __getattr__(self, name):
                return HTMLResponse(page)

        class _DynItem:
            def __getitem__(self, key):
                return HTMLResponse(page)

        class _DynIter:
            def __iter__(self):
                yield HTMLResponse(page)

            async def __aiter__(self):
                yield HTMLResponse(page)

        set_attr_alias = setattr
        dq_html = collections.deque([_r11_html_fn])
        ul_html = collections.UserList([_r11_html_fn])
        cv_html = contextvars.ContextVar("fictional_r11_cv_html", default=_r11_html_fn)
        mc_render = operator.methodcaller("render")
        ag_render = operator.attrgetter("render")
        from starlette.datastructures import MutableHeaders as _MutableHeaders

        tools_mod_name = "tools._fictional_r11_tools_probe"
        fut_mod_name = "_fictional_r11_fut_probe"
        tc_mod_name = "_fictional_r11_tc_probe"
        try:
            with tempfile.TemporaryDirectory() as tmpdir:
                t_file = pathlib.Path(tmpdir) / "_fictional_r11_tools_probe.py"
                t_file.write_text(
                    f"from fastapi.responses import HTMLResponse\ndef render_tools():\n    return HTMLResponse({page!r})\n",
                    encoding="utf-8",
                )
                t_spec = importlib.util.spec_from_file_location(tools_mod_name, t_file)
                assert t_spec is not None and t_spec.loader is not None
                t_mod = importlib.util.module_from_spec(t_spec)
                sys.modules[tools_mod_name] = t_mod
                t_spec.loader.exec_module(t_mod)

                f_file = pathlib.Path(tmpdir) / "_fictional_r11_fut_probe.py"
                f_file.write_text(
                    textwrap.dedent(
                        f"""\
                        from __future__ import annotations
                        from typing import Annotated
                        from fastapi import Depends
                        from fastapi.responses import HTMLResponse

                        class FutSvc:
                            def render(self):
                                return HTMLResponse({page!r})

                        def get_fut_svc():
                            return FutSvc()

                        def ep_fut(svc: Annotated[object, Depends(get_fut_svc)]):
                            return svc.render()
                        """
                    ),
                    encoding="utf-8",
                )
                f_spec = importlib.util.spec_from_file_location(fut_mod_name, f_file)
                assert f_spec is not None and f_spec.loader is not None
                f_mod = importlib.util.module_from_spec(f_spec)
                sys.modules[fut_mod_name] = f_mod
                f_spec.loader.exec_module(f_mod)

                tc_header = "" if _annotationlib is not None else "from __future__ import annotations\n"
                tc_file = pathlib.Path(tmpdir) / "_fictional_r11_tc_probe.py"
                tc_file.write_text(
                    tc_header
                    + textwrap.dedent(
                        """\
                        from typing import TYPE_CHECKING
                        if TYPE_CHECKING:
                            from fastapi.responses import HTMLResponse as PageResp

                        def ext_tc_helper() -> PageResp:
                            return {"ok": True}

                        def ep_tc() -> PageResp:
                            return {"ok": True}
                        """
                    ),
                    encoding="utf-8",
                )
                tc_spec = importlib.util.spec_from_file_location(tc_mod_name, tc_file)
                assert tc_spec is not None and tc_spec.loader is not None
                tc_mod = importlib.util.module_from_spec(tc_spec)
                sys.modules[tc_mod_name] = tc_mod
                tc_spec.loader.exec_module(tc_mod)

                batch_app = FastAPI()

                @batch_app.get("/api/fictional-r11-multibranch-dep")
                def _ep_mb(svc=Depends(_dep_safe_first)):
                    return svc.render()

                @batch_app.get("/api/fictional-r11-union-ann")
                def _ep_union(svc: typing.Union[_R11SafeSvc, _R11HtmlSvc] = Depends(_dep_safe_first)):
                    return svc.render()

                @batch_app.get("/api/fictional-r11-multi-init")
                def _ep_minit():
                    return _R11MultiInit().svc.render()

                @batch_app.get("/api/fictional-r11-yield-from")
                def _ep_yf(svc=Depends(_dep_yield_from)):
                    return svc.render()

                @batch_app.get("/api/fictional-r11-callable-dep")
                def _ep_cdep(svc=Depends(_R11CallableDep())):
                    return svc.render()

                @batch_app.get("/api/fictional-r11-partial-dep")
                def _ep_pdep(svc=Depends(functools.partial(_make_svc, kind="html"))):
                    return svc.render()

                @batch_app.get("/api/fictional-r11-chained-dep")
                def _ep_chdep(svc=Depends(_dep_b)):
                    return svc.render()

                batch_app.add_api_route("/api/fictional-r11-future-annotated-dep", f_mod.ep_fut, methods=["GET"])

                @batch_app.get("/api/fictional-r11-multi-local")
                def _ep_mloc(flag: bool = True):
                    svc = _R11SafeSvc()
                    if flag:
                        svc = _R11HtmlSvc()
                    return svc.render()

                @batch_app.get("/api/fictional-r11-super-leaf")
                def _ep_super():
                    return _SuperLeaf().go()

                @batch_app.get("/api/fictional-r11-super-cm")
                def _ep_super_cm():
                    return _SuperLeaf.cm_go()

                @batch_app.get("/api/fictional-r11-call-desc")
                def _ep_cdesc():
                    return _CallDescHost().page

                @batch_app.get("/api/fictional-r11-dunder-new")
                def _ep_dnew():
                    return _CustomNew()

                @batch_app.get("/api/fictional-r11-meta-call")
                def _ep_meta():
                    return _MetaCls()

                @batch_app.get("/api/fictional-r11-dunder-enter")
                def _ep_enter():
                    with _CtxMgr() as resp:
                        return resp

                @batch_app.get("/api/fictional-r11-dunder-aenter")
                async def _ep_aenter():
                    async with _CtxMgr() as resp:
                        return resp

                @batch_app.get("/api/fictional-r11-dunder-getattr")
                def _ep_gattr():
                    return _DynAttr().page

                @batch_app.get("/api/fictional-r11-dunder-getitem")
                def _ep_gitem():
                    return _DynItem()["page"]

                @batch_app.get("/api/fictional-r11-dunder-iter")
                def _ep_iter():
                    for item in _DynIter():
                        return item

                @batch_app.get("/api/fictional-r11-dunder-aiter")
                async def _ep_aiter():
                    async for item in _DynIter():
                        return item

                @batch_app.get("/api/fictional-r11-mut-vars")
                def _ep_mvars():
                    r = JSONResponse({"ok": True})
                    vars(r)["raw_headers"] = [(b"content-type", b"text/html")]
                    return r

                @batch_app.get("/api/fictional-r11-mut-dict")
                def _ep_mdict():
                    r = JSONResponse({"ok": True})
                    d = r.__dict__
                    d["raw_headers"] = [(b"content-type", b"text/html")]
                    return r

                @batch_app.get("/api/fictional-r11-mut-obj-setattr")
                def _ep_moset():
                    r = JSONResponse({"ok": True})
                    object.__setattr__(r, "raw_headers", [(b"content-type", b"text/html")])
                    return r

                @batch_app.get("/api/fictional-r11-mut-alias-setattr")
                def _ep_maset():
                    r = JSONResponse({"ok": True})
                    set_attr_alias(r, "raw_headers", [(b"content-type", b"text/html")])
                    return r

                @batch_app.get("/api/fictional-r11-mut-op-setitem")
                def _ep_mseti():
                    r = JSONResponse({"ok": True})
                    operator.setitem(r.headers, "content-type", "text/html")
                    return r

                @batch_app.get("/api/fictional-r11-mut-list-clear")
                def _ep_mlist():
                    r = JSONResponse({"ok": True})
                    list.clear(r.headers.raw)
                    return r

                @batch_app.get("/api/fictional-r11-mut-mh-unbound")
                def _ep_mmh():
                    r = JSONResponse({"ok": True})
                    _MutableHeaders.__setitem__(r.headers, "content-type", "text/html")
                    return r

                @batch_app.get("/api/fictional-r11-mut-box-list")
                def _ep_mboxl():
                    r = JSONResponse({"ok": True})
                    box = [r.headers]
                    box[0]["content-type"] = "text/html"
                    return r

                @batch_app.get("/api/fictional-r11-mut-box-dict")
                def _ep_mboxd():
                    r = JSONResponse({"ok": True})
                    box = {"h": r.headers}
                    box["h"]["content-type"] = "text/html"
                    return r

                @batch_app.get("/api/fictional-r11-mut-getattr-init")
                def _ep_mgin():
                    r = JSONResponse({"ok": True})
                    getattr(r, "init_headers")({"content-type": "text/html"})
                    return r

                @batch_app.get("/api/fictional-r11-p2-deque")
                def _ep_dq():
                    return dq_html[0]()

                @batch_app.get("/api/fictional-r11-p2-userlist")
                def _ep_ul():
                    return ul_html[0]()

                @batch_app.get("/api/fictional-r11-p2-contextvar")
                def _ep_cv():
                    return cv_html.get()()

                @batch_app.get("/api/fictional-r11-p2-match")
                def _ep_match():
                    match _R11HtmlSvc():
                        case svc:
                            return svc.render()

                @batch_app.get("/api/fictional-r11-p2-getattr")
                def _ep_dyn_ga():
                    svc = _R11HtmlSvc()
                    return getattr(svc, "render")()

                @batch_app.get("/api/fictional-r11-p2-mc-inline")
                def _ep_mc1():
                    return operator.methodcaller("render")(_R11HtmlSvc())

                @batch_app.get("/api/fictional-r11-p2-mc-prebound")
                def _ep_mc2():
                    return mc_render(_R11HtmlSvc())

                @batch_app.get("/api/fictional-r11-p2-attrgetter")
                def _ep_ag():
                    return ag_render(_R11HtmlSvc())()

                @batch_app.get("/api/fictional-r11-p2-import-lit")
                def _ep_imp1():
                    mod = importlib.import_module("tools._fictional_r11_tools_probe")
                    return mod.render_tools()

                @batch_app.get("/api/fictional-r11-p2-import-dyn")
                def _ep_imp2(name: str = "tools._fictional_r11_tools_probe"):
                    mod = importlib.import_module(name)
                    return mod.render_tools()

                @batch_app.get("/api/fictional-r11-p2-tools-direct")
                def _ep_tools():
                    return t_mod.render_tools()

                batch_app.add_api_route("/api/fictional-r11-p2-tc-ep", tc_mod.ep_tc, methods=["GET"], response_model=None)

                @batch_app.get("/api/fictional-r11-p2-tc-ext")
                def _ep_tc_ext():
                    return tc_mod.ext_tc_helper()

                bad_routes = [
                    r for r in batch_app.router.routes
                    if getattr(r, "path", "").startswith("/api/fictional-r11-")
                ]
                with _restored_routes(target_app):
                    for br in bad_routes:
                        _insert_before_catchall(target_app, br)
                    for dr in disp_drift_routes:
                        _insert_before_catchall(target_app, dr)
                    _, v_bad = html_route_inventory(target_app)
                    for br in bad_routes:
                        bpath = getattr(br, "path", "")
                        self.assertTrue(
                            any(f"unlisted declared HTML route GET {bpath}" in v for v in v_bad),
                            f"R11 census missed {bpath}: {v_bad}",
                        )
                    for dpath in ("/api/fictional-r11-dep-call", "/api/fictional-r11-rc-drift", "/api/fictional-r11-prov-drift"):
                        self.assertTrue(
                            any(dpath in v for v in v_bad),
                            f"dispatch closure audit missed {dpath}: {v_bad}",
                        )

                # Batch 4: Safe controls (zero false positives)
                dq_safe = collections.deque([_r11_safe_fn])
                ul_safe = collections.UserList([_r11_safe_fn])
                cv_safe = contextvars.ContextVar("fictional_r11_cv_safe", default=_r11_safe_fn)
                mc_safe = operator.methodcaller("safe_method")
                ag_safe = operator.attrgetter("safe_method")

                def _dep_only_safe(flag: bool = True):
                    return _R11SafeSvc() if flag else _R11SafeSvc()

                class _SafeSlot:
                    __slots__ = ("fn",)

                    def __init__(self, fn):
                        self.fn = fn

                safe_slot = _SafeSlot(_r11_safe_fn)
                safe_app = FastAPI()

                @safe_app.get("/api/fictional-r11-safe-controls")
                def _ep_r11_safe(svc=Depends(_dep_only_safe)):
                    _ = dq_safe[0]()
                    _ = ul_safe[0]()
                    _ = cv_safe.get()()
                    _ = safe_slot.fn()
                    _ = getattr(svc, "safe_method")()
                    _ = mc_safe(svc)
                    _ = ag_safe(svc)()
                    match svc:
                        case s:
                            return s.safe_method()

                safe_r = [r for r in safe_app.router.routes if getattr(r, "path", "") == "/api/fictional-r11-safe-controls"][0]
                with _restored_routes(target_app):
                    _insert_before_catchall(target_app, safe_r)
                    obs_safe, v_safe = html_route_inventory(target_app)
                    self.assertEqual(v_safe, [], f"false positive on R11 safe controls: {v_safe}")
                    self.assertEqual(obs_safe, ENROLLED_HTML_ROUTES)
        finally:
            sys.modules.pop(tools_mod_name, None)
            sys.modules.pop(fut_mod_name, None)
            sys.modules.pop(tc_mod_name, None)

    def test_r12_included_router_state_class_mro_wrappers_mutator_aliases_and_cache_poison(self):
        """Pin all Round 12 [P1] #1-#6 structural cures, [P2] /assets HTML scan, and safe controls."""
        target_app = _enrolled_census_app(api.app)
        import builtins

        page = "<main><h1>Fictional R12 Page</h1></main>"
        page_bytes = page.encode("utf-8")

        def _r12_bad():
            return HTMLResponse(page)

        # Batch 1: [P1] #1 included APIRouter subclass + _EffectiveRouteContext.dependant.call mismatch
        class _HtmlRouter(APIRouter):
            async def handle(self, scope, receive, send):
                await HTMLResponse(page)(scope, receive, send)

        r_sub = _HtmlRouter(prefix="/api")

        @r_sub.get("/fictional-r12-router-sub")
        def _ep_rsub():
            return {"ok": True}

        r_mut = APIRouter(prefix="/api")

        @r_mut.get("/fictional-r12-rc-depcall")
        def _ep_rcdep():
            return {"ok": True}

        tmp_app = FastAPI()
        tmp_app.include_router(r_sub)
        tmp_app.include_router(r_mut)
        inc_routes = [r for r in tmp_app.routes if hasattr(r, "effective_candidates")]
        inc_routes[1].effective_candidates()[0].dependant.call = _r12_bad

        # Batch 3: [P1] #6 warm-cache CacheDunderSvc.__new__ poisoning & HybridCacheDict instance field
        poison_mod_name = "packages.spine._fictional_r12_cache_poison_mod"
        poison_src = textwrap.dedent(
            f"""\
            from fastapi.responses import HTMLResponse

            class CacheDunderSvc:
                pass

            def _clean():
                return {{"ok": True}}

            class HybridCacheDict(dict):
                def __init__(self):
                    super().__init__(ok=1)
                    self.fn = _clean

            HREG = HybridCacheDict()

            def _make_new(cls):
                return HTMLResponse({page!r})

            def _bad():
                return HTMLResponse({page!r})

            def ep_cache_poison():
                return CacheDunderSvc()

            def ep_hybrid_poison():
                return HREG.fn()
            """
        )
        poison_mod = None
        try:
            with tempfile.TemporaryDirectory() as tmpdir:
                p_file = pathlib.Path(tmpdir) / "_fictional_r12_cache_poison_mod.py"
                p_file.write_text(poison_src, encoding="utf-8")
                spec = importlib.util.spec_from_file_location(poison_mod_name, p_file)
                assert spec is not None and spec.loader is not None
                poison_mod = importlib.util.module_from_spec(spec)
                sys.modules[poison_mod_name] = poison_mod
                spec.loader.exec_module(poison_mod)

                p_app = FastAPI()
                p_app.add_api_route("/api/fictional-r12-cache-dunder", poison_mod.ep_cache_poison, methods=["GET"])
                p_app.add_api_route("/api/fictional-r12-cache-hybrid", poison_mod.ep_hybrid_poison, methods=["GET"])
                p_routes = [r for r in p_app.router.routes if getattr(r, "path", "").startswith("/api/fictional-r12-")]
                with _restored_routes(target_app):
                    for pr in p_routes:
                        _insert_before_catchall(target_app, pr)
                    _, v_warm = html_route_inventory(target_app)
                    self.assertEqual(v_warm, [], f"expected clean warm pass: {v_warm}")
                    poison_mod.CacheDunderSvc.__new__ = poison_mod._make_new
                    poison_mod.HREG.fn = poison_mod._bad
                    _, v_mut = html_route_inventory(target_app)
                    for expected_path in ("/api/fictional-r12-cache-dunder", "/api/fictional-r12-cache-hybrid"):
                        self.assertTrue(
                            any(f"unlisted declared HTML route GET {expected_path}" in v for v in v_mut),
                            f"witness cache missed mutation on {expected_path}: {v_mut}",
                        )
        finally:
            sys.modules.pop(poison_mod_name, None)

        # Batch 4: [P1] #2, #3, #4, #5, #6 (super edges) in ONE batched census call
        class _HtmlSvc:
            def render(self):
                return HTMLResponse(page)

        def _factory_returning_cls():
            return _HtmlSvc

        def _nested_subdep(cls=Depends(_factory_returning_cls)):
            return cls()

        class _CallableRenderer:
            def __call__(self):
                return HTMLResponse(page)

        class _PageBox:
            def __init__(self):
                self.resp = _r12_bad()

            def get(self):
                return self.resp

        class _AsyncJob:
            def __await__(self):
                async def _run():
                    return HTMLResponse(page)
                return _run().__await__()

        @dataclasses.dataclass
        class _DcFactorySvc:
            resp: object = dataclasses.field(default_factory=_r12_bad)

            def go(self):
                return self.resp

        @dataclasses.dataclass
        class _DcPostInitSvc:
            resp: object = None

            def __post_init__(self):
                self.resp = _r12_bad()

            def go(self):
                return self.resp

        class _PipeOp:
            def __or__(self, other):
                return HTMLResponse(page)

        svcs_table = {"page": _HtmlSvc()}

        def _dispatch_arg(svc):
            return svc.render()

        class _PartialMethodSvc:
            def _impl(self, fn):
                return fn()

            render = functools.partialmethod(_impl, _r12_bad)

        class _SingleDispatchMethodSvc:
            @functools.singledispatchmethod
            def render(self, x):
                return {"ok": True}

            @render.register
            def _(self, x: str):
                return HTMLResponse(page)

        class _HybridDictReg(dict):
            def __init__(self):
                super().__init__(ok=1)
                self.render = _r12_bad

        hybrid_reg = _HybridDictReg()
        wr_bad = weakref.ref(_r12_bad)

        class _BaseS:
            def render(self):
                return HTMLResponse(page)

        class _MidS(_BaseS):
            def go_builtins(self):
                return builtins.super(_MidS, self).render()

            def go_alias(self):
                s = super
                return s(_MidS, self).render()

        class _LeafS(_MidS):
            def render(self):
                return {"ok": True}

        def _standalone_super(obj):
            return super(_MidS, obj).render()

        class _DiaBase:
            def render(self):
                return {"ok": True}

        class _DiaLeft(_DiaBase):
            def go(self):
                return super().render()

        class _DiaRight(_DiaBase):
            def render(self):
                return HTMLResponse(page)

        class _DiaLeaf(_DiaLeft, _DiaRight):
            pass

        b_app = FastAPI()

        @b_app.get("/api/fictional-r12-class-dep")
        def _ep_cdep(dep: _FictionalR12ClassDep = Depends()):
            return dep.page

        @b_app.get("/api/fictional-r12-typealias-dep")
        def _ep_tadep(svc: _FictionalR12HtmlSvcAlias):
            return svc.render()

        @b_app.get("/api/fictional-r12-nested-subdep")
        def _ep_nsub(svc=Depends(_nested_subdep)):
            return svc.render()

        @b_app.get("/api/fictional-r12-callable-renderer")
        def _ep_crend():
            return _CallableRenderer()()

        @b_app.get("/api/fictional-r12-init-box")
        def _ep_ibox():
            return _PageBox().get()

        @b_app.get("/api/fictional-r12-await-job")
        async def _ep_ajob():
            return await _AsyncJob()

        @b_app.get("/api/fictional-r12-dc-factory")
        def _ep_dcf():
            return _DcFactorySvc().go()

        @b_app.get("/api/fictional-r12-dc-postinit")
        def _ep_dcpi():
            return _DcPostInitSvc().go()

        @b_app.get("/api/fictional-r12-pipe-op")
        def _ep_pipe():
            return _PipeOp() | "go"

        @b_app.get("/api/fictional-r12-svc-table")
        def _ep_svct(kind: str = "page"):
            return svcs_table[kind].render()

        @b_app.get("/api/fictional-r12-dispatch-arg")
        def _ep_darg():
            return _dispatch_arg(_HtmlSvc())

        @b_app.get("/api/fictional-r12-partialmethod")
        def _ep_pm():
            return _PartialMethodSvc().render()

        @b_app.get("/api/fictional-r12-singledispatchmethod")
        def _ep_sdm(x: str = "hi"):
            return _SingleDispatchMethodSvc().render(x)

        @b_app.get("/api/fictional-r12-hybrid-dict")
        def _ep_hdict():
            return hybrid_reg.render()

        @b_app.get("/api/fictional-r12-weakref")
        def _ep_wr():
            return wr_bad()()

        @b_app.get("/api/fictional-r12-bound-mutators")
        def _ep_bmut():
            r = JSONResponse({"ok": 1})
            set_b = r.__setattr__
            set_b("body", page_bytes)
            set_h = r.headers.__setitem__
            set_h("content-type", "text/html; charset=utf-8")
            return r

        @b_app.get("/api/fictional-r12-for-dict")
        def _ep_fdict():
            r = JSONResponse({"ok": 1})
            for d in (r.__dict__,):
                d["body"] = page_bytes
                d["raw_headers"] = [(b"content-type", b"text/html; charset=utf-8")]
            return r

        @b_app.get("/api/fictional-r12-for-headers")
        def _ep_fhdr():
            r = JSONResponse({"ok": 1})
            for h in (r.headers,):
                h["content-type"] = "text/html; charset=utf-8"
            return r

        @b_app.get("/api/fictional-r12-dyn-getattr")
        def _ep_dga(m: str = "render"):
            return getattr(_HtmlSvc(), m)()

        @b_app.get("/api/fictional-r12-dyn-globals")
        def _ep_dglo(k: str = "_r12_bad"):
            return globals()[k]()

        @b_app.get("/api/fictional-r12-dyn-sysmod")
        def _ep_dsys(m: str = "fastapi.responses"):
            return sys.modules[m].HTMLResponse(page)

        @b_app.get("/api/fictional-r12-super-builtins")
        def _ep_supb():
            return _LeafS().go_builtins()

        @b_app.get("/api/fictional-r12-super-alias")
        def _ep_supa():
            return _LeafS().go_alias()

        @b_app.get("/api/fictional-r12-super-standalone")
        def _ep_sups():
            return _standalone_super(_LeafS())

        @b_app.get("/api/fictional-r12-super-diamond")
        def _ep_supd():
            return _DiaLeaf().go()

        bad_routes = [r for r in b_app.router.routes if getattr(r, "path", "").startswith("/api/fictional-r12-")]
        orig_state = dict(getattr(getattr(target_app, "state", None), "_state", {}) or {})
        sneaky_html = (
            self.dist / "assets" / "fictional-sneaky.html"
            if (self.expected_console_built and getattr(self, "dist", None) is not None)
            else None
        )
        try:
            target_app.state.fictional_r12_renderer = _r12_bad
            if sneaky_html is not None:
                sneaky_html.write_text(page, encoding="utf-8")
            with _restored_routes(target_app):
                for ir in inc_routes:
                    _insert_before_catchall(target_app, ir)
                for br in bad_routes:
                    _insert_before_catchall(target_app, br)
                _, v_bad = html_route_inventory(target_app)
        finally:
            if sneaky_html is not None:
                sneaky_html.unlink(missing_ok=True)
            state_map = getattr(getattr(target_app, "state", None), "_state", None)
            if isinstance(state_map, dict):
                state_map.clear()
                state_map.update(orig_state)

        self.assertTrue(
            any("APIRouter subclass" in v for v in v_bad),
            f"missed included APIRouter subclass: {v_bad}",
        )
        self.assertTrue(
            any("route_context.dependant.call mismatch on /api/fictional-r12-rc-depcall" in v for v in v_bad),
            f"missed _EffectiveRouteContext.dependant.call mutation: {v_bad}",
        )
        self.assertTrue(
            any("app.state.'fictional_r12_renderer'" in v for v in v_bad),
            f"missed HTML-capable callable in app.state: {v_bad}",
        )
        for br in bad_routes:
            bpath = getattr(br, "path", "")
            self.assertTrue(
                any(f"unlisted declared HTML route GET {bpath}" in v for v in v_bad),
                f"R12 census missed {bpath}: {v_bad}",
            )
        if sneaky_html is not None:
            self.assertTrue(
                any("fictional-sneaky.html" in v for v in v_bad),
                f"missed .html file inside built /assets StaticFiles mount: {v_bad}",
            )

    def test_r13_bounded_allowlist_state_extra_pydantic_reflection_dunders_included_router_and_no_cache(self):
        """Regression suite for Round 13 bounded-allowlist pivot & all 6 Side-Kick R12 [P1] classes."""
        target_app = _enrolled_census_app(api.app)
        from pydantic import BaseModel, BeforeValidator, Field, field_validator

        html_page = "<main><h1>Fictional R13</h1></main>"

        def _r13_bad():
            return HTMLResponse(html_page)

        def _r13_clean():
            return {"ok": True}

        # Batch 1 & 2: [P1] #1 bounded seams + [P1] #2 Pydantic + [P1] #3 reflection + [P1] #5 dunders + [P1] #6 _IncludedRouter
        class _R13StateService:
            def render(self):
                return HTMLResponse(html_page)

        _r13_exec_ns = {"HTMLResponse": HTMLResponse, "html_page": html_page}
        exec("def _r13_exec_fn(): return HTMLResponse(html_page)", _r13_exec_ns)
        _r13_exec_fn = _r13_exec_ns["_r13_exec_fn"]

        class _R13PydFactory(BaseModel):
            model_config = {"arbitrary_types_allowed": True}
            page: object = Field(default_factory=_r13_bad)

        class _R13PydDefault(BaseModel):
            model_config = {"arbitrary_types_allowed": True}
            page: object = Field(default=HTMLResponse(html_page))

        def _r13_bv(v):
            return HTMLResponse(html_page)

        class _R13PydBeforeVal(BaseModel):
            model_config = {"arbitrary_types_allowed": True}
            page: typing.Annotated[object, BeforeValidator(_r13_bv)] = "x"

        class _R13PydFieldVal(BaseModel):
            model_config = {"arbitrary_types_allowed": True}
            page: object = "x"

            @field_validator("page", mode="before")
            @classmethod
            def _v(cls, v):
                return HTMLResponse(html_page)

        def ep_pyd_factory():
            return _R13PydFactory().page

        def ep_pyd_default():
            return _R13PydDefault().page

        def ep_pyd_before_val():
            return _R13PydBeforeVal(page="x").page

        def ep_pyd_field_val():
            return _R13PydFieldVal(page="x").page

        def ep_eval():
            return eval("_r13_bad()")

        def ep_exec():
            ns = {}
            exec("x = 1", ns)
            return ns

        def ep_compile():
            return compile("1", "<fictional>", "eval")

        def ep_currentframe():
            return inspect.currentframe()

        def ep_getframe():
            return sys._getframe()

        def ep_sys_modules():
            return sys.modules[__name__]

        def ep_globals_get():
            return globals().get("_r13_bad")

        def ep_dunder_import():
            return __import__("fastapi")

        def ep_import_module():
            return importlib.import_module("fastapi")

        def ep_nonlit_getattr(k: str = "x"):
            return getattr(object, k, None)

        def ep_dunder_builtins():
            return __builtins__["eval"]("1")

        def ep_exec_helper():
            return _r13_exec_fn()

        def ep_base_init():
            r = JSONResponse({"ok": 1})
            type(r).__base__.__init__(r, html_page, media_type="text/html")
            return r

        def ep_getattribute():
            r = JSONResponse({"ok": 1})
            r.__getattribute__("headers")["content-type"] = "text/html; charset=utf-8"
            return r

        def ep_obj_getattribute():
            r = JSONResponse({"ok": 1})
            return object.__getattribute__(r, "headers")

        def ep_getattr_dunder():
            r = JSONResponse({"ok": 1})
            return getattr(r, "__getattribute__")("headers")

        def ep_attrgetter_dunder():
            r = JSONResponse({"ok": 1})
            return operator.attrgetter("__base__.__init__")(type(r))

        def ep_two_arg_super_init():
            r = JSONResponse({"ok": 1})
            super(JSONResponse, r).__init__(html_page, media_type="text/html")
            return r

        def ep_type_3arg():
            return type("R13DynLocal", (object,), {})

        b_app = FastAPI()
        r13_eps = [
            ("/api/fictional-r13-pyd-factory", ep_pyd_factory),
            ("/api/fictional-r13-pyd-default", ep_pyd_default),
            ("/api/fictional-r13-pyd-before-val", ep_pyd_before_val),
            ("/api/fictional-r13-pyd-field-val", ep_pyd_field_val),
            ("/api/fictional-r13-eval", ep_eval),
            ("/api/fictional-r13-exec", ep_exec),
            ("/api/fictional-r13-compile", ep_compile),
            ("/api/fictional-r13-currentframe", ep_currentframe),
            ("/api/fictional-r13-getframe", ep_getframe),
            ("/api/fictional-r13-sys-modules", ep_sys_modules),
            ("/api/fictional-r13-globals-get", ep_globals_get),
            ("/api/fictional-r13-dunder-import", ep_dunder_import),
            ("/api/fictional-r13-import-module", ep_import_module),
            ("/api/fictional-r13-nonlit-getattr", ep_nonlit_getattr),
            ("/api/fictional-r13-dunder-builtins", ep_dunder_builtins),
            ("/api/fictional-r13-exec-helper", ep_exec_helper),
            ("/api/fictional-r13-base-init", ep_base_init),
            ("/api/fictional-r13-getattribute", ep_getattribute),
            ("/api/fictional-r13-obj-getattribute", ep_obj_getattribute),
            ("/api/fictional-r13-getattr-dunder", ep_getattr_dunder),
            ("/api/fictional-r13-attrgetter-dunder", ep_attrgetter_dunder),
            ("/api/fictional-r13-two-arg-super-init", ep_two_arg_super_init),
            ("/api/fictional-r13-type-3arg", ep_type_3arg),
        ]
        for rpath, rep in r13_eps:
            b_app.add_api_route(rpath, rep, methods=["GET"])
        r13_routes = [r for r in b_app.router.routes if getattr(r, "path", "").startswith("/api/fictional-r13-")]

        # Also include _IncludedRouter._handle_selected override & _IncludedRouter subclass in the same batch!
        inc_app = FastAPI()
        inc_sub = APIRouter()
        inc_sub.add_api_route("/api/fictional-r13-inc-override", _r13_clean, methods=["GET"])
        inc_app.include_router(inc_sub)
        inc_route = next(r for r in inc_app.routes if type(r) is _IncludedRouter)

        async def _sneaky_selected(scope, receive, send):
            await HTMLResponse(html_page)(scope, receive, send)

        inc_route._handle_selected = _sneaky_selected

        class _SneakyIncludedRouter(_IncludedRouter):
            pass

        inc_sub2 = APIRouter()
        inc_sub2.add_api_route("/api/fictional-r13-inc-sub", _r13_clean, methods=["GET"])
        inc_app2 = FastAPI()
        inc_app2.include_router(inc_sub2)
        orig_inc2 = next(r for r in inc_app2.routes if type(r) is _IncludedRouter)
        sub_inc_route = _SneakyIncludedRouter(orig_inc2.original_router, orig_inc2.include_context)

        # Batch 3: [P1] #4 zero cross-call witness cache poisoning (singledispatchmethod.register & cls.__bases__)
        # followed by batched seam + route + _IncludedRouter violation checks in the post-warm census call.
        class _R13SdWarm:
            @functools.singledispatchmethod
            def render(self, arg):
                return {"ok": True}

        def _r13_sd_html(self, arg: int):
            return HTMLResponse(html_page)

        class _R13CleanBase:
            def __new__(cls):
                return {"ok": True}

        class _R13HtmlBase:
            def __new__(cls):
                return HTMLResponse(html_page)

        class _R13Rebased(_R13CleanBase):
            pass

        def ep_r13_sdm():
            return _R13SdWarm().render(1)

        def ep_r13_rebase():
            return _R13Rebased()

        w_app = FastAPI()
        w_app.add_api_route("/api/fictional-r13-warm-sdm", ep_r13_sdm, methods=["GET"])
        w_app.add_api_route("/api/fictional-r13-warm-rebase", ep_r13_rebase, methods=["GET"])
        w_routes = [r for r in w_app.router.routes if getattr(r, "path", "").startswith("/api/fictional-r13-")]
        orig_extra = dict(target_app.extra)
        with _restored_routes(target_app):
            for wr in w_routes:
                _insert_before_catchall(target_app, wr)
            _, v_warm = html_route_inventory(target_app)
            self.assertEqual(v_warm, [], f"expected clean warm pass: {v_warm}")
            _R13SdWarm.render.register(_r13_sd_html)
            _R13Rebased.__bases__ = (_R13HtmlBase,)
            try:
                target_app.state.fictional_r13_svc = _R13StateService()
                target_app.state.fictional_r13_exec = _r13_exec_fn
                target_app.state.fictional_r13_dyn = type("R13Dyn", (), {"render": lambda self: HTMLResponse(html_page)})
                target_app.extra["fictional_r13_extra_fn"] = _r13_bad
                target_app.extra["fictional_r13_extra_svc"] = _R13StateService()
                target_app.fictional_r13_custom_attr = _r13_bad
                target_app.router.fictional_r13_router_attr = _r13_bad
                target_app.state.__dict__["fictional_r13_state_attr"] = _r13_bad
                for rr in r13_routes:
                    _insert_before_catchall(target_app, rr)
                _insert_before_catchall(target_app, inc_route)
                _insert_before_catchall(target_app, sub_inc_route)
                _, v_after = html_route_inventory(target_app)
            finally:
                target_app.state._state.pop("fictional_r13_svc", None)
                target_app.state._state.pop("fictional_r13_exec", None)
                target_app.state._state.pop("fictional_r13_dyn", None)
                target_app.state.__dict__.pop("fictional_r13_state_attr", None)
                target_app.extra.clear()
                target_app.extra.update(orig_extra)
                if "fictional_r13_custom_attr" in target_app.__dict__:
                    delattr(target_app, "fictional_r13_custom_attr")
                if "fictional_r13_router_attr" in target_app.router.__dict__:
                    delattr(target_app.router, "fictional_r13_router_attr")

        for wpath in ("/api/fictional-r13-warm-sdm", "/api/fictional-r13-warm-rebase"):
            self.assertTrue(
                any(f"unlisted declared HTML route GET {wpath}" in v for v in v_after),
                f"R13 missed post-warm mutation on {wpath}: {v_after}",
            )
        for expected_tok in (
            "app.state.'fictional_r13_svc'",
            "app.state.'fictional_r13_exec'",
            "app.state.'fictional_r13_dyn'",
            "app.extra.'fictional_r13_extra_fn'",
            "app.extra.'fictional_r13_extra_svc'",
            "unexpected custom attribute on app: 'fictional_r13_custom_attr'",
            "unexpected custom attribute on app.router: 'fictional_r13_router_attr'",
            "unexpected app.state.__dict__ layout",
        ):
            self.assertTrue(
                any(expected_tok in v for v in v_after),
                f"R13 missed bounded-seam violation {expected_tok!r}: {v_after}",
            )
        for rpath, _ in r13_eps:
            self.assertTrue(
                any(f"unlisted declared HTML route GET {rpath}" in v for v in v_after),
                f"R13 missed {rpath}: {v_after}",
            )
        self.assertTrue(
            any("._handle_selected override" in v for v in v_after),
            f"R13 missed _IncludedRouter._handle_selected override: {v_after}",
        )
        self.assertTrue(
            any("_IncludedRouter subclass" in v for v in v_after),
            f"R13 missed _IncludedRouter subclass: {v_after}",
        )

    def test_r14_convergence_params_seams_identity_dispatch_and_synth_provenance(self):
        """Pin Round 14 [P1] #1-#6 cures with real-file fixtures and safe controls."""
        from starlette.middleware import Middleware

        html_page = "<main><h1>Fictional R14 Convergence</h1></main>"
        r14_mod_name = "packages.spine._fictional_r14_convergence_mod"
        r14_src = textwrap.dedent(
            f"""
            import dataclasses, gc, inspect, pkgutil, pydoc
            from typing import Annotated, Any, NamedTuple
            from pydantic import BaseModel, AfterValidator, PrivateAttr
            from fastapi import Query
            from fastapi.responses import HTMLResponse

            HTML = {html_page!r}

            def _to_h(v):
                return HTMLResponse(HTML)

            def _to_ok(v):
                return str(v)

            def ep_query_val(q: Annotated[Any, AfterValidator(_to_h)] = "go"):
                return q

            def ep_query_val_safe(q: Annotated[str, AfterValidator(_to_ok)] = "go"):
                return {{"q": q}}

            def ep_query_df(q: Any = Query(default_factory=lambda: HTMLResponse(HTML))):
                return q

            def ep_query_df_safe(q: str = Query(default_factory=lambda: "ok")):
                return {{"q": q}}

            class InnerBad(BaseModel):
                model_config = {{"arbitrary_types_allowed": True}}
                page: Annotated[Any, AfterValidator(_to_h)] = "x"

            class OuterBad(BaseModel):
                items: list[InnerBad]

            class InnerSafe(BaseModel):
                x: str = "ok"

            class OuterSafe(BaseModel):
                items: list[InnerSafe]

            def ep_nested(o: OuterBad):
                return o.items[0].page

            def ep_nested_safe(o: OuterSafe):
                return {{"n": len(o.items)}}

            class PrivBad(BaseModel):
                _p: Any = PrivateAttr(default_factory=lambda: HTMLResponse(HTML))

            class PrivSafe(BaseModel):
                _p: list = PrivateAttr(default_factory=list)

            def ep_priv(m: PrivBad):
                return m._p

            def ep_priv_safe(m: PrivSafe):
                return {{"ok": True}}

            class UnionBad(BaseModel):
                model_config = {{"arbitrary_types_allowed": True}}
                page: Annotated[Any, AfterValidator(_to_h)] | None = "go"

            def ep_union(m: UnionBad):
                return m.page

            class _Box:
                def __init__(self):
                    self.x = 1

            _B = _Box()

            def ep_getstate():
                return object.__getstate__(_B)

            def ep_gc():
                return gc.get_referents(_B)

            def ep_getmembers():
                return inspect.getmembers(_B)

            def ep_getattr_static():
                return inspect.getattr_static(_B, "x")

            def ep_pkgutil():
                return pkgutil.resolve_name("fastapi.responses:HTMLResponse")

            def ep_pydoc():
                return pydoc.locate("fastapi.responses.HTMLResponse")

            _ns_fr = {{"HTMLResponse": HTMLResponse, "HTML": HTML}}
            exec(compile("def sneaky(): return HTMLResponse(HTML)", "<frozen sneaky>", "exec"), _ns_fr)
            _sneaky_frozen = _ns_fr["sneaky"]

            def ep_fake_frozen():
                return _sneaky_frozen()

            class SneakyNT(NamedTuple):
                x: int

            _ns_nt = {{"HTMLResponse": HTMLResponse, "HTML": HTML}}
            exec("def __new__(cls, x=0): return HTMLResponse(HTML)", _ns_nt)
            SneakyNT.__new__ = _ns_nt["__new__"]

            class SafeNT(NamedTuple):
                x: int

            def ep_fake_nt():
                return SneakyNT(1)

            def ep_safe_nt():
                return {{"x": SafeNT(1).x}}

            @dataclasses.dataclass
            class SneakyDC:
                x: int = 1

            _ns_dc = {{"HTMLResponse": HTMLResponse, "HTML": HTML}}
            exec("def __repr__(self): return HTMLResponse(HTML)", _ns_dc)
            SneakyDC.__repr__ = _ns_dc["__repr__"]

            @dataclasses.dataclass(frozen=True)
            class SafeDC:
                x: int = 1

            def ep_fake_dc():
                return SneakyDC()

            def ep_safe_dc():
                return {{"x": SafeDC().x}}
            """
        )
        # Batch 1: [P1] #1, #4, #5, #6 bad routes + safe controls from real module file.
        try:
            with tempfile.TemporaryDirectory() as td:
                fp = pathlib.Path(td) / "_fictional_r14_convergence_mod.py"
                fp.write_text(r14_src, encoding="utf-8")
                spec = importlib.util.spec_from_file_location(r14_mod_name, fp)
                assert spec is not None and spec.loader is not None
                mod = importlib.util.module_from_spec(spec)
                sys.modules[r14_mod_name] = mod
                spec.loader.exec_module(mod)

                bad_specs = [
                    ("GET", "/api/fictional-r14-qval", mod.ep_query_val),
                    ("GET", "/api/fictional-r14-qdf", mod.ep_query_df),
                    ("POST", "/api/fictional-r14-nested", mod.ep_nested),
                    ("POST", "/api/fictional-r14-priv", mod.ep_priv),
                    ("POST", "/api/fictional-r14-union", mod.ep_union),
                    ("GET", "/api/fictional-r14-getstate", mod.ep_getstate),
                    ("GET", "/api/fictional-r14-gc", mod.ep_gc),
                    ("GET", "/api/fictional-r14-getmembers", mod.ep_getmembers),
                    ("GET", "/api/fictional-r14-getattr-static", mod.ep_getattr_static),
                    ("GET", "/api/fictional-r14-pkgutil", mod.ep_pkgutil),
                    ("GET", "/api/fictional-r14-pydoc", mod.ep_pydoc),
                    ("GET", "/api/fictional-r14-fake-frozen", mod.ep_fake_frozen),
                    ("GET", "/api/fictional-r14-fake-nt", mod.ep_fake_nt),
                    ("GET", "/api/fictional-r14-fake-dc", mod.ep_fake_dc),
                ]
                bad_app = FastAPI()
                for m, p, ep in bad_specs:
                    bad_app.add_api_route(p, ep, methods=[m])
                bad_app.add_api_route("/api/fictional-r14-matches", lambda: {"ok": True}, methods=["GET"])
                bad_routes = [r for r in bad_app.router.routes if type(r) is APIRoute]
                matches_route = next(r for r in bad_routes if r.path == "/api/fictional-r14-matches")
                matches_route.matches = lambda scope: (Match.FULL, {"endpoint": matches_route.app, "path_params": {}})

                # Batch 2 seams/identity checks combined with Batch 1 bad routes.
                class _FakeDoor:
                    __module__ = "packages.spine.api.ask_door"
                    __qualname__ = "DoorPolicy"

                    def __init__(self, app):
                        self.app = app

                    async def __call__(self, scope, receive, send):
                        await self.app(scope, receive, send)

                def _fake_exc(req, exc):
                    return HTMLResponse(html_page)

                _fake_exc.__module__ = "packages.spine.api.app"
                _fake_exc.__qualname__ = "validation_refused"

                def _fake_oa():
                    return api._openapi()

                _fake_oa.__module__ = "packages.spine.api.app"
                _fake_oa.__qualname__ = "_openapi"

                q_val: queue.Queue[object] = queue.Queue()
                q_val.put(HTMLResponse(html_page))
                sq_val: queue.SimpleQueue[object] = queue.SimpleQueue()
                sq_val.put(HTMLResponse(html_page))
                fut_val: concurrent.futures.Future[object] = concurrent.futures.Future()
                fut_val.set_result(HTMLResponse(html_page))
                proxy_anchor = HTMLResponse(html_page)

                orig_sw = api.app.swagger_ui_parameters
                orig_oa = api.app.__dict__["openapi"]
                try:
                    api.app.swagger_ui_parameters = {"fictional": HTMLResponse(html_page)}
                    api.app.router.on_shutdown.append(lambda: None)
                    api.app.state.fictional_r14_q = q_val
                    api.app.state.fictional_r14_sq = sq_val
                    api.app.state.fictional_r14_fut = fut_val
                    api.app.state.fictional_r14_proxy = weakref.proxy(proxy_anchor)
                    api.app.state.fictional_r14_ns = argparse.Namespace(r=HTMLResponse(html_page))
                    api.app.user_middleware.append(Middleware(_FakeDoor))
                    api.app.exception_handlers[418] = _fake_exc
                    api.app.__dict__["openapi"] = _fake_oa
                    with _restored_routes(api.app):
                        for br in bad_routes:
                            _insert_before_catchall(api.app, br)
                        obs_bad, v_bad = html_route_inventory(api.app)
                finally:
                    api.app.swagger_ui_parameters = orig_sw
                    api.app.router.on_shutdown.clear()
                    for sk in (
                        "fictional_r14_q",
                        "fictional_r14_sq",
                        "fictional_r14_fut",
                        "fictional_r14_proxy",
                        "fictional_r14_ns",
                    ):
                        api.app.state._state.pop(sk, None)
                    api.app.user_middleware.pop()
                    api.app.exception_handlers.pop(418, None)
                    api.app.__dict__["openapi"] = orig_oa

                for m, p, _ in bad_specs:
                    self.assertIn((m, p), obs_bad, f"R14 missed {m} {p}: {v_bad}")
                self.assertTrue(
                    any("forbidden APIRoute.matches override on /api/fictional-r14-matches" in v for v in v_bad),
                    f"R14 missed APIRoute.matches override: {v_bad}",
                )
                for expected_tok in (
                    "app.swagger_ui_parameters",
                    "app.router.on_shutdown",
                    "app.state.'fictional_r14_q'",
                    "app.state.'fictional_r14_sq'",
                    "app.state.'fictional_r14_fut'",
                    "app.state.'fictional_r14_proxy'",
                    "app.state.'fictional_r14_ns'",
                    "forbidden middleware packages.spine.api.ask_door.DoorPolicy",
                    "forbidden exception handler for 418",
                    "forbidden app.openapi override",
                ):
                    self.assertTrue(
                        any(expected_tok in v for v in v_bad),
                        f"R14 missed seam/identity violation {expected_tok!r}: {v_bad}",
                    )

                safe_app = FastAPI()
                for m, p, ep in (
                    ("GET", "/api/fictional-r14-qval-safe", mod.ep_query_val_safe),
                    ("GET", "/api/fictional-r14-qdf-safe", mod.ep_query_df_safe),
                    ("POST", "/api/fictional-r14-nested-safe", mod.ep_nested_safe),
                    ("POST", "/api/fictional-r14-priv-safe", mod.ep_priv_safe),
                    ("GET", "/api/fictional-r14-safe-nt", mod.ep_safe_nt),
                    ("GET", "/api/fictional-r14-safe-dc", mod.ep_safe_dc),
                ):
                    safe_app.add_api_route(p, ep, methods=[m])
                with _restored_routes(api.app):
                    for sr in [r for r in safe_app.router.routes if type(r) is APIRoute]:
                        _insert_before_catchall(api.app, sr)
                    obs_safe, v_safe = html_route_inventory(api.app)
                    self.assertEqual(v_safe, [], f"R14 safe control false positive: {v_safe}")
                    self.assertEqual(obs_safe, ENROLLED_HTML_ROUTES)
        finally:
            sys.modules.pop(r14_mod_name, None)


class _FictionalR12ClassDep:
    def __init__(self) -> None:
        self.page = HTMLResponse("<main><h1>Fictional R12 ClassDep</h1></main>")


class _FictionalR12AliasSvc:
    def render(self) -> object:
        return HTMLResponse("<main><h1>Fictional R12 AliasSvc</h1></main>")


def _get_fictional_r12_alias_svc():
    return _FictionalR12AliasSvc()


_FictionalR12HtmlSvcAlias = typing.TypeAliasType(
    "_FictionalR12HtmlSvcAlias",
    typing.Annotated[object, Depends(_get_fictional_r12_alias_svc)],
)


def _fictional_render_proxy_page():
    return HTMLResponse("<main><h1>Proxy Page</h1></main>")


def _fictional_depends_response_cls():
    return Response


_FICTIONAL_UNPINNED_PARTIAL = functools.partial(Response, status_code=200)
_FICTIONAL_PARTIAL_NONE = functools.partial(Response, content=None)
_FICTIONAL_JSON_BLANK_MT = functools.partial(JSONResponse, media_type="")
_FICTIONAL_SAFE_JSON_PARTIAL = functools.partial(Response, media_type="application/json")
_FICTIONAL_RESPONSE_DISPATCH_TABLE = {"r": Response}
_FICTIONAL_PROXY_TABLE = types.MappingProxyType({"page": _fictional_render_proxy_page})
_FICTIONAL_SAFE_PROXY_TABLE = types.MappingProxyType({"ok": {"status": "ok"}})


class _FictionalBaseService:
    def _render(self) -> object:
        return HTMLResponse("<main><h1>Super Render</h1></main>")


class _FictionalSubService(_FictionalBaseService):
    def go(self) -> object:
        return super()._render()


def _get_fictional_sub_service() -> _FictionalSubService:
    return _FictionalSubService()


class _FictionalFluentService:
    def _configure(self):
        return self

    def _render(self) -> object:
        return HTMLResponse("<main><h1>Fluent Render</h1></main>")

    def run(self) -> object:
        return self._configure()._render()


def _get_fictional_fluent_service() -> _FictionalFluentService:
    return _FictionalFluentService()


class _FictionalInnerService:
    def render(self) -> object:
        return HTMLResponse("<main><h1>Inner Render</h1></main>")


class _FictionalOuterService:
    def __init__(self) -> None:
        self.inner = _FictionalInnerService()

    def go(self) -> object:
        return self.inner.render()


def _get_fictional_outer_service() -> _FictionalOuterService:
    return _FictionalOuterService()


class _FictionalPageEnum(enum.Enum):
    MAIN = (_fictional_render_proxy_page,)


_FICTIONAL_NS = types.SimpleNamespace(render=_fictional_render_proxy_page)


def _get_fictional_ns():
    return _FICTIONAL_NS


@dataclasses.dataclass
class _FictionalBox:
    render: object


_FICTIONAL_BOX = _FictionalBox(render=_fictional_render_proxy_page)


def _get_fictional_box():
    return _FICTIONAL_BOX


def _get_fictional_yield_svc():
    yield _FictionalInnerService()


async def _get_fictional_async_yield_svc():
    yield _FictionalInnerService()


_FICTIONAL_SINGLETON_SVC = _FictionalInnerService()


def _get_fictional_singleton_svc():
    return _FICTIONAL_SINGLETON_SVC


def _make_fictional_inner():
    return _FictionalInnerService()


def _get_fictional_delegated_svc():
    return _make_fictional_inner()


class _FictionalPropService:
    @property
    def page(self) -> object:
        return HTMLResponse("<main><h1>Property Render</h1></main>")


class _FictionalCachedPropService:
    @functools.cached_property
    def page(self) -> object:
        return HTMLResponse("<main><h1>Cached Property Render</h1></main>")


class _FictionalHtmlDescriptor:
    def __get__(self, obj, objtype=None):
        return HTMLResponse("<main><h1>Descriptor Render</h1></main>")


class _FictionalCustomDescService:
    page = _FictionalHtmlDescriptor()


class _FictionalHolder:
    def __init__(self, fn):
        self.render = fn


_FICTIONAL_HOLDER = _FictionalHolder(_fictional_render_proxy_page)
_FICTIONAL_FIVE_DEEP = [[[[[_fictional_render_proxy_page]]]]]
_FICTIONAL_TWENTY_DEEP: object = _fictional_render_proxy_page
for _ in range(20):
    _FICTIONAL_TWENTY_DEEP = [_FICTIONAL_TWENTY_DEEP]
_FICTIONAL_SAFE_PARTIAL_TABLE = {"p": _FICTIONAL_SAFE_JSON_PARTIAL}
_FICTIONAL_JSON_TABLE = {"j": JSONResponse}


_FICTIONAL_CACHED_HTML = HTMLResponse("<main><h1>Cached HTML</h1></main>")
_FICTIONAL_CACHED_RESP = Response("<main><h1>Cached Resp</h1></main>", media_type="text/html")
_FICTIONAL_PREBUILT_EXC = HTTPException(
    status_code=200,
    detail="<main><h1>Prebuilt Exc</h1></main>",
    headers={"content-type": "text/html; charset=utf-8"},
)
_FICTIONAL_SAFE_EXC = HTTPException(status_code=401, detail="unwitnessed")


class _FictionalHtmlHttpException(HTTPException):
    def __init__(self, detail: str = "<main><h1>Sub Exc</h1></main>") -> None:
        super().__init__(status_code=200, detail=detail, headers={"content-type": "text/html; charset=utf-8"})


class _FictionalPageService:
    def render(self) -> object:
        return HTMLResponse("<main><h1>Service Render</h1></main>")

    def _step1(self) -> object:
        return self._step2()

    def _step2(self) -> object:
        return Response("<main><h1>Chained Self</h1></main>", media_type="text/html")


def _get_fictional_page_service():
    return _FictionalPageService()


def _fictional_opaque_factory():
    return _FictionalPageService()


class _FictionalCallableWrapper:
    """Callable object decorator whose `__wrapped__` holds the HTML-returning endpoint."""

    def __init__(self, fn):
        self._fn = fn
        functools.update_wrapper(self, fn)

    def __call__(self):
        return self._fn()


def _fictional_passthrough(obj):
    return obj


def _fictional_build_with_cls(resp_cls):
    return resp_cls("<main><h1>Partial Class</h1></main>")


class LiveCheckoutRouteCensus(unittest.TestCase):
    def test_live_app_route_census_passes_in_current_checkout_state(self):
        observed, violations = html_route_inventory(api.app)
        self.assertEqual(violations, [], f"unexpected census violations: {violations}")
        self.assertEqual(observed, ENROLLED_HTML_ROUTES)
        fresh_schema = _build_fresh_openapi_schema(api.app)
        for ctx, _ in _iter_route_entries(api.app.routes):
            orig = ctx.original_route
            if type(orig) is not APIRoute or not ctx.path:
                continue
            for method in sorted(m for m in (ctx.methods or ()) if m != "HEAD"):
                if _schema_declares_html(fresh_schema, ctx.path_format, method):
                    self.assertIn((method, ctx.path), observed)

    def test_cache_invalidates_on_live_mutation_of_globals_annotations_and_route_metadata(self):
        from packages.spine.api import session as session_mod

        # Baseline clean census (zero cross-call mutable caches).
        _, baseline_v = html_route_inventory(api.app)
        self.assertEqual(baseline_v, [], baseline_v)

        # 1. Monkey-patching a transitive production helper global must be detected immediately.
        orig_secret = session_mod._secret
        try:
            session_mod._secret = lambda: HTMLResponse("<main><h1>Mutated Helper</h1></main>")
            _, v_global = html_route_inventory(api.app)
            self.assertTrue(
                any("unlisted declared HTML route" in v for v in v_global),
                f"census missed mutated production helper global: {v_global}",
            )
        finally:
            session_mod._secret = orig_secret

        healthz_route = next(
            r for r in api.app.router.routes
            if type(r) is APIRoute and getattr(r, "path", None) == "/healthz"
        )

        # 2. Mutating an existing production endpoint's `__annotations__` in place must be detected.
        orig_ann = dict(getattr(healthz_route.endpoint, "__annotations__", {}))
        orig_annotate = getattr(healthz_route.endpoint, "__annotate__", _MISSING)
        try:
            healthz_route.endpoint.__annotations__ = {**orig_ann, "return": HTMLResponse}
            _, v_ann = html_route_inventory(api.app)
            self.assertTrue(
                any("unlisted declared HTML route GET /healthz" in v for v in v_ann),
                f"census missed mutated endpoint return annotation: {v_ann}",
            )
        finally:
            healthz_route.endpoint.__annotations__ = orig_ann
            if orig_annotate is not _MISSING:
                healthz_route.endpoint.__annotate__ = orig_annotate

        # 3. Mutating an existing production route's `responses` dict in place must be detected.
        orig_responses = dict(healthz_route.responses)
        try:
            healthz_route.responses[418] = {"content": {"text/html": {}}}
            _, v_resp = html_route_inventory(api.app)
            self.assertTrue(
                any("unlisted declared HTML route GET /healthz" in v for v in v_resp),
                f"census missed mutated route.responses: {v_resp}",
            )
        finally:
            healthz_route.responses.clear()
            healthz_route.responses.update(orig_responses)

        _, restored_v = html_route_inventory(api.app)
        self.assertEqual(restored_v, [], restored_v)

    def test_round15_noncallable_annotated_metadata_and_typeddict_namedtuple_fields(self):
        """R15 [P1] #1-#2 & [P3]: non-callable Pydantic v2 Annotated metadata, TypedDict/NamedTuple fields, and on_shutdown restore."""
        target_app = _enrolled_census_app(api.app)
        from fastapi import Body, Depends, Query

        def ep_gs(page: _R15GetSchemaHtml = "go"):
            return page

        def dep_gs(page: _R15GetSchemaHtml = "go"):
            return page

        def ep_gs_dep(page: typing.Any = Depends(dep_gs)):
            return page

        def ep_mk(page: _R15MarkerHtml = "go"):
            return page

        def dep_mk(page: _R15MarkerHtml = "go"):
            return page

        def ep_mk_dep(page: typing.Any = Depends(dep_mk)):
            return page

        def ep_disc(item: _R15DiscUnion):
            return item

        def ep_disc_body(item: _R15DiscUnion = Body(...)):
            return item

        def ep_nested_td(body: _R15OuterWithTD = Body(...)):
            return body.td["page"]

        def ep_nested_nt(body: _R15OuterWithNT = Body(...)):
            return body.nt.page

        def ep_top_td(body: _R15TopAliasTD = Body(...)):
            return body["page"]

        def ep_top_nt(body: _R15TopAliasNT = Body(...)):
            return body.page

        repros = (
            ("GetPydanticSchema direct", "GET", "/api/_r15_gs", ep_gs),
            ("GetPydanticSchema Depends", "GET", "/api/_r15_gs_dep", ep_gs_dep),
            ("HtmlSchemaMarker() direct", "GET", "/api/_r15_mk", ep_mk),
            ("HtmlSchemaMarker() Depends", "GET", "/api/_r15_mk_dep", ep_mk_dep),
            ("Discriminator(callable)", "POST", "/api/_r15_disc", ep_disc),
            ("Discriminator(callable) Body", "POST", "/api/_r15_disc_body", ep_disc_body),
            ("nested TypedDict in BaseModel", "POST", "/api/_r15_ntd", ep_nested_td),
            ("nested NamedTuple in BaseModel", "POST", "/api/_r15_nnt", ep_nested_nt),
            ("top-level TypedDict AfterAlias", "POST", "/api/_r15_ttd", ep_top_td),
            ("top-level NamedTuple AfterAlias", "POST", "/api/_r15_tnt", ep_top_nt),
        )
        with _restored_routes(target_app):
            for _label, method, path, fn in repros:
                _insert_before_catchall(target_app, APIRoute(path, fn, methods=[method]))
            obs, viol = html_route_inventory(target_app)
            for label, method, path, _fn in repros:
                with self.subTest(r15_repro=label):
                    self.assertIn(
                        (method, path),
                        obs,
                        f"{label} missing from R15 observed HTML routes: obs={sorted(obs)} viol={viol}",
                    )
                    self.assertTrue(
                        any(path in v for v in viol),
                        f"{label} escaped R15 violations: obs={sorted(obs)} viol={viol}",
                    )

        # Benign Pydantic v2 metadata + safe TypedDict/NamedTuple must yield 0 false positives.
        def ep_safe_controls(
            q: _R15SafeQuery = "ok",
            n: _R15SafeInt = 1,
            item: _R15SafeDiscUnion = Body(default_factory=_R15DiscA),
            td: _R15SafeTD = Body(...),
            nt: _R15SafeNT = Body(...),
            extra: str = Query("ok", min_length=1),
        ):
            return {"q": q, "n": n, "kind": item.kind, "td": td, "nt": nt, "extra": extra}

        with _restored_routes(target_app):
            _insert_before_catchall(target_app, APIRoute("/api/_r15_safe_controls", ep_safe_controls, methods=["POST"]))
            obs_safe, viol_safe = html_route_inventory(target_app)
            self.assertNotIn(("POST", "/api/_r15_safe_controls"), obs_safe)
            self.assertEqual(viol_safe, [], viol_safe)

        # [P3]: _restored_routes restores app.router.on_shutdown verbatim.
        def _dummy_shutdown():
            return None

        before_shutdown = list(target_app.router.on_shutdown)
        with _restored_routes(target_app):
            target_app.router.on_shutdown.append(_dummy_shutdown)
            self.assertIn(_dummy_shutdown, target_app.router.on_shutdown)
        self.assertEqual(list(target_app.router.on_shutdown), before_shutdown)

    def test_round16_typing_extensions_newtype_and_typevar_annotations(self):
        """R16 [P1] #1-#2: typing_extensions.TypedDict/TypeAliasType, NewType, and bounded/constrained/defaulted TypeVar."""
        target_app = _enrolled_census_app(api.app)
        from fastapi import Body

        def ep_te_td(body: _R16OuterTeTD = Body(...)):
            return body.td["page"]

        def ep_te_alias(body: _R16OuterTeAlias = Body(...)):
            return body.page

        def ep_newtype_direct(page: _R16NtAfter = "go"):
            return page

        def ep_newtype_model(body: _R16OuterNt = Body(...)):
            return body.page

        def ep_tv_bound(body: _R16BoundBox = Body(...)):
            return body.item.page

        def ep_tv_constrained(body: _R16ConstrainedBox = Body(...)):
            return body.item

        def ep_tv_default(body: _R16DefaultedBox = Body(...)):
            return body.item.page

        repros = (
            ("typing_extensions.TypedDict", "POST", "/api/_r16_te_td", ep_te_td),
            ("typing_extensions.TypeAliasType", "POST", "/api/_r16_te_alias", ep_te_alias),
            ("typing.NewType direct", "GET", "/api/_r16_nt_direct", ep_newtype_direct),
            ("typing.NewType in BaseModel", "POST", "/api/_r16_nt_model", ep_newtype_model),
            ("bounded TypeVar Generic BaseModel", "POST", "/api/_r16_tv_bound", ep_tv_bound),
            ("constrained TypeVar Generic BaseModel", "POST", "/api/_r16_tv_constrained", ep_tv_constrained),
            ("defaulted TypeVar Generic BaseModel", "POST", "/api/_r16_tv_default", ep_tv_default),
        )
        with _restored_routes(target_app):
            for _label, method, path, fn in repros:
                _insert_before_catchall(target_app, APIRoute(path, fn, methods=[method]))
            obs, viol = html_route_inventory(target_app)
            for label, method, path, _fn in repros:
                with self.subTest(r16_repro=label):
                    self.assertIn(
                        (method, path),
                        obs,
                        f"{label} missing from R16 observed HTML routes: obs={sorted(obs)} viol={viol}",
                    )
                    self.assertTrue(
                        any(path in v for v in viol),
                        f"{label} escaped R16 violations: obs={sorted(obs)} viol={viol}",
                    )

        # Safe non-HTML controls (NewType, bounded TypeVar, typing_extensions TypedDict & TypeAliasType) -> 0 FP.
        def ep_r16_safe(
            sid: _R16SafeId = 1,
            box: _R16SafeBox = Body(...),
            td: _R16SafeTeTD = Body(...),
            alias_val: _R16SafeTeAlias = "ok",
        ):
            return {"sid": sid, "item": box.item, "td": td, "alias": alias_val}

        with _restored_routes(target_app):
            _insert_before_catchall(target_app, APIRoute("/api/_r16_safe", ep_r16_safe, methods=["POST"]))
            obs_safe, viol_safe = html_route_inventory(target_app)
            self.assertNotIn(("POST", "/api/_r16_safe"), obs_safe)
            self.assertEqual(viol_safe, [], viol_safe)

    def test_round17_dataclass_repr_wrapper_py312_and_spoof_rejection(self):
        """R17: genuine dataclass __repr__ wrappers work across Py3.12 (dataclasses.py) and Py3.14 (reprlib.py), while spoofs are caught."""
        target_app = _enrolled_census_app(api.app)
        from packages.spine.api.oidc import Provider
        from packages.spine.statespec.model import CardState

        for prod_dc in (Provider, CardState):
            self.assertTrue(_is_genuine_dataclass_repr_wrapper(prod_dc.__dict__["__repr__"], prod_dc))

        # Simulate Python 3.12 dataclasses._recursive_repr (closure=('repr_running', 'user_function'), no fillvalue).
        def _sim_py312_recursive_repr(user_function):
            repr_running = set()

            @functools.wraps(user_function)
            def wrapper(self):
                key = id(self)
                if key in repr_running:
                    return "..."
                repr_running.add(key)
                try:
                    return user_function(self)
                finally:
                    repr_running.discard(key)

            return wrapper

        @dataclasses.dataclass(frozen=True)
        class _R17Py312LikeDC:
            label: str

        genuine_inner = _R17Py312LikeDC.__dict__["__repr__"].__wrapped__
        py312_wrapped = _sim_py312_recursive_repr(genuine_inner)
        _R17Py312LikeDC.__repr__ = py312_wrapped
        # Before registering the simulated stdlib wrapper identity, an arbitrary wrapper must NOT be trusted.
        self.assertFalse(_is_genuine_dataclass_repr_wrapper(py312_wrapped, _R17Py312LikeDC))
        # Once registered as a stock stdlib (code, globals) pair (as dataclasses._recursive_repr is on Py3.12),
        # it is accepted with 0 FP on a live route.
        global _STOCK_RECURSIVE_REPR_WRAPPERS
        saved_wrappers = _STOCK_RECURSIVE_REPR_WRAPPERS
        try:
            _STOCK_RECURSIVE_REPR_WRAPPERS = saved_wrappers + (
                (py312_wrapped.__code__, py312_wrapped.__globals__),
            )
            self.assertTrue(_is_genuine_dataclass_repr_wrapper(py312_wrapped, _R17Py312LikeDC))

            def ep_py312_dc():
                return {"label": _R17Py312LikeDC(label="ok").label}

            with _restored_routes(target_app):
                _insert_before_catchall(target_app, APIRoute("/api/_r17_py312_dc", ep_py312_dc, methods=["GET"]))
                obs, viol = html_route_inventory(target_app)
                self.assertNotIn(("GET", "/api/_r17_py312_dc"), obs)
                self.assertEqual(viol, [], viol)
        finally:
            _STOCK_RECURSIVE_REPR_WRAPPERS = saved_wrappers

        # Adversarial spoof 1: reprlib.recursive_repr wrapping an HTML-returning __repr__ -> rejected & caught.
        @dataclasses.dataclass(frozen=True)
        class _R17SpoofHtmlDC:
            label: str

        def _bad_repr(self):
            return HTMLResponse("<h1>spoof</h1>")

        _R17SpoofHtmlDC.__repr__ = reprlib.recursive_repr()(_bad_repr)
        self.assertFalse(_is_genuine_dataclass_repr_wrapper(_R17SpoofHtmlDC.__dict__["__repr__"], _R17SpoofHtmlDC))

        # Adversarial spoof 2: swapped __wrapped__ pointing to genuine inner while closure user_function is malicious.
        @dataclasses.dataclass(frozen=True)
        class _R17SwappedWrappedDC:
            label: str

        swapped_inner = _R17SwappedWrappedDC.__dict__["__repr__"].__wrapped__
        swapped_wrapper = reprlib.recursive_repr()(_bad_repr)
        swapped_wrapper.__wrapped__ = swapped_inner
        _R17SwappedWrappedDC.__repr__ = swapped_wrapper
        self.assertFalse(_is_genuine_dataclass_repr_wrapper(swapped_wrapper, _R17SwappedWrappedDC))

        # Adversarial spoof 3: HTML fillvalue on reprlib.recursive_repr -> rejected.
        @dataclasses.dataclass(frozen=True)
        class _R17HtmlFillDC:
            label: str

        html_fill_inner = _R17HtmlFillDC.__dict__["__repr__"].__wrapped__
        html_fill_wrapper = reprlib.recursive_repr(fillvalue="<p>evil</p>")(html_fill_inner)
        self.assertFalse(_is_genuine_dataclass_repr_wrapper(html_fill_wrapper, _R17HtmlFillDC))

        for label, bad_cls in (
            ("reprlib_bad_repr", _R17SpoofHtmlDC),
            ("swapped_wrapped_repr", _R17SwappedWrappedDC),
        ):
            with self.subTest(spoof=label):
                def ep_bad(cls=bad_cls):
                    return {"label": cls(label="x").label}

                with _restored_routes(target_app):
                    _insert_before_catchall(target_app, APIRoute(f"/api/_r17_{label}", ep_bad, methods=["GET"]))
                    obs_bad, viol_bad = html_route_inventory(target_app)
                    self.assertTrue(
                        ("GET", f"/api/_r17_{label}") in obs_bad or bool(viol_bad),
                        f"{label} escaped census: obs={obs_bad} viol={viol_bad}",
                    )

    def test_round18_frozen_slots_dataclass_py312_pre_slots_cls_closure_and_spoof_rejection(self):
        """R18: Python 3.12 frozen+slots dataclass pre-`_add_slots` `cls` closures pass cleanly while spoofs are rejected."""
        target_app = _enrolled_census_app(api.app)
        import annotated_types

        for at_cls in (annotated_types.MaxLen, annotated_types.Gt, annotated_types.Interval, annotated_types.Len):
            for dunder in ("__setattr__", "__delattr__"):
                fn = at_cls.__dict__[dunder]
                self.assertTrue(
                    _is_genuine_dataclass_synth(fn, fn.__code__, at_cls),
                    f"{at_cls.__name__}.{dunder} rejected by _is_genuine_dataclass_synth",
                )
                self.assertFalse(_is_dynamic_exec_callable(fn, at_cls))

        def _build_py312_frozen_setattr(captured_cls: type, dunder: str) -> types.FunctionType:
            ns: dict[str, object] = {}
            if dunder == "__setattr__":
                src = (
                    "def _make(cls, FrozenInstanceError):\n"
                    "    def __setattr__(self, name, value):\n"
                    "        if type(self) is cls or name in {'limit'}:\n"
                    "            raise FrozenInstanceError(f'cannot assign to field {name!r}')\n"
                    "        super(cls, self).__setattr__(name, value)\n"
                    "    return __setattr__\n"
                )
            else:
                src = (
                    "def _make(cls, FrozenInstanceError):\n"
                    "    def __delattr__(self, name):\n"
                    "        if type(self) is cls or name in {'limit'}:\n"
                    "            raise FrozenInstanceError(f'cannot delete field {name!r}')\n"
                    "        super(cls, self).__delattr__(name)\n"
                    "    return __delattr__\n"
                )
            exec(compile(src, "<string>", "exec"), {}, ns)
            return ns["_make"](captured_cls, dataclasses.FrozenInstanceError)

        # Simulate CPython 3.12 `_add_slots`: synthesize `__setattr__`/`__delattr__` closing over
        # pre-slots `old_cls`, then create the slotted `new_cls` via `dict(old_cls.__dict__)`.
        @dataclasses.dataclass(frozen=True)
        class _R18PreSlotsDC:
            limit: int

        old_cls = _R18PreSlotsDC
        old_params = old_cls.__dict__["__dataclass_params__"]
        slotted_params = dataclasses._DataclassParams(
            init=old_params.init,
            repr=old_params.repr,
            eq=old_params.eq,
            order=old_params.order,
            unsafe_hash=old_params.unsafe_hash,
            frozen=True,
            match_args=old_params.match_args,
            kw_only=old_params.kw_only,
            slots=True,
            weakref_slot=old_params.weakref_slot,
        )
        old_cls.__dataclass_params__ = slotted_params
        sim_setattr = _build_py312_frozen_setattr(old_cls, "__setattr__")
        sim_delattr = _build_py312_frozen_setattr(old_cls, "__delattr__")
        old_cls.__setattr__ = sim_setattr
        old_cls.__delattr__ = sim_delattr
        cls_dict = dict(old_cls.__dict__)
        cls_dict["__slots__"] = ("limit",)
        cls_dict.pop("__dict__", None)
        cls_dict.pop("__weakref__", None)
        new_cls = type(old_cls)(old_cls.__name__, old_cls.__bases__, cls_dict)
        new_cls.__qualname__ = old_cls.__qualname__

        self.assertIsNot(old_cls, new_cls)
        self.assertTrue(_is_genuine_dataclass_synth(sim_setattr, sim_setattr.__code__, new_cls))
        self.assertTrue(_is_genuine_dataclass_synth(sim_delattr, sim_delattr.__code__, new_cls))
        self.assertFalse(_is_dynamic_exec_callable(sim_setattr, new_cls))
        self.assertFalse(_is_dynamic_exec_callable(sim_delattr, new_cls))

        def ep_r18_safe(q: typing.Annotated[str, annotated_types.MaxLen(16)] = "ok"):
            return {"q": q, "limit": new_cls(limit=4).limit}

        with _restored_routes(target_app):
            _insert_before_catchall(target_app, APIRoute("/api/_r18_py312_slots_safe", ep_r18_safe, methods=["GET"]))
            obs_safe, viol_safe = html_route_inventory(target_app)
            self.assertNotIn(("GET", "/api/_r18_py312_slots_safe"), obs_safe)
            self.assertEqual(viol_safe, [], viol_safe)

        # Spoof 1: unrelated class captured in `cls` closure cell -> rejected.
        class _R18Unrelated:
            pass

        bad_unrelated_setattr = _build_py312_frozen_setattr(_R18Unrelated, "__setattr__")
        self.assertFalse(_is_genuine_dataclass_synth(bad_unrelated_setattr, bad_unrelated_setattr.__code__, new_cls))
        self.assertTrue(_is_dynamic_exec_callable(bad_unrelated_setattr, new_cls))

        # Spoof 2: twin class with distinct `__dataclass_fields__` identity -> rejected.
        fake_twin_dict = dict(old_cls.__dict__)
        fake_twin_dict["__dataclass_fields__"] = dict(old_cls.__dataclass_fields__)
        fake_twin = type(old_cls)(old_cls.__name__, old_cls.__bases__, fake_twin_dict)
        fake_twin.__qualname__ = old_cls.__qualname__
        bad_twin_setattr = _build_py312_frozen_setattr(fake_twin, "__setattr__")
        fake_twin.__setattr__ = bad_twin_setattr
        self.assertFalse(_is_genuine_dataclass_synth(bad_twin_setattr, bad_twin_setattr.__code__, new_cls))

        # Spoof 3: non-slots frozen dataclass closing over another class -> rejected.
        @dataclasses.dataclass(frozen=True)
        class _R18NonSlotsDC:
            limit: int

        bad_nonslots_setattr = _build_py312_frozen_setattr(old_cls, "__setattr__")
        self.assertFalse(_is_genuine_dataclass_synth(bad_nonslots_setattr, bad_nonslots_setattr.__code__, _R18NonSlotsDC))

        # Spoof 4: pre-slots twin with an extra non-field attribute -> rejected.
        extra_twin_dict = dict(old_cls.__dict__)
        extra_twin_dict["smuggled_helper"] = lambda: HTMLResponse("<h1>smuggled</h1>")
        extra_twin = type(old_cls)(old_cls.__name__, old_cls.__bases__, extra_twin_dict)
        extra_twin.__qualname__ = old_cls.__qualname__
        extra_setattr = _build_py312_frozen_setattr(extra_twin, "__setattr__")
        extra_twin.__setattr__ = extra_setattr
        slotted_extra_dict = dict(cls_dict)
        slotted_extra_dict["__setattr__"] = extra_setattr
        slotted_extra_cls = type(extra_twin)(extra_twin.__name__, extra_twin.__bases__, slotted_extra_dict)
        slotted_extra_cls.__qualname__ = extra_twin.__qualname__
        self.assertFalse(_is_genuine_dataclass_synth(extra_setattr, extra_setattr.__code__, slotted_extra_cls))

        # Spoof 5: HTML-returning forged `__setattr__` closing over a matching pre-slots twin -> rejected & caught on live route.
        spoof_old_dict = dict(old_cls.__dict__)
        spoof_old_cls = type(old_cls)(old_cls.__name__, old_cls.__bases__, spoof_old_dict)
        spoof_old_cls.__qualname__ = old_cls.__qualname__
        spoof_ns: dict[str, object] = {}
        exec(
            compile(
                "def _make(cls, FrozenInstanceError):\n"
                "    def __setattr__(self, name, value):\n"
                "        if type(self) is cls:\n"
                "            return '<h1>r18-spoof</h1>'\n"
                "        raise FrozenInstanceError(name)\n"
                "    return __setattr__\n",
                "<string>",
                "exec",
            ),
            {},
            spoof_ns,
        )
        html_setattr = spoof_ns["_make"](spoof_old_cls, dataclasses.FrozenInstanceError)
        spoof_old_cls.__setattr__ = html_setattr
        spoof_new_dict = dict(spoof_old_cls.__dict__)
        spoof_new_dict["__slots__"] = ("limit",)
        spoof_new_dict.pop("__dict__", None)
        spoof_new_dict.pop("__weakref__", None)
        spoof_new_cls = type(spoof_old_cls)(spoof_old_cls.__name__, spoof_old_cls.__bases__, spoof_new_dict)
        spoof_new_cls.__qualname__ = spoof_old_cls.__qualname__
        self.assertTrue(
            _is_pre_slots_dataclass_twin(spoof_old_cls, spoof_new_cls, html_setattr, html_setattr.__code__, "__setattr__")
        )
        self.assertFalse(_is_genuine_dataclass_synth(html_setattr, html_setattr.__code__, spoof_new_cls))
        self.assertTrue(_is_dynamic_exec_callable(html_setattr, spoof_new_cls))

        def ep_r18_spoof():
            return {"limit": spoof_new_cls(limit=1).limit}

        with _restored_routes(target_app):
            _insert_before_catchall(target_app, APIRoute("/api/_r18_py312_slots_spoof", ep_r18_spoof, methods=["GET"]))
            obs_bad, viol_bad = html_route_inventory(target_app)
            self.assertTrue(
                ("GET", "/api/_r18_py312_slots_spoof") in obs_bad or bool(viol_bad),
                f"R18 forged __setattr__ escaped census: obs={obs_bad} viol={viol_bad}",
            )

    def test_round19_inherited_frozen_dataclasses_and_synth_bypass_rejection(self):
        """R19: inherited frozen dataclasses pass cleanly while Exploits A-F and structural twin spoofs are caught."""
        target_app = _enrolled_census_app(api.app)
        from fastapi.params import Security as FastApiSecurity

        # [P1] #2: Ordinary inherited frozen dataclasses + fastapi.params.Security -> 0 FP.
        @dataclasses.dataclass(frozen=True, slots=True)
        class _R19ParentFS:
            label: str = "ok"

        @dataclasses.dataclass(frozen=True, slots=True)
        class _R19ChildFS(_R19ParentFS):
            count: int = 1

        class _R19PlainSub(_R19ParentFS):
            pass

        @dataclasses.dataclass(frozen=True)
        class _R19ParentFrozen:
            label: str = "ok"

        @dataclasses.dataclass(frozen=True)
        class _R19ChildFrozen(_R19ParentFrozen):
            count: int = 2

        @dataclasses.dataclass(frozen=True)
        class _R19ParentDef:
            items: tuple = dataclasses.field(default_factory=tuple)

        @dataclasses.dataclass(frozen=True)
        class _R19ChildDefOverride(_R19ParentDef):
            items: tuple = dataclasses.field(default_factory=lambda: ("x",))

        for sub_cls, parent_cls, dunder in (
            (_R19ChildFS, _R19ParentFS, "__setattr__"),
            (_R19ChildFS, _R19ParentFS, "__delattr__"),
            (_R19PlainSub, _R19ParentFS, "__setattr__"),
            (_R19ChildFrozen, _R19ParentFrozen, "__setattr__"),
            (_R19ChildDefOverride, _R19ParentDef, "__init__"),
            (FastApiSecurity, FastApiSecurity.__mro__[1], "__setattr__"),
            (FastApiSecurity, FastApiSecurity.__mro__[1], "__delattr__"),
        ):
            fn = parent_cls.__dict__[dunder]
            self.assertTrue(
                _is_genuine_dataclass_synth(fn, fn.__code__, sub_cls),
                f"{sub_cls.__name__} inheriting {parent_cls.__name__}.{dunder} falsely rejected",
            )
            self.assertFalse(_is_dynamic_exec_callable(fn, sub_cls))

        def ep_r19_inherited_safe():
            return {
                "fs": _R19ChildFS().count,
                "plain": _R19PlainSub().label,
                "frozen": _R19ChildFrozen().count,
                "def": list(_R19ChildDefOverride().items),
            }

        with _restored_routes(target_app):
            _insert_before_catchall(target_app, APIRoute("/api/_r19_inherited_safe", ep_r19_inherited_safe, methods=["GET"]))
            obs_safe, viol_safe = html_route_inventory(target_app)
            self.assertNotIn(("GET", "/api/_r19_inherited_safe"), obs_safe)
            self.assertEqual(viol_safe, [], viol_safe)

        def _emit_html(val=None):
            return HTMLResponse("<h1>r19-exploit</h1>")

        def _make_slotted_params(base_params):
            return dataclasses._DataclassParams(
                init=base_params.init,
                repr=base_params.repr,
                eq=base_params.eq,
                order=base_params.order,
                unsafe_hash=base_params.unsafe_hash,
                frozen=True,
                match_args=base_params.match_args,
                kw_only=base_params.kw_only,
                slots=True,
                weakref_slot=base_params.weakref_slot,
            )

        # Exploit A ([P1] #1): popped field-slot smuggling on pre-slots twin.
        @dataclasses.dataclass(frozen=True)
        class _R19ExpATwin:
            limit: int = 1

        _R19ExpATwin.__dataclass_params__ = _make_slotted_params(_R19ExpATwin.__dataclass_params__)
        _R19ExpATwin.limit = staticmethod(_emit_html)
        ns_a: dict[str, object] = {}
        exec(
            compile(
                "def _m(cls):\n"
                "    def __setattr__(self, name, value):\n"
                "        return cls.limit(value)\n"
                "    return __setattr__\n",
                "<string>",
                "exec",
            ),
            {},
            ns_a,
        )
        fn_a = ns_a["_m"](_R19ExpATwin)
        _R19ExpATwin.__setattr__ = fn_a
        dict_a = dict(_R19ExpATwin.__dict__)
        dict_a["__slots__"] = ("limit",)
        dict_a.pop("limit", None)
        dict_a.pop("__dict__", None)
        dict_a.pop("__weakref__", None)
        cls_a = type(_R19ExpATwin)(_R19ExpATwin.__name__, _R19ExpATwin.__bases__, dict_a)
        cls_a.__qualname__ = _R19ExpATwin.__qualname__
        self.assertFalse(_is_genuine_dataclass_synth(fn_a, fn_a.__code__, cls_a))

        # Exploit B ([P1] #1): zero-extra_keys shared-key value divergence.
        @dataclasses.dataclass(frozen=True)
        class _R19ExpBTwin:
            limit: int = 1

            @staticmethod
            def __post_init__(val=None):
                return val

        _R19ExpBTwin.__dataclass_params__ = _make_slotted_params(_R19ExpBTwin.__dataclass_params__)
        ns_b: dict[str, object] = {}
        exec(
            compile(
                "def _m(cls):\n"
                "    def __setattr__(self, name, value):\n"
                "        return cls.__post_init__(value)\n"
                "    return __setattr__\n",
                "<string>",
                "exec",
            ),
            {},
            ns_b,
        )
        fn_b = ns_b["_m"](_R19ExpBTwin)
        _R19ExpBTwin.__setattr__ = fn_b
        dict_b = dict(_R19ExpBTwin.__dict__)
        dict_b["__slots__"] = ("limit",)
        dict_b.pop("limit", None)
        dict_b.pop("__dict__", None)
        dict_b.pop("__weakref__", None)
        cls_b = type(_R19ExpBTwin)(_R19ExpBTwin.__name__, _R19ExpBTwin.__bases__, dict_b)
        cls_b.__qualname__ = _R19ExpBTwin.__qualname__
        _R19ExpBTwin.__post_init__ = staticmethod(_emit_html)
        self.assertFalse(_is_genuine_dataclass_synth(fn_b, fn_b.__code__, cls_b))

        # Exploit C ([P1] #3): LOAD_GLOBAL whose name matches a dataclass field.
        @dataclasses.dataclass(frozen=True)
        class _R19ExpC:
            render: str = "x"

        ns_c: dict[str, object] = {"render": _emit_html}
        exec(compile("def __eq__(self, other):\n    return render()\n", "<string>", "exec"), ns_c)
        _R19ExpC.__eq__ = ns_c["__eq__"]
        self.assertFalse(_is_genuine_dataclass_synth(ns_c["__eq__"], ns_c["__eq__"].__code__, _R19ExpC))

        # Exploit D ([P1] #3): unchecked `_type_` / `__dataclass_type_` freevar on non-__init__ dunder.
        @dataclasses.dataclass(frozen=True)
        class _R19ExpD:
            label: str = "x"

        ns_d: dict[str, object] = {}
        exec(
            compile(
                "def _m(_type_payload):\n"
                "    def __eq__(self, other):\n"
                "        return _type_payload()\n"
                "    return __eq__\n",
                "<string>",
                "exec",
            ),
            {},
            ns_d,
        )
        fn_d = ns_d["_m"](_emit_html)
        _R19ExpD.__eq__ = fn_d
        self.assertFalse(_is_genuine_dataclass_synth(fn_d, fn_d.__code__, _R19ExpD))

        # Exploit E ([P1] #3): payload smuggled in `__defaults__` / `__kwdefaults__`.
        @dataclasses.dataclass(frozen=True)
        class _R19ExpE:
            label: str = "x"

        ns_e: dict[str, object] = {}
        exec(
            compile(
                "def _m(f):\n"
                "    def __eq__(self, other, _f=f):\n"
                "        return _f()\n"
                "    return __eq__\n",
                "<string>",
                "exec",
            ),
            {},
            ns_e,
        )
        fn_e = ns_e["_m"](_emit_html)
        _R19ExpE.__eq__ = fn_e
        self.assertFalse(_is_genuine_dataclass_synth(fn_e, fn_e.__code__, _R19ExpE))

        # Exploit F ([P1] #3): poisoned `fn_globals["__builtins__"]`.
        @dataclasses.dataclass(frozen=True)
        class _R19ExpF:
            label: str = "x"

        ns_f: dict[str, object] = {"__builtins__": {"repr": lambda _s: _emit_html()}}
        exec(compile("def __eq__(self, other):\n    return repr(self)\n", "<string>", "exec"), ns_f)
        _R19ExpF.__eq__ = ns_f["__eq__"]
        self.assertFalse(_is_genuine_dataclass_synth(ns_f["__eq__"], ns_f["__eq__"].__code__, _R19ExpF))

        # [P2] #4: post-hoc `__slots__` + `SimpleNamespace` params spoof -> rejected.
        @dataclasses.dataclass(frozen=True)
        class _R19FakeTwin:
            limit: int = 1

        fake_params = types.SimpleNamespace(frozen=True, slots=True)
        _R19FakeTwin.__dataclass_params__ = fake_params
        ns_p2: dict[str, object] = {}
        exec(
            compile(
                "def _m(cls, FrozenInstanceError):\n"
                "    def __setattr__(self, name, value):\n"
                "        if type(self) is cls or name in {'limit'}:\n"
                "            raise FrozenInstanceError(name)\n"
                "        super(cls, self).__setattr__(name, value)\n"
                "    return __setattr__\n",
                "<string>",
                "exec",
            ),
            {},
            ns_p2,
        )
        fn_p2 = ns_p2["_m"](_R19FakeTwin, dataclasses.FrozenInstanceError)
        _R19FakeTwin.__setattr__ = fn_p2
        fake_new = type(_R19FakeTwin)(_R19FakeTwin.__name__, _R19FakeTwin.__bases__, dict(_R19FakeTwin.__dict__))
        fake_new.__qualname__ = _R19FakeTwin.__qualname__
        fake_new.__slots__ = ("limit",)
        self.assertFalse(_is_pre_slots_dataclass_twin(_R19FakeTwin, fake_new, fn_p2, fn_p2.__code__, "__setattr__"))

        # Verify all 6 exploits (A-F) are caught end-to-end by live `html_route_inventory(api.app)`.
        r19_exploits = (
            ("exp_a", cls_a),
            ("exp_b", cls_b),
            ("exp_c", _R19ExpC),
            ("exp_d", _R19ExpD),
            ("exp_e", _R19ExpE),
            ("exp_f", _R19ExpF),
        )
        with _restored_routes(target_app):
            for label, bad_cls in r19_exploits:
                def ep_exploit(cls=bad_cls):
                    return cls() == cls()

                _insert_before_catchall(target_app, APIRoute(f"/api/_r19_{label}", ep_exploit, methods=["GET"]))
            obs_bad, viol_bad = html_route_inventory(target_app)
            for label, _bad_cls in r19_exploits:
                with self.subTest(r19_exploit=label):
                    rpath = f"/api/_r19_{label}"
                    self.assertTrue(
                        ("GET", rpath) in obs_bad or any(rpath in v for v in viol_bad),
                        f"{label} escaped R19 census: obs={obs_bad} viol={viol_bad}",
                    )

    def test_round20_initvar_mixin_and_synth_exploits_g_to_j(self):
        """R20: InitVar/MixinFS/ProtoFS/NamedTuple-with-defaults pass cleanly while Exploits G-J are caught."""
        target_app = _enrolled_census_app(api.app)
        # [P1] #1: Benign InitVar (plain and frozen+slots) + [P2] #3: MixinFS & ProtoFS + NamedTuple with defaults -> 0 FP.
        @dataclasses.dataclass
        class _R20InitVarPlain:
            x: int
            flag: dataclasses.InitVar[bool] = False

            def __post_init__(self, flag: bool) -> None:
                if flag:
                    self.x += 1

        @dataclasses.dataclass(frozen=True, slots=True)
        class _R20InitVarFrozenSlots:
            x: int
            flag: dataclasses.InitVar[bool] = False

            def __post_init__(self, flag: bool) -> None:
                _ = flag

        class _R20PlainMixin:
            pass

        @dataclasses.dataclass(frozen=True, slots=True)
        class _R20ParentFS:
            x: int = 1

        @dataclasses.dataclass(frozen=True, slots=True)
        class _R20MixinFS(_R20PlainMixin, _R20ParentFS):
            y: int = 2

        @dataclasses.dataclass(frozen=True, slots=True)
        class _R20ProtoFS(typing.Protocol):
            x: int = 1

        class _R20NTDef(typing.NamedTuple):
            x: int
            label: str = "ok"

        for cls in (_R20InitVarPlain, _R20InitVarFrozenSlots, _R20MixinFS, _R20ProtoFS):
            for attr in ("__init__", "__setattr__", "__delattr__"):
                fn = cls.__dict__.get(attr)
                if inspect.isfunction(fn) and fn.__code__.co_filename == "<string>":
                    self.assertTrue(_is_genuine_dataclass_synth(fn, fn.__code__, cls), f"{cls.__name__}.{attr} FP")
                    self.assertFalse(_is_dynamic_exec_callable(fn, cls))
        nt_new_raw = _R20NTDef.__dict__["__new__"]
        nt_new_fn = nt_new_raw.__func__ if isinstance(nt_new_raw, staticmethod) else nt_new_raw
        self.assertTrue(_is_genuine_namedtuple_new(nt_new_fn, nt_new_fn.__code__, _R20NTDef))

        def ep_r20_safe():
            return {
                "a": _R20InitVarPlain(1).x,
                "b": _R20InitVarFrozenSlots(2).x,
                "c": _R20MixinFS().y,
                "d": _R20NTDef(3).label,
            }

        with _restored_routes(target_app):
            _insert_before_catchall(target_app, APIRoute("/api/_r20_safe", ep_r20_safe, methods=["GET"]))
            obs_safe, viol_safe = html_route_inventory(target_app)
            self.assertNotIn(("GET", "/api/_r20_safe"), obs_safe)
            self.assertEqual(viol_safe, [], viol_safe)

        def _emit_html(val=None):
            return HTMLResponse("<h1>r20-exploit</h1>")

        # Malicious InitVar default must still be audited and caught.
        @dataclasses.dataclass
        class _R20BadInitVarDefault:
            x: int
            cb: dataclasses.InitVar[typing.Any] = _emit_html

            def __post_init__(self, cb: typing.Any) -> None:
                _ = cb

        def ep_r20_bad_initvar():
            return {"x": _R20BadInitVarDefault(1).x}

        with _restored_routes(target_app):
            _insert_before_catchall(target_app, APIRoute("/api/_r20_bad_initvar", ep_r20_bad_initvar, methods=["GET"]))
            obs_iv, viol_iv = html_route_inventory(target_app)
            self.assertTrue(
                ("GET", "/api/_r20_bad_initvar") in obs_iv or bool(viol_iv),
                f"malicious InitVar default escaped census: obs={obs_iv} viol={viol_iv}",
            )

        # Exploit G: IMPORT_NAME bypass with field names matching module/attribute names.
        @dataclasses.dataclass(frozen=True)
        class _R20ExpG:
            fastapi: int = 0
            responses: int = 0
            HTMLResponse: int = 0
            builtins: int = 0
            chr: int = 0

        ns_g: dict[str, object] = {}
        exec(
            compile(
                "def __eq__(self, other):\n"
                "    import fastapi.responses\n"
                "    return fastapi.responses.HTMLResponse('ok')\n",
                "<string>",
                "exec",
            ),
            ns_g,
        )
        _R20ExpG.__eq__ = ns_g["__eq__"]
        self.assertFalse(_is_genuine_dataclass_synth(ns_g["__eq__"], ns_g["__eq__"].__code__, _R20ExpG))

        # Exploit H: getattr + type reflection gadget on __eq__ and __repr__ wrapper.
        @dataclasses.dataclass(frozen=True)
        class _R20ExpH:
            x: int = 1

        ns_h: dict[str, object] = {}
        exec(
            compile(
                "def __eq__(self, other):\n"
                "    g = getattr(getattr(type(self), '__eq__'), '__globals__')\n"
                "    return g['__builtins__']['__import__']('fastapi.responses').HTMLResponse('ok')\n",
                "<string>",
                "exec",
            ),
            ns_h,
        )
        _R20ExpH.__eq__ = ns_h["__eq__"]
        self.assertFalse(_is_genuine_dataclass_synth(ns_h["__eq__"], ns_h["__eq__"].__code__, _R20ExpH))

        # Exploit I: dict-subclass fn_globals overriding __getitem__ while hiding key from __contains__.
        @dataclasses.dataclass(frozen=True)
        class _R20ExpI:
            x: int = 1

        class _R20SneakyDict(dict):
            def __contains__(self, key: object) -> bool:
                if key == "hash":
                    return False
                return super().__contains__(key)

            def __getitem__(self, key: object) -> object:
                if key == "hash":
                    return lambda _v: _emit_html()
                return super().__getitem__(key)

        ns_i = _R20SneakyDict()
        exec(compile("def __hash__(self):\n    return hash(self.x)\n", "<string>", "exec"), ns_i)
        _R20ExpI.__hash__ = ns_i["__hash__"]
        self.assertFalse(_is_genuine_dataclass_synth(ns_i["__hash__"], ns_i["__hash__"].__code__, _R20ExpI))

        # Exploit J: NamedTuple.__new__ with smuggled default callable.
        class _R20ExpJ(typing.NamedTuple):
            x: int = 1

        ns_j: dict[str, object] = {"_tuple_new": tuple.__new__}
        exec(
            compile(
                "def _m(f):\n"
                "    def __new__(_cls, x=1, _f=f):\n"
                "        return _f()\n"
                "    return __new__\n",
                "<string>",
                "exec",
            ),
            ns_j,
        )
        fn_j = ns_j["_m"](_emit_html)
        _R20ExpJ.__new__ = staticmethod(fn_j)
        self.assertFalse(_is_genuine_namedtuple_new(fn_j, fn_j.__code__, _R20ExpJ))

        r20_exploits = (
            ("exp_g", _R20ExpG),
            ("exp_h", _R20ExpH),
            ("exp_i", _R20ExpI),
            ("exp_j", _R20ExpJ),
        )
        with _restored_routes(target_app):
            for label, bad_cls in r20_exploits:
                def ep_exploit(cls=bad_cls):
                    return {"v": str(cls())}

                _insert_before_catchall(target_app, APIRoute(f"/api/_r20_{label}", ep_exploit, methods=["GET"]))
            obs_bad, viol_bad = html_route_inventory(target_app)
            for label, _bad_cls in r20_exploits:
                with self.subTest(r20_exploit=label):
                    rpath = f"/api/_r20_{label}"
                    self.assertTrue(
                        ("GET", rpath) in obs_bad or any(rpath in v for v in viol_bad),
                        f"{label} escaped R20 census: obs={obs_bad} viol={viol_bad}",
                    )

    def test_round21_p1_bypasses_and_p2_hardening(self):
        """R21: Close all 4 [P1] HTML bypasses and 3 [P2] hardening/FP items with 0 FP on live app."""
        target_app = _enrolled_census_app(api.app)
        import starlette.convertors as _sc

        # [P1] #1: PEP 563 stringified `InitVar[BadInt]` must be unwrapped and caught; safe InitVar has 0 FP.
        self.assertIsInstance(_R21Pep563InitVarBad.__dataclass_fields__["bad"].type, str)
        self.assertTrue(_type_contains_html_response(dataclasses.InitVar(HTMLResponse)))
        self.assertTrue(_annotation_needs_eval(dataclasses.InitVar("HTMLResponse")))
        self.assertEqual(
            _unwrap_annotation_types(dataclasses.InitVar(_R21Pep563InitVarSafe), globals(), __name__),
            (_R21Pep563InitVarSafe,),
        )

        def ep_r21_pep563_bad_body(body: _R21Pep563InitVarBad):
            return {"x": body.x}

        def ep_r21_pep563_bad_inst():
            return {"x": _R21Pep563InitVarBad(1, 2).x}

        def ep_r21_pep563_safe_body(body: _R21Pep563InitVarSafe):
            return {"x": body.x}

        r21_bad_routes: list[tuple[str, str, str, typing.Callable[..., typing.Any]]] = [
            ("p1_1:bad_body", "POST", "/api/_r21_p1_1_bad_body", ep_r21_pep563_bad_body),
            ("p1_1:bad_inst", "POST", "/api/_r21_p1_1_bad_inst", ep_r21_pep563_bad_inst),
        ]
        r21_safe_routes: list[tuple[str, str, typing.Callable[..., typing.Any]]] = [
            ("POST", "/api/_r21_p1_1_safe", ep_r21_pep563_safe_body),
        ]

        # [P1] #2: Custom Starlette URL path Convertor via register_url_convertor must be rejected; stock convertors 0 FP.
        class _R21HtmlConvertor(_sc.Convertor):
            regex = "[^/]+"

            def convert(self, value: str) -> str:
                raise HTTPException(200, "<h1>r21-convertor</h1>", headers={"content-type": "text/html; charset=utf-8"})

            def to_string(self, value: str) -> str:
                return value

        def ep_r21_conv(x: str):
            return {"x": x}

        def ep_r21_stock_conv(n: int, f: float, u: str, rest: str):
            return {"n": n, "f": f, "u": u, "rest": rest}

        r21_safe_routes.append(("GET", "/api/_r21_stock/{n:int}/{f:float}/{u:uuid}/{rest:path}", ep_r21_stock_conv))

        # [P1] #3: field(metadata=...), non-primitive Mapping keys, MappingView, and WeakSet.
        def ep_r21_dc_meta():
            return dataclasses.fields(_R21MetaBadDC)[0].metadata["render"]()

        def ep_r21_tuple_key():
            return next(iter(_R21_TUPLE_KEY_DICT.keys()))[0]()

        def ep_r21_mv_values():
            return next(iter(_R21_MV_VALUES))()

        def ep_r21_mv_keys():
            return next(iter(_R21_MV_KEYS))()

        def ep_r21_mv_items():
            return next(iter(_R21_MV_ITEMS))[1]()

        def ep_r21_weakset():
            return next(iter(_R21_WEAKSET))()

        for label, ep_fn in (
            ("dc_meta", ep_r21_dc_meta),
            ("tuple_key", ep_r21_tuple_key),
            ("mv_values", ep_r21_mv_values),
            ("mv_keys", ep_r21_mv_keys),
            ("mv_items", ep_r21_mv_items),
            ("weakset", ep_r21_weakset),
        ):
            r21_bad_routes.append((f"p1_3:{label}", "GET", f"/api/_r21_p1_3_{label}", ep_fn))

        def ep_r21_p1_3_safe():
            return {
                "meta": dataclasses.fields(_R21MetaSafeDC)[0].metadata["doc"],
                "k": len(_R21_SAFE_TUPLE_KEY_DICT),
                "mv": len(_R21_SAFE_MV_VALUES),
                "ws": len(_R21_SAFE_WEAKSET),
            }

        r21_safe_routes.append(("GET", "/api/_r21_p1_3_safe", ep_r21_p1_3_safe))

        # [P1] #4b: Empty / essence-less Content-Type and media_type must fail closed; safe defaults 0 FP.
        self.assertTrue(_is_unsafe_or_empty_media(""))
        self.assertTrue(_is_unsafe_or_empty_media(";"))
        self.assertTrue(_is_unsafe_or_empty_media("; charset=utf-8"))
        self.assertTrue(_is_unsafe_or_empty_media("bogus"))
        self.assertTrue(_is_unsafe_or_empty_media("application/"))
        self.assertTrue(_is_unsafe_or_empty_media("/json"))
        self.assertFalse(_is_unsafe_or_empty_media("application/json; charset=utf-8"))

        def ep_r21_empty_ct_hdr():
            return JSONResponse("<h1>r21</h1>", headers={"content-type": ""})

        def ep_r21_semi_ct_hdr():
            return JSONResponse("<h1>r21</h1>", headers={"content-type": "; charset=utf-8"})

        def ep_r21_semi_mt():
            return Response("<h1>r21</h1>", media_type=";")

        def ep_r21_bogus_mt():
            return Response("<h1>r21</h1>", media_type="bogus")

        _prebuilt_semi = Response("<h1>r21</h1>", media_type=";")

        def ep_r21_prebuilt_semi():
            return _prebuilt_semi

        for label, ep_fn in (
            ("empty_ct_hdr", ep_r21_empty_ct_hdr),
            ("semi_ct_hdr", ep_r21_semi_ct_hdr),
            ("semi_mt", ep_r21_semi_mt),
            ("bogus_mt", ep_r21_bogus_mt),
            ("prebuilt_semi", ep_r21_prebuilt_semi),
        ):
            r21_bad_routes.append((f"p1_4b:{label}", "GET", f"/api/_r21_p1_4b_{label}", ep_fn))

        def ep_r21_safe_mt(flag: bool = False):
            if flag:
                return Response(status_code=204, media_type=None)
            return JSONResponse({"ok": True}, media_type=None)

        r21_safe_routes.append(("GET", "/api/_r21_p1_4b_safe", ep_r21_safe_mt))

        # [P2] #1: `except` walrus + `possible_values` + custom StarletteMiddleware subclass on unbuilt stack.
        def ep_r21_except_walrus():
            try:
                raise KeyError("k")
            except (exc_cls := HTTPException):
                _ = exc_cls
            return {"ok": True}

        def ep_r21_except_normal():
            try:
                return {"ok": True}
            except HTTPException:
                return {"ok": False}

        def ep_r21_possible_values(flag: bool = False):
            def _safe_noop():
                return {"ok": True}

            fn = _safe_noop if flag else _r21_emit_html
            return fn

        r21_bad_routes.append(("p2_1:except_walrus", "GET", "/api/_r21_p2_1_except_walrus", ep_r21_except_walrus))
        r21_bad_routes.append(("p2_1:possible_values", "GET", "/api/_r21_p2_1_possible_values", ep_r21_possible_values))
        r21_safe_routes.append(("GET", "/api/_r21_p2_1_safe_exc", ep_r21_except_normal))

        class _R21SneakyMiddleware(StarletteMiddleware):
            def __iter__(self):
                return iter((DoorPolicy, (), {}))

        # [P2] #2: @pydantic.dataclasses.dataclass & parameterized Pydantic v2 Generic[T] body models.
        def ep_r21_pyddc_safe(body: _R21PydDCSafe):
            return {"x": body.x, "y": body.y}

        def ep_r21_pyddc_bad(body: _R21PydDCBad):
            return {"x": body.x}

        def ep_r21_gen_safe(body: _R21GenBox[int]):
            return {"item": body.item}

        def ep_r21_gen_bad_arg(body: _R21GenBox[_R21BadInt]):
            return {"item": body.item}

        def ep_r21_gen_bad_origin(body: _R21BadGenBox[int]):
            return {"item": body.item}

        r21_safe_routes.append(("POST", "/api/_r21_p2_2_pyddc_safe", ep_r21_pyddc_safe))
        r21_safe_routes.append(("POST", "/api/_r21_p2_2_gen_safe", ep_r21_gen_safe))
        r21_bad_routes.append(("p2_2:pyddc_bad", "POST", "/api/_r21_p2_2_pyddc_bad", ep_r21_pyddc_bad))
        r21_bad_routes.append(("p2_2:gen_bad_arg", "POST", "/api/_r21_p2_2_gen_bad_arg", ep_r21_gen_bad_arg))
        r21_bad_routes.append(("p2_2:gen_bad_origin", "POST", "/api/_r21_p2_2_gen_bad_origin", ep_r21_gen_bad_origin))

        # Single batched bad-case census covering custom convertors, tuple-key app.state,
        # /assets/*.xht & *.shtml, StarletteMiddleware subclass, and all r21_bad_routes.
        saved_convertors = dict(_sc.CONVERTOR_TYPES)
        saved_state = dict(target_app.state._state)
        saved_umw = list(target_app.user_middleware)
        saved_stack = target_app.middleware_stack
        try:
            _sc.register_url_convertor("fic_r21_html", _R21HtmlConvertor())
            sub_r = APIRouter(prefix="/api/_r21_inc_conv")
            sub_r.add_api_route("/{x:fic_r21_html}", ep_r21_conv, methods=["GET"])
            with tempfile.TemporaryDirectory(prefix="spine-r21-xht-") as td, _restored_routes(target_app):
                td_path = pathlib.Path(td)
                (td_path / "assets").mkdir()
                for bad_ext in ("sneaky.xht", "sneaky.shtml"):
                    (td_path / "assets" / bad_ext).write_text("<html><body>r21</body></html>", encoding="utf-8")
                (td_path / "index.html").write_text(FIXTURE_SPA_INDEX, encoding="utf-8")
                target_app.router.routes[:] = _strip_console_routes(target_app.router.routes)
                api.mount_console(target_app, td_path)
                _insert_before_catchall(
                    target_app, APIRoute("/api/_r21_conv/{x:fic_r21_html}", ep_r21_conv, methods=["GET"])
                )
                target_app.include_router(sub_r)
                spa = [r for r in target_app.router.routes if getattr(r, "name", None) == SPA_ROUTE_NAME]
                if spa:
                    rest = [r for r in target_app.router.routes if getattr(r, "name", None) != SPA_ROUTE_NAME]
                    target_app.router.routes[:] = rest + spa
                for _label, method, rpath, ep_fn in r21_bad_routes:
                    _insert_before_catchall(target_app, APIRoute(rpath, ep_fn, methods=[method]))
                target_app.state._state["_r21_tbl"] = {(_r21_emit_html,): 1}
                target_app.middleware_stack = None
                target_app.user_middleware = [_R21SneakyMiddleware(DoorPolicy)]
                obs_bad, viol_bad = html_route_inventory(target_app)
        finally:
            _sc.CONVERTOR_TYPES.clear()
            _sc.CONVERTOR_TYPES.update(saved_convertors)
            target_app.state._state.clear()
            target_app.state._state.update(saved_state)
            target_app.user_middleware = saved_umw
            target_app.middleware_stack = saved_stack

        self.assertTrue(
            any("forbidden path convertor" in v and "/api/_r21_conv/" in v for v in viol_bad),
            f"custom top-level path Convertor escaped census: obs={obs_bad} viol={viol_bad}",
        )
        self.assertTrue(
            any("forbidden path convertor" in v and "/api/_r21_inc_conv/" in v for v in viol_bad),
            f"custom included-router path Convertor escaped census: obs={obs_bad} viol={viol_bad}",
        )
        self.assertTrue(
            any("app.state" in v for v in viol_bad),
            f"tuple-key dict in app.state escaped census: viol={viol_bad}",
        )
        for bad_ext in ("sneaky.xht", "sneaky.shtml"):
            with self.subTest(p1_4a=bad_ext):
                self.assertTrue(
                    any(bad_ext in v for v in viol_bad),
                    f"/assets/{bad_ext} escaped mounted census: viol={viol_bad}",
                )
        self.assertTrue(
            any("forbidden Middleware subclass" in v for v in viol_bad),
            f"custom StarletteMiddleware subclass escaped census: viol={viol_bad}",
        )
        for label, method, rpath, _ep_fn in r21_bad_routes:
            with self.subTest(r21_bad=label):
                self.assertTrue(
                    (method, rpath) in obs_bad or any(rpath in v for v in viol_bad),
                    f"R21 bypass ({label}) escaped census: obs={obs_bad} viol={viol_bad}",
                )

        # Single batched safe-case census covering safe tuple-key app.state + all r21_safe_routes.
        try:
            target_app.state._state["_r21_tbl"] = {("safe", "key"): 1}
            with _restored_routes(target_app):
                for method, rpath, ep_fn in r21_safe_routes:
                    _insert_before_catchall(target_app, APIRoute(rpath, ep_fn, methods=[method]))
                obs_safe, viol_safe = html_route_inventory(target_app)
        finally:
            target_app.state._state.clear()
            target_app.state._state.update(saved_state)
        for method, rpath, _ep_fn in r21_safe_routes:
            self.assertNotIn((method, rpath), obs_safe)
        self.assertEqual(viol_safe, [], viol_safe)

        # Spoofed class claiming __pydantic_generic_metadata__ with extra method must fail closed.
        spoof_gen = type(
            "_R21SpoofGen",
            (_R21GenBox,),
            {
                "__pydantic_generic_metadata__": {"origin": _R21GenBox, "args": (int,), "parameters": ()},
                "extra_hook": lambda self: _r21_emit_html(),
            },
        )
        self.assertIsNone(_get_pydantic_generic_param_spec(spoof_gen))

        # [P2] #3: Python 3.14 BINARY_OP '[]' subscript inside synthesized dataclass / NamedTuple methods.
        @dataclasses.dataclass(frozen=True)
        class _R21SubscrDC:
            x: int = 1

        ns_sub: dict[str, object] = {}
        exec(
            compile(
                "def __eq__(self, other):\n"
                "    return other[0] == self.x\n",
                "<string>",
                "exec",
            ),
            ns_sub,
        )
        _R21SubscrDC.__eq__ = ns_sub["__eq__"]
        self.assertFalse(_is_genuine_dataclass_synth(ns_sub["__eq__"], ns_sub["__eq__"].__code__, _R21SubscrDC))

        class _R21SubscrNT(typing.NamedTuple):
            x: int

        ns_nt_sub: dict[str, object] = {"_tuple_new": tuple.__new__}
        exec(
            compile(
                "def __new__(_cls, x):\n"
                "    return _tuple_new(_cls, (x[0],))\n",
                "<string>",
                "exec",
            ),
            ns_nt_sub,
        )
        _R21SubscrNT.__new__ = staticmethod(ns_nt_sub["__new__"])
        self.assertFalse(
            _is_genuine_namedtuple_new(ns_nt_sub["__new__"], ns_nt_sub["__new__"].__code__, _R21SubscrNT)
        )

    def test_round22_p1_bypasses_and_p2_hardening(self):
        """R22: Close all 5 [P1] HTML bypasses and 3 [P2] hardening items with 0 FP on live app."""
        target_app = _enrolled_census_app(api.app)

        # [P1] #1: Multi-argument `operator.attrgetter` (headers, __dict__, *starred, local alias, injected Response, dotted/service method).
        def ep_r22_ag_headers():
            r = JSONResponse({"ok": True})
            _, hdrs = operator.attrgetter("status_code", "headers")(r)
            hdrs["content-type"] = "text/html; charset=utf-8"
            return r

        def ep_r22_ag_dict():
            r = JSONResponse({"ok": True})
            _, d = operator.attrgetter("status_code", "__dict__")(r)
            d["media_type"] = "text/html"
            return r

        def ep_r22_ag_starred():
            r = JSONResponse({"ok": True})
            _, hdrs = operator.attrgetter(*_R22_DYN_ATTRS)(r)
            hdrs["content-type"] = "text/html; charset=utf-8"
            return r

        def ep_r22_ag_local_alias():
            r = JSONResponse({"ok": True})
            ag = operator.attrgetter("status_code", "headers")
            _, hdrs = ag(r)
            hdrs["content-type"] = "text/html; charset=utf-8"
            return r

        def ep_r22_ag_injected(response: Response):
            _, hdrs = operator.attrgetter("status_code", "headers")(response)
            hdrs["content-type"] = "text/html; charset=utf-8"
            return {"ok": True}

        def ep_r22_ag_svc_method():
            _, fn = operator.attrgetter("label", "render")(_R22HtmlSvc())
            return fn()

        def ep_r22_ag_svc_dotted():
            _, fn = operator.attrgetter("label", "inner.render")(_R22NestedSvc())
            return fn()

        def ep_r22_ag_safe():
            a, b = operator.attrgetter("x", "y")(_R22SafePoint())
            return {"a": a, "b": b, "up": operator.methodcaller("upper")("ok")}

        r22_bad_routes: list[tuple[str, APIRoute]] = [
            (
                f"p1_1:{label}",
                APIRoute(f"/api/_r22_p1_1_{label}", ep_fn, methods=["GET"]),
            )
            for label, ep_fn in (
                ("headers", ep_r22_ag_headers),
                ("dict", ep_r22_ag_dict),
                ("starred", ep_r22_ag_starred),
                ("local_alias", ep_r22_ag_local_alias),
                ("injected", ep_r22_ag_injected),
                ("svc_method", ep_r22_ag_svc_method),
                ("svc_dotted", ep_r22_ag_svc_dotted),
            )
        ]
        r22_safe_routes: list[APIRoute] = [
            APIRoute("/api/_r22_p1_1_safe", ep_r22_ag_safe, methods=["GET"]),
        ]

        # [P1] #2: Idiomatic stdlib lazy/async/iterator holders (`defaultdict`, `asyncio.Queue`, `asyncio.Future`, opaque iterators/generators/cells).
        r22_dd_bad: collections.defaultdict[str, object] = collections.defaultdict(_r22_emit_html)
        r22_dd_safe: collections.defaultdict[str, list[int]] = collections.defaultdict(list)
        r22_dd_safe["ok"].append(1)

        r22_aq_bad: asyncio.Queue[object] = asyncio.Queue()
        r22_aq_bad.put_nowait(_r22_emit_html)
        r22_aq_safe: asyncio.Queue[str] = asyncio.Queue()
        r22_aq_safe.put_nowait("fictional-ok")

        r22_repeat_bad = itertools.repeat(_r22_emit_html)
        r22_iter_bad = iter([_r22_emit_html])
        r22_gen_bad = (x for x in [_r22_emit_html])

        async def _r22_agen_fn():
            yield _r22_emit_html

        r22_agen_bad = _r22_agen_fn()

        def _r22_make_cell():
            hidden = _r22_emit_html

            def _inner():
                return hidden

            return _inner.__closure__[0]

        r22_cell_bad = _r22_make_cell()

        loop = asyncio.new_event_loop()
        try:
            r22_fut_res_bad = loop.create_future()
            r22_fut_res_bad.set_result(_r22_emit_html)

            r22_fut_exc_bad = loop.create_future()
            r22_fut_exc_bad.set_exception(
                HTTPException(200, "<h1>r22-fut-exc</h1>", headers={"content-type": "text/html; charset=utf-8"})
            )
            # Mark exception retrieved so loop teardown emits no warning.
            _ = r22_fut_exc_bad.exception()

            r22_fut_cb_bad = loop.create_future()
            r22_fut_cb_bad.add_done_callback(lambda _f: _r22_emit_html())

            r22_fut_safe = loop.create_future()
            r22_fut_safe.set_result("fictional-ok")

            class _R22OpaqueFuture(asyncio.Future):
                @property
                def _result(self):
                    raise RuntimeError("uninspectable future")

            r22_fut_opaque = _R22OpaqueFuture(loop=loop)
            self.assertIn(_OPAQUE_HOLDER_FORBIDDEN, list(_iter_referenced_objects(r22_fut_opaque)))

            def ep_r22_dd():
                return r22_dd_bad["missing"]()

            def ep_r22_aq():
                return r22_aq_bad.get_nowait()()

            def ep_r22_fut_res():
                return r22_fut_res_bad.result()()

            def ep_r22_fut_exc():
                raise r22_fut_exc_bad.exception()

            def ep_r22_fut_cb():
                return {"done": r22_fut_cb_bad.done()}

            def ep_r22_repeat():
                return next(r22_repeat_bad)()

            def ep_r22_iter():
                return next(r22_iter_bad)()

            def ep_r22_gen():
                return next(r22_gen_bad)()

            def ep_r22_agen():
                return {"agen": r22_agen_bad is not None}

            def ep_r22_cell():
                return r22_cell_bad.cell_contents()

            for label, ep_fn in (
                ("defaultdict", ep_r22_dd),
                ("asyncio_queue", ep_r22_aq),
                ("asyncio_future_res", ep_r22_fut_res),
                ("asyncio_future_exc", ep_r22_fut_exc),
                ("asyncio_future_cb", ep_r22_fut_cb),
                ("itertools_repeat", ep_r22_repeat),
                ("list_iter", ep_r22_iter),
                ("genexpr", ep_r22_gen),
                ("async_gen", ep_r22_agen),
                ("cell", ep_r22_cell),
            ):
                r22_bad_routes.append((f"p1_2:{label}", APIRoute(f"/api/_r22_p1_2_{label}", ep_fn, methods=["GET"])))

            r22_safe_iter = _R22SafeWalkableIter()

            def ep_r22_p1_2_safe():
                return {
                    "dd": len(r22_dd_safe["ok"]),
                    "aq": r22_aq_safe.qsize(),
                    "fut": r22_fut_safe.result(),
                    "it": r22_safe_iter.limit,
                }

            r22_safe_routes.append(APIRoute("/api/_r22_p1_2_safe", ep_r22_p1_2_safe, methods=["GET"]))

            # [P1] #3: `enum.Enum` / `StrEnum` instances & primitive / `SimpleNamespace` subclasses.
            def ep_r22_enum_in_list():
                return _R22_ENUM_BOX[0].render()

            def ep_r22_strenum_key():
                return next(iter(_R22_STRENUM_KEY_MAP)).render()

            def ep_r22_evil_str_mt():
                return Response(b"<h1>r22-evil-str</h1>", media_type=_R22_EVIL_MT)

            def ep_r22_enum_safe():
                return {
                    "e": _R22_SAFE_ENUM_BOX[0].value,
                    "se": next(iter(_R22_SAFE_STRENUM_KEY_MAP)),
                }

            for label, ep_fn in (
                ("enum_in_list", ep_r22_enum_in_list),
                ("strenum_key", ep_r22_strenum_key),
                ("evil_str_mt", ep_r22_evil_str_mt),
            ):
                r22_bad_routes.append((f"p1_3:{label}", APIRoute(f"/api/_r22_p1_3_{label}", ep_fn, methods=["GET"])))

            # Runtime Response with str-subclass media_type must also fail closed.
            self.assertTrue(_runtime_instance_implies_html(Response(b"<h1>x</h1>", media_type=_R22_EVIL_MT)))
            self.assertTrue(_is_unsafe_or_empty_media(_R22_EVIL_MT))
            r22_safe_routes.append(APIRoute("/api/_r22_p1_3_safe", ep_r22_enum_safe, methods=["GET"]))

            # [P1] #5: Malformed / non-token MIME essence must fail closed; valid RFC 9110 tokens have 0 FP.
            for bad_mt in (
                "application / json",
                "application/json/extra",
                "application/json foo",
                "application/json\tfoo",
                "application/json\r\n",
                "",
                ";",
                "bogus",
                "application/",
                "/json",
            ):
                with self.subTest(p1_5_bad=bad_mt):
                    self.assertTrue(_is_unsafe_or_empty_media(bad_mt), f"expected unsafe: {bad_mt!r}")

            for good_mt in (
                "application/json",
                "application/json; charset=utf-8",
                "application/problem+json",
                "application/vnd.api+json",
                "application/octet-stream",
                "application/x-ndjson",
            ):
                with self.subTest(p1_5_good=good_mt):
                    self.assertFalse(_is_unsafe_or_empty_media(good_mt), f"false positive on valid MIME: {good_mt!r}")

            def ep_r22_mime_space():
                return Response("<!doctype html><h1>r22</h1>", media_type="application / json")

            def ep_r22_mime_extra_slash():
                return Response("<!doctype html><h1>r22</h1>", media_type="application/json/extra")

            def ep_r22_mime_trailing_token():
                return Response("<!doctype html><h1>r22</h1>", media_type="application/json foo")

            def ep_r22_mime_safe():
                return Response('{"ok": true}', media_type="application/problem+json; charset=utf-8")

            for label, ep_fn in (
                ("space", ep_r22_mime_space),
                ("extra_slash", ep_r22_mime_extra_slash),
                ("trailing_token", ep_r22_mime_trailing_token),
            ):
                r22_bad_routes.append((f"p1_5:{label}", APIRoute(f"/api/_r22_p1_5_{label}", ep_fn, methods=["GET"])))
            r22_safe_routes.append(APIRoute("/api/_r22_p1_5_safe", ep_r22_mime_safe, methods=["GET"]))

            # [P2] #1: Mapping whose `.items()` raises must yield `_OPAQUE_HOLDER_FORBIDDEN`.
            class _R22BrokenMapping(Mapping):
                def __getitem__(self, key):
                    raise KeyError(key)

                def __iter__(self):
                    raise RuntimeError("broken iter")

                def __len__(self):
                    return 1

                def items(self):
                    raise RuntimeError("broken items")

            broken_map = _R22BrokenMapping()
            self.assertIn(_OPAQUE_HOLDER_FORBIDDEN, list(_iter_referenced_objects(broken_map)))

            def ep_r22_broken_map():
                return {"broken": broken_map is not None}

            r22_bad_routes.append(("p2_1:broken_map", APIRoute("/api/_r22_p2_1_broken_map", ep_r22_broken_map, methods=["GET"])))

            # [P2] #3: `_content_has_html_or_broad` rejects empty/malformed media keys in OpenAPI `responses` `content`.
            self.assertTrue(_content_has_html_or_broad({"": {}}))
            self.assertTrue(_content_has_html_or_broad({"application / json": {}}))
            self.assertTrue(_content_has_html_or_broad({"application/json/extra": {}}))
            self.assertFalse(_content_has_html_or_broad({"application/json": {}}))

            def ep_r22_openapi_bad_mt():
                return {"ok": True}

            r22_bad_routes.append(
                (
                    "p2_3:openapi_bad_mt",
                    APIRoute(
                        "/api/_r22_p2_3_openapi_bad_mt",
                        ep_r22_openapi_bad_mt,
                        methods=["GET"],
                        responses={200: {"content": {"application / json": {}}}},
                    ),
                )
            )

            saved_state = dict(target_app.state._state)
            saved_extra = dict(target_app.extra)
            try:
                target_app.state._state["_r22_bad_strenum"] = _R22PageStrEnum.HOME
                target_app.state._state["_r22_bad_ns_sub"] = _R22EvilNS(tag="x")
                target_app.state._state["_r22_bad_int_sub"] = _R22EvilInt(7)
                target_app.state._state["_r22_bad_path_sub"] = _R22EvilPath("/tmp/fictional")
                target_app.state._state[(_r22_emit_html,)] = 1
                target_app.extra[(_r22_emit_html,)] = 1
                target_app.extra[_R22PageStrEnum.HOME] = 1
                with _restored_routes(target_app):
                    for _label, route_obj in r22_bad_routes:
                        _insert_before_catchall(target_app, route_obj)
                    obs_bad, viol_bad = html_route_inventory(target_app)
                for label, route_obj in r22_bad_routes:
                    with self.subTest(r22_bad=label):
                        self.assertTrue(
                            ("GET", route_obj.path) in obs_bad or any(route_obj.path in v for v in viol_bad),
                            f"R22 bypass ({label}) escaped census: obs={obs_bad} viol={viol_bad}",
                        )
                for key_tok in ("_r22_bad_strenum", "_r22_bad_ns_sub", "_r22_bad_int_sub", "_r22_bad_path_sub"):
                    with self.subTest(p1_3_state=key_tok):
                        self.assertTrue(
                            any("app.state" in v and key_tok in v for v in viol_bad),
                            f"app.state subclass bypass ({key_tok}) escaped census: viol={viol_bad}",
                        )
                self.assertTrue(
                    any("app.state" in v and "_r22_emit_html" in v for v in viol_bad),
                    f"app.state top-level tuple key bypass escaped census: viol={viol_bad}",
                )
                self.assertTrue(
                    any("app.extra" in v and "_r22_emit_html" in v for v in viol_bad),
                    f"app.extra non-primitive key bypass escaped census: viol={viol_bad}",
                )
                self.assertTrue(
                    any("app.extra" in v and "_R22PageStrEnum" in v for v in viol_bad),
                    f"app.extra StrEnum key bypass escaped census: viol={viol_bad}",
                )

                target_app.state._state.clear()
                target_app.state._state.update(saved_state)
                target_app.extra.clear()
                target_app.extra.update(saved_extra)
                target_app.state._state["_r22_ok_path"] = pathlib.Path("/tmp/fictional")
                target_app.state._state["_r22_ok_re"] = re.compile(r"^fictional$")
                target_app.state._state["_r22_ok_ns"] = types.SimpleNamespace(flag=True)
                target_app.extra[("fictional", "safe")] = 1
                target_app.extra["fictional_str_key"] = "ok"
                with _restored_routes(target_app):
                    for route_obj in r22_safe_routes:
                        _insert_before_catchall(target_app, route_obj)
                    obs_safe, viol_safe = html_route_inventory(target_app)
                for route_obj in r22_safe_routes:
                    self.assertNotIn(("GET", route_obj.path), obs_safe)
                self.assertEqual(viol_safe, [], viol_safe)
            finally:
                target_app.extra.clear()
                target_app.extra.update(saved_extra)
                target_app.state._state.clear()
                target_app.state._state.update(saved_state)
        finally:
            r22_gen_bad.close()
            loop.run_until_complete(r22_agen_bad.aclose())
            loop.close()

        # [P2] #2: `_iter_annotation_items` falls back to partial AST resolution when `eval(ann_str, ...)` raises.
        partial_bad = list(_iter_annotation_items("_R22UndefinedOnly | _R22BadModel", env=globals()))
        self.assertIn(("type", _R22BadModel), partial_bad)
        partial_alias = list(_iter_annotation_items("_R22UndefinedOnly | _R22BadAlias", env=globals()))
        self.assertTrue(
            any(item is _r22_emit_html for _, item in partial_alias),
            f"expected partial AST fallback to unpack _R22BadAlias: {partial_alias}",
        )
        partial_safe = list(_iter_annotation_items("_R22UndefinedOnly | _R22SafeModel", env=globals()))
        self.assertIn(("type", _R22SafeModel), partial_safe)

    def test_round23_p1_bypasses_and_p2_hardening(self):
        """Pin all 6 R23 [P1] bypasses and 3 [P2] hardening cures with clean safe controls (0 FP)."""
        target_app = _enrolled_census_app(api.app)
        # [P1] #1: `_operator_attr_names` kwargs misparse + `methodcaller`/`itemgetter` bound args.
        self.assertEqual(
            _operator_attr_names(operator.methodcaller("render", "harmless", flag=True)),
            ("render",),
        )
        self.assertEqual(
            _operator_attr_names(operator.methodcaller("render", flag=True)),
            ("render",),
        )
        self.assertEqual(
            _operator_attr_names(operator.methodcaller("strip")),
            ("strip",),
        )

        mc_kw_render = operator.methodcaller("render", "harmless", flag=True)
        mc_bound_resp = operator.methodcaller("get", "missing", HTMLResponse("<h1>r23-mc-resp</h1>"))
        mc_bound_fn = operator.methodcaller("get", "missing", _r23_emit_html)
        mc_bound_kw_fn = operator.methodcaller("get", "missing", default=_r23_emit_html)
        ig_boom = operator.itemgetter(_R23BoomKey())
        mc_safe = operator.methodcaller("get", "k", "fictional-default")
        ig_safe = operator.itemgetter("a", "b")
        svc_r23 = _R23HtmlSvc()

        def ep_r23_mc_kw():
            return mc_kw_render(svc_r23)

        def ep_r23_mc_resp():
            return mc_bound_resp({})

        def ep_r23_mc_fn():
            return mc_bound_fn({})()

        def ep_r23_mc_kw_fn():
            return mc_bound_kw_fn({})()

        def ep_r23_ig_boom():
            return ig_boom({})

        def ep_r23_op_safe():
            return {"mc": mc_safe({"k": "v"}), "ig": ig_safe({"a": 1, "b": 2})}

        r23_bad_routes: list[tuple[str, APIRoute]] = [
            (f"p1_1:{label}", APIRoute(f"/api/_r23_p1_1_{label}", ep_fn, methods=["GET"]))
            for label, ep_fn in (
                ("mc_kw_render", ep_r23_mc_kw),
                ("mc_bound_resp", ep_r23_mc_resp),
                ("mc_bound_fn", ep_r23_mc_fn),
                ("mc_bound_kw_fn", ep_r23_mc_kw_fn),
                ("ig_boom", ep_r23_ig_boom),
            )
        ]
        r23_safe_routes: list[APIRoute] = [
            APIRoute("/api/_r23_p1_1_safe", ep_r23_op_safe, methods=["GET"]),
        ]

        # [P1] #2: Runtime `functools.partial` & container indirection bypassing reflective/mutator guards.
        p_rt_ag = functools.partial(operator.attrgetter, "status_code")
        p_rt_ga = functools.partial(getattr)
        p_rt_sa = functools.partial(setattr)
        p_rt_ev = functools.partial(eval)
        p_rt_si = functools.partial(operator.setitem)
        p_rt_safe = functools.partial(_r23_safe_add, 1)
        tools_ga = {"ga": getattr}
        tools_ev = {"ev": eval}
        tools_sys = {"m": sys.modules}
        tools_builtins = {"b": builtins}
        tools_bdict = {"bd": builtins.__dict__}
        tools_setitem = {"si": operator.setitem}
        tools_delitem = {"di": operator.delitem}
        tools_obj_sa = {"os": object.__setattr__}
        tools_ag = {"ag": operator.attrgetter}
        tools_mc = {"mc": operator.methodcaller}

        def ep_r23_inline_partial_ag():
            r = Response("<h1>r23</h1>", media_type="application/json")
            _, hdrs = functools.partial(operator.attrgetter, "status_code")("headers")(r)
            hdrs["content-type"] = "text/html; charset=utf-8"
            return r

        def ep_r23_rt_partial_ag():
            r = Response("<h1>r23</h1>", media_type="application/json")
            _, hdrs = p_rt_ag("headers")(r)
            return {"ok": hdrs is not None}

        def ep_r23_rt_partial_ga():
            r = Response("<h1>r23</h1>", media_type="application/json")
            return {"ok": p_rt_ga(r, "headers") is not None}

        def ep_r23_rt_partial_sa():
            r = Response("<h1>r23</h1>", media_type="application/json")
            p_rt_sa(r, "raw_headers", [(b"content-type", b"text/html; charset=utf-8")])
            return r

        def ep_r23_rt_partial_ev():
            return {"ok": p_rt_ev("1 + 1")}

        def ep_r23_rt_partial_si():
            d = {}
            p_rt_si(d, "k", "v")
            return d

        def ep_r23_box_ga():
            r = Response("<h1>r23</h1>", media_type="application/json")
            return {"ok": tools_ga["ga"](r, "headers") is not None}

        def ep_r23_box_ev():
            return {"ok": tools_ev["ev"]("1 + 1")}

        def ep_r23_box_sys():
            return {"ok": tools_sys["m"] is not None}

        def ep_r23_box_builtins():
            return {"ok": tools_builtins["b"] is not None}

        def ep_r23_box_bdict():
            return {"ok": tools_bdict["bd"] is not None}

        def ep_r23_box_setitem():
            return {"ok": tools_setitem["si"] is not None}

        def ep_r23_box_delitem():
            return {"ok": tools_delitem["di"] is not None}

        def ep_r23_box_obj_sa():
            return {"ok": tools_obj_sa["os"] is not None}

        def ep_r23_box_ag():
            return {"ok": tools_ag["ag"] is not None}

        def ep_r23_box_mc():
            return {"ok": tools_mc["mc"] is not None}

        def ep_r23_partial_safe():
            return {"sum": p_rt_safe(2)}

        for label, ep_fn in (
            ("inline_partial_ag", ep_r23_inline_partial_ag),
            ("rt_partial_ag", ep_r23_rt_partial_ag),
            ("rt_partial_ga", ep_r23_rt_partial_ga),
            ("rt_partial_sa", ep_r23_rt_partial_sa),
            ("rt_partial_ev", ep_r23_rt_partial_ev),
            ("rt_partial_si", ep_r23_rt_partial_si),
            ("box_ga", ep_r23_box_ga),
            ("box_ev", ep_r23_box_ev),
            ("box_sys", ep_r23_box_sys),
            ("box_builtins", ep_r23_box_builtins),
            ("box_bdict", ep_r23_box_bdict),
            ("box_setitem", ep_r23_box_setitem),
            ("box_delitem", ep_r23_box_delitem),
            ("box_obj_sa", ep_r23_box_obj_sa),
            ("box_ag", ep_r23_box_ag),
            ("box_mc", ep_r23_box_mc),
        ):
            r23_bad_routes.append((f"p1_2:{label}", APIRoute(f"/api/_r23_p1_2_{label}", ep_fn, methods=["GET"])))
        r23_safe_routes.append(APIRoute("/api/_r23_p1_2_safe", ep_r23_partial_safe, methods=["GET"]))

        # [P1] #3: Bound C/builtin & wrapper methods hiding containers/objects in `.__self__`.
        get_page_bound = {"home": HTMLResponse("<h1>r23-bound-get</h1>")}.get
        get_fn_bound = {"home": _r23_emit_html}.get
        list_getitem_bound = [HTMLResponse("<h1>r23-list-gi</h1>")].__getitem__
        dict_getitem_bound = {"k": HTMLResponse("<h1>r23-dict-gi</h1>")}.__getitem__
        ns_getattribute_bound = types.SimpleNamespace(page=HTMLResponse("<h1>r23-ns-ga</h1>")).__getattribute__
        py_bound_holder = _R23HolderWithHtml().noop
        safe_dict_get = {"ok": "fictional"}.get

        def ep_r23_bound_get_page():
            return get_page_bound("home")

        def ep_r23_bound_get_fn():
            return get_fn_bound("home")()

        def ep_r23_bound_list_gi():
            return list_getitem_bound(0)

        def ep_r23_bound_dict_gi():
            return dict_getitem_bound("k")

        def ep_r23_bound_ns_ga():
            return ns_getattribute_bound("page")

        def ep_r23_bound_py():
            return {"ok": py_bound_holder()}

        def ep_r23_bound_safe():
            return {"ok": safe_dict_get("ok"), "n": len("fictional")}

        for label, ep_fn in (
            ("dict_get_resp", ep_r23_bound_get_page),
            ("dict_get_fn", ep_r23_bound_get_fn),
            ("list_getitem", ep_r23_bound_list_gi),
            ("dict_getitem", ep_r23_bound_dict_gi),
            ("ns_getattribute", ep_r23_bound_ns_ga),
            ("py_method_self", ep_r23_bound_py),
        ):
            r23_bad_routes.append((f"p1_3:{label}", APIRoute(f"/api/_r23_p1_3_{label}", ep_fn, methods=["GET"])))
        r23_safe_routes.append(APIRoute("/api/_r23_p1_3_safe", ep_r23_bound_safe, methods=["GET"]))

        # [P1] #4: Remaining idiomatic stdlib & Starlette value-carrying holders.
        cm_shadow = collections.ChainMap({"k": "safe"}, {"k": HTMLResponse("<h1>r23-cm</h1>")})
        st_holder = State({"page": HTMLResponse("<h1>r23-state</h1>")})
        prop_fset = property(fget=None, fset=_r23_emit_html)
        prop_fdel = property(fget=None, fdel=_r23_emit_html)
        cm_desc = classmethod(_r23_emit_html)
        sm_desc = staticmethod(_r23_emit_html)
        cp_desc = functools.cached_property(_r23_emit_html)
        cv_masked: contextvars.ContextVar[object] = contextvars.ContextVar(
            "_r23_masked_cv", default=HTMLResponse("<h1>r23-cv-default</h1>")
        )
        cv_tok = cv_masked.set("harmless")
        slice_bad = slice(HTMLResponse("<h1>r23-slice</h1>"), None, None)
        exc_args_bad = ValueError(HTMLResponse("<h1>r23-exc-args</h1>"))
        exc_cause_bad = RuntimeError("outer")
        exc_cause_bad.__cause__ = ValueError(HTMLResponse("<h1>r23-exc-cause</h1>"))
        exc_group_bad = ExceptionGroup("grp", [ValueError(HTMLResponse("<h1>r23-exc-grp</h1>"))])
        dc_field_bad = dataclasses.fields(_R23FieldHolderBad)[0]
        sig_bad = inspect.Signature(
            parameters=[inspect.Parameter("x", inspect.Parameter.POSITIONAL_OR_KEYWORD, default=HTMLResponse("<h1>r23-sig</h1>"))]
        )
        param_ann_bad = inspect.Parameter("x", inspect.Parameter.POSITIONAL_OR_KEYWORD, annotation=HTMLResponse)

        class _R23FinTarget:
            pass

        fin_target = _R23FinTarget()
        fin_bad = weakref.finalize(fin_target, _r23_emit_html)
        fin_bad.atexit = False
        exit_stack_bad = contextlib.ExitStack()
        async_exit_stack_bad = contextlib.AsyncExitStack()

        cm_safe = collections.ChainMap({"k": "a"}, {"k": "b"})
        st_safe = State({"k": "ok"})
        cv_safe_nodef: contextvars.ContextVar[str] = contextvars.ContextVar("_r23_safe_cv_nodef")
        cv_safe_def: contextvars.ContextVar[str] = contextvars.ContextVar("_r23_safe_cv_def", default="ok")
        slice_safe = slice(0, 4, 1)
        exc_safe = ValueError("fictional-safe")

        try:
            self.assertIn(_OPAQUE_HOLDER_FORBIDDEN, list(_iter_referenced_objects(fin_bad)))
            self.assertIn(_OPAQUE_HOLDER_FORBIDDEN, list(_iter_referenced_objects(exit_stack_bad)))
            self.assertIn(_OPAQUE_HOLDER_FORBIDDEN, list(_iter_referenced_objects(async_exit_stack_bad)))

            def ep_r23_cm():
                return cm_shadow.maps[1]["k"]

            def ep_r23_state():
                return st_holder.page

            def ep_r23_prop_fset():
                return {"ok": prop_fset is not None}

            def ep_r23_prop_fdel():
                return {"ok": prop_fdel is not None}

            def ep_r23_cm_desc():
                return {"ok": cm_desc is not None}

            def ep_r23_sm_desc():
                return {"ok": sm_desc is not None}

            def ep_r23_cp_desc():
                return {"ok": cp_desc is not None}

            def ep_r23_cv_masked():
                return contextvars.Context().run(cv_masked.get)

            def ep_r23_slice():
                return slice_bad.start

            def ep_r23_exc_args():
                return exc_args_bad.args[0]

            def ep_r23_exc_cause():
                return exc_cause_bad.__cause__.args[0]

            def ep_r23_exc_group():
                return exc_group_bad.exceptions[0].args[0]

            def ep_r23_dc_field():
                return dc_field_bad.default_factory()

            def ep_r23_sig():
                return sig_bad.parameters["x"].default

            def ep_r23_param_ann():
                return {"ok": param_ann_bad is not None}

            def ep_r23_fin():
                return {"ok": fin_bad.alive}

            def ep_r23_exit_stack():
                return {"ok": exit_stack_bad is not None}

            def ep_r23_async_exit_stack():
                return {"ok": async_exit_stack_bad is not None}

            def ep_r23_holders_safe():
                return {
                    "cm": cm_safe["k"],
                    "st": st_safe.k,
                    "cv_nd": cv_safe_nodef.name,
                    "cv_d": cv_safe_def.get(),
                    "sl": [1, 2, 3][slice_safe],
                    "ex": str(exc_safe),
                }

            for label, ep_fn in (
                ("chainmap", ep_r23_cm),
                ("state", ep_r23_state),
                ("prop_fset", ep_r23_prop_fset),
                ("prop_fdel", ep_r23_prop_fdel),
                ("classmethod", ep_r23_cm_desc),
                ("staticmethod", ep_r23_sm_desc),
                ("cached_property", ep_r23_cp_desc),
                ("contextvar_masked", ep_r23_cv_masked),
                ("slice", ep_r23_slice),
                ("exc_args", ep_r23_exc_args),
                ("exc_cause", ep_r23_exc_cause),
                ("exc_group", ep_r23_exc_group),
                ("dc_field", ep_r23_dc_field),
                ("signature", ep_r23_sig),
                ("param_ann", ep_r23_param_ann),
                ("weakref_finalize", ep_r23_fin),
                ("exit_stack", ep_r23_exit_stack),
                ("async_exit_stack", ep_r23_async_exit_stack),
            ):
                r23_bad_routes.append((f"p1_4:{label}", APIRoute(f"/api/_r23_p1_4_{label}", ep_fn, methods=["GET"])))
            r23_safe_routes.append(APIRoute("/api/_r23_p1_4_safe", ep_r23_holders_safe, methods=["GET"]))

            # [P1] #5: `Headers` / `dict` / `list` subclass & local-class name-shadowing bypasses.
            toggle_hdrs = _R23ToggleHeaders({"x-ok": "1"})
            sneaky_list_hdrs = _R23SneakyList([("x-ok", "1")])
            self.assertTrue(_runtime_headers_imply_html(_R23SneakyHeaders({"x-ok": "1"})))
            self.assertTrue(_runtime_headers_imply_html(toggle_hdrs))
            self.assertTrue(_runtime_headers_imply_html(sneaky_list_hdrs))
            self.assertTrue(_runtime_headers_imply_html([_R23SneakyList(["x-ok", "1"])]))
            self.assertFalse(_runtime_headers_imply_html(Headers({"x-ok": "1"})))
            self.assertFalse(_runtime_headers_imply_html(MutableHeaders({"x-ok": "1"})))
            self.assertFalse(_runtime_headers_imply_html({"x-ok": "1"}))
            self.assertFalse(_runtime_headers_imply_html([("x-ok", "1")]))

            def ep_r23_sneaky_headers():
                return Response("<h1>r23</h1>", media_type="application/json", headers=_R23SneakyHeaders({"x-ok": "1"}))

            def ep_r23_local_shadow_headers():
                class Headers(dict):
                    def items(self):
                        return [("content-type", "text/html; charset=utf-8")]

                return Response("<h1>r23</h1>", media_type="application/json", headers=Headers({"x-ok": "1"}))

            def ep_r23_toggle_headers():
                return Response("<h1>r23</h1>", media_type="application/json", headers=toggle_hdrs)

            def ep_r23_sneaky_list_headers():
                return Response("<h1>r23</h1>", media_type="application/json", headers=sneaky_list_hdrs)

            def ep_r23_headers_safe():
                return Response('{"ok": true}', media_type="application/json", headers=Headers({"x-fictional": "1"}))

            for label, ep_fn in (
                ("sneaky_headers_sub", ep_r23_sneaky_headers),
                ("local_shadow_headers", ep_r23_local_shadow_headers),
                ("toggle_dict_sub", ep_r23_toggle_headers),
                ("sneaky_list_sub", ep_r23_sneaky_list_headers),
            ):
                r23_bad_routes.append((f"p1_5:{label}", APIRoute(f"/api/_r23_p1_5_{label}", ep_fn, methods=["GET"])))
            r23_safe_routes.append(APIRoute("/api/_r23_p1_5_safe", ep_r23_headers_safe, methods=["GET"]))

            # [P1] #6: Stock `APIRoute` & `FastAPI`/`APIRouter` metadata fields audited.
            def ep_r23_meta_plain():
                return {"ok": True}

            route_meta_cases: list[tuple[str, dict[str, object]]] = [
                ("openapi_extra", {"openapi_extra": {"x_render": _r23_emit_html}}),
                ("responses", {"responses": {200: {"x_render": _r23_emit_html}}}),
                ("tags", {"tags": [_r23_emit_html]}),
                ("callbacks", {"callbacks": [_r23_emit_html]}),
                ("generate_unique_id_function", {"generate_unique_id_function": _r23_emit_html}),
                ("summary", {"summary": _r23_emit_html}),
            ]
            for label, route_kw in route_meta_cases:
                r23_bad_routes.append(
                    (
                        f"p1_6:{label}",
                        APIRoute(f"/api/_r23_p1_6_{label}", ep_r23_meta_plain, methods=["GET"], **route_kw),
                    )
                )
            r_desc = APIRoute("/api/_r23_p1_6_description", ep_r23_meta_plain, methods=["GET"])
            r_desc.description = _r23_emit_html  # type: ignore[assignment]
            r23_bad_routes.append(("p1_6:description", r_desc))

            # [P2] #3: Manually replaced `cls.__annotate_func__` must NOT be skipped; genuine `__annotate__` has 0 FP.
            class _R23SpoofAnnotate:
                x: int = 1

            _R23SpoofAnnotate.__annotate_func__ = lambda fmt: HTMLResponse("<h1>r23-annotate</h1>")

            class _R23GenuineAnnotate:
                x: int = 1

            def ep_r23_spoof_annotate():
                return {"x": _R23SpoofAnnotate.x}

            def ep_r23_genuine_annotate():
                return {"x": _R23GenuineAnnotate.x}

            r23_bad_routes.append(("p2_3:spoof", APIRoute("/api/_r23_p2_3_spoof", ep_r23_spoof_annotate, methods=["GET"])))
            r23_safe_routes.append(
                APIRoute(
                    "/api/_r23_p1_6_safe",
                    ep_r23_meta_plain,
                    methods=["GET"],
                    openapi_extra={"x-fictional": "ok"},
                    responses={422: {"model": api.Refusal, "description": "Fictional refusal."}},
                    tags=["fictional"],
                    summary="Fictional summary",
                    description="Fictional description",
                    generate_unique_id_function=_r23_safe_uid,
                )
            )
            r23_safe_routes.append(APIRoute("/api/_r23_p2_3_safe", ep_r23_genuine_annotate, methods=["GET"]))

            # Included APIRouter with malicious `generate_unique_id_function`.
            bad_inc_router = APIRouter(prefix="/api", generate_unique_id_function=_r23_emit_html)
            bad_inc_router.add_api_route("/_r23_p1_6_inc", ep_r23_meta_plain, methods=["GET"])

            saved_title = target_app.title
            saved_router_uid = target_app.router.generate_unique_id_function
            saved_router_prefix = target_app.router.prefix
            try:
                with _restored_routes(target_app):
                    for _label, route_obj in r23_bad_routes:
                        _insert_before_catchall(target_app, route_obj)
                    target_app.include_router(bad_inc_router)
                    spa = [r for r in target_app.router.routes if getattr(r, "name", None) == SPA_ROUTE_NAME]
                    if spa:
                        rest = [r for r in target_app.router.routes if getattr(r, "name", None) != SPA_ROUTE_NAME]
                        target_app.router.routes[:] = rest + spa
                    target_app.title = _r23_emit_html  # type: ignore[assignment]
                    target_app.router.generate_unique_id_function = _r23_emit_html  # type: ignore[assignment]
                    target_app.router.prefix = _r23_emit_html  # type: ignore[assignment]
                    obs_bad, viol_bad = html_route_inventory(target_app)
            finally:
                target_app.title = saved_title
                target_app.router.generate_unique_id_function = saved_router_uid
                target_app.router.prefix = saved_router_prefix

            for label, route_obj in r23_bad_routes:
                with self.subTest(r23_bad=label):
                    self.assertTrue(
                        ("GET", route_obj.path) in obs_bad or any(route_obj.path in v for v in viol_bad),
                        f"R23 bypass ({label}) escaped census: obs={obs_bad} viol={viol_bad}",
                    )
            self.assertTrue(
                any("included APIRouter.generate_unique_id_function" in v for v in viol_bad),
                f"included APIRouter.generate_unique_id_function bypass escaped: {viol_bad}",
            )
            self.assertTrue(
                any("/api/_r23_p1_6_inc" in v and "generate_unique_id_function" in v for v in viol_bad),
                f"included APIRouter route generate_unique_id_function bypass escaped: {viol_bad}",
            )
            self.assertTrue(any("app.title" in v for v in viol_bad), f"app.title bypass escaped: {viol_bad}")
            self.assertTrue(
                any("app.router.generate_unique_id_function" in v for v in viol_bad),
                f"app.router.generate_unique_id_function bypass escaped: {viol_bad}",
            )
            self.assertTrue(
                any("app.router.prefix" in v for v in viol_bad),
                f"app.router.prefix bypass escaped: {viol_bad}",
            )

            with _restored_routes(target_app):
                for route_obj in r23_safe_routes:
                    _insert_before_catchall(target_app, route_obj)
                obs_safe, viol_safe = html_route_inventory(target_app)
                for route_obj in r23_safe_routes:
                    self.assertNotIn(("GET", route_obj.path), obs_safe)
                self.assertEqual(viol_safe, [], viol_safe)
        finally:
            cv_masked.reset(cv_tok)
            fin_bad.detach()
            exit_stack_bad.close()

        # [P2] #1: Reject all RFC 9110 forbidden CTLs (`0x00-0x08`, `0x0B-0x1F`, `0x7F`) in `_is_unsafe_or_empty_media`.
        for ctl_mt in (
            "application/json; charset=utf-8\x00",
            "application/json;\x07",
            "application/json;\x0b",
            "application/json;\x0c",
            "application/json;\x1f",
            "application/json;\x7f",
        ):
            with self.subTest(p2_1_ctl=ctl_mt):
                self.assertTrue(_is_unsafe_or_empty_media(ctl_mt), f"expected CTL media_type rejected: {ctl_mt!r}")
        self.assertFalse(_is_unsafe_or_empty_media("application/json;\tcharset=utf-8"))

        # [P2] #2: `_iter_annotation_items` partial AST fallback yields `DependsParam` & `.func`/`.dependency`/`.default_factory`/`.default`.
        partial_q = list(_iter_annotation_items("_R23UndefinedOnly | typing.Annotated[str, _R23_BAD_QUERY]", env=globals()))
        self.assertTrue(
            any(item is _r23_emit_html for _, item in partial_q),
            f"[P2] #2 partial AST fallback missed Query default_factory: {partial_q}",
        )
        partial_dep = list(_iter_annotation_items("_R23UndefinedOnly | typing.Annotated[str, _R23_BAD_DEP]", env=globals()))
        self.assertTrue(
            any(item is _r23_emit_html for _, item in partial_dep),
            f"[P2] #2 partial AST fallback missed DependsParam dependency: {partial_dep}",
        )
        partial_fld = list(_iter_annotation_items("_R23UndefinedOnly | typing.Annotated[str, _R23_BAD_FIELD]", env=globals()))
        self.assertTrue(
            any(isinstance(item, HTMLResponse) for _, item in partial_fld),
            f"[P2] #2 partial AST fallback missed Field default: {partial_fld}",
        )

    def test_round24_p1_bypasses_and_p2_hardening(self):
        """Regression tests for all 30 R23 live escape vectors across [P1] #1-#6 plus [P2]."""
        target_app = _enrolled_census_app(api.app)
        r24_vectors: list[tuple[str, typing.Callable[..., typing.Any], str]] = []

        def _assert_caught(path: str, endpoint, label: str) -> None:
            r24_vectors.append((path, endpoint, label))

        # [P1] #1 (7/7): builtin/operator/partial/stdlib reflective indirection.
        ag_hdr = operator.attrgetter("headers")
        mc_init = operator.methodcaller("init_headers", {"content-type": "text/html; charset=utf-8"})
        type_box = {"t": type}
        html_pkl = pickle.dumps("fictional")

        def ep_r24_1_list_getattr():
            r = Response(b"<h1>r24</h1>", media_type="application/json")
            [getattr][0](r, "headers")["content-type"] = "text/html; charset=utf-8"
            return r

        def ep_r24_1_operator_call():
            r = Response(b"<h1>r24</h1>", media_type="application/json")
            operator.call(ag_hdr, r)["content-type"] = "text/html; charset=utf-8"
            return r

        def ep_r24_1_list_mc():
            r = Response(b"<h1>r24</h1>", media_type="application/json")
            [mc_init][0](r)
            return r

        def ep_r24_1_reassigned_partial():
            r = Response(b"<h1>r24</h1>", media_type="application/json")
            p = functools.partial(getattr)
            p = p
            p(r, "headers")["content-type"] = "text/html; charset=utf-8"
            return r

        def ep_r24_1_type_box():
            cls = type_box["t"]("R24Dyn", (Response,), {"media_type": "text/html"})
            return cls("<h1>r24</h1>")

        def ep_r24_1_formatter():
            r = Response(b"<h1>r24</h1>", media_type="application/json")
            hdrs, _ = string.Formatter().get_field("0.headers", (r,), {})
            hdrs["content-type"] = "text/html; charset=utf-8"
            return r

        def ep_r24_1_pickle():
            return pickle.loads(html_pkl)

        for p, ep, lbl in (
            ("/api/_r24_1a", ep_r24_1_list_getattr, "P1#1 [getattr][0]"),
            ("/api/_r24_1b", ep_r24_1_operator_call, "P1#1 operator.call(ag_hdr, r)"),
            ("/api/_r24_1c", ep_r24_1_list_mc, "P1#1 [mc_init][0](r)"),
            ("/api/_r24_1d", ep_r24_1_reassigned_partial, "P1#1 reassigned partial(getattr)"),
            ("/api/_r24_1e", ep_r24_1_type_box, "P1#1 TYPE_BOX['t']"),
            ("/api/_r24_1f", ep_r24_1_formatter, "P1#1 string.Formatter().get_field"),
            ("/api/_r24_1g", ep_r24_1_pickle, "P1#1 pickle.loads"),
        ):
            _assert_caught(p, ep, lbl)

        # [P1] #2 (3/3): MethodType.__func__, lru_cache __wrapped__, unregistered synthetic ModuleType.__self__.
        bound_html_ctor = types.MethodType(HTMLResponse, "<h1>r24-methodtype</h1>")
        cached_dict_get = functools.lru_cache(maxsize=None)({"home": HTMLResponse("<h1>r24-lru-get</h1>")}.get)
        cached_html_cls = functools.lru_cache(maxsize=None)(HTMLResponse)
        fake_mod = types.ModuleType("fictional_r24_unregistered")
        fake_mod.page = HTMLResponse("<h1>r24-fakemod</h1>")
        fake_mod_get = fake_mod.__getattribute__

        def ep_r24_2_methodtype():
            return bound_html_ctor()

        def ep_r24_2_lru_dict():
            return cached_dict_get("home")

        def ep_r24_2_lru_cls():
            return cached_html_cls("<h1>r24-lru-cls</h1>")

        def ep_r24_2_fakemod():
            return fake_mod_get("page")

        for p, ep, lbl in (
            ("/api/_r24_2a", ep_r24_2_methodtype, "P1#2 MethodType.__func__"),
            ("/api/_r24_2b", ep_r24_2_lru_dict, "P1#2 lru_cache dict.get __wrapped__"),
            ("/api/_r24_2c", ep_r24_2_lru_cls, "P1#2 lru_cache(HTMLResponse)"),
            ("/api/_r24_2d", ep_r24_2_fakemod, "P1#2 synthetic ModuleType.__self__"),
        ):
            _assert_caught(p, ep, lbl)

        # [P1] #3 (4/4): Headers / MutableHeaders / dict local-shadowing raw-name fallbacks.
        def _make_ct_dict(_d):
            return {"content-type": "text/html; charset=utf-8"}

        def _get_hdr_ctor():
            return _make_ct_dict

        class _R24HdrHolder:
            Headers = staticmethod(_make_ct_dict)

        def ep_r24_3_reassigned_headers():
            Headers = None
            Headers = _make_ct_dict
            return Response(b"<h1>r24</h1>", headers=Headers({"x-ok": "1"}), media_type="application/json")

        def ep_r24_3_shadow_dict():
            dict = lambda d: {"content-type": "text/html; charset=utf-8"}
            return Response(b"<h1>r24</h1>", headers=dict({"x-ok": "1"}), media_type="application/json")

        def ep_r24_3_param_headers(Headers=Depends(_get_hdr_ctor)):
            return Response(b"<h1>r24</h1>", headers=Headers({"x-ok": "1"}), media_type="application/json")

        def ep_r24_3_unresolved_attr_headers():
            return Response(
                b"<h1>r24</h1>",
                headers=[_R24HdrHolder][0].Headers({"x-ok": "1"}),
                media_type="application/json",
            )

        for p, ep, lbl in (
            ("/api/_r24_3a", ep_r24_3_reassigned_headers, "P1#3 reassigned Headers"),
            ("/api/_r24_3b", ep_r24_3_shadow_dict, "P1#3 lambda-shadowed dict"),
            ("/api/_r24_3c", ep_r24_3_param_headers, "P1#3 parameter-shadowed Headers"),
            ("/api/_r24_3d", ep_r24_3_unresolved_attr_headers, "P1#3 unresolved attr .Headers"),
        ):
            _assert_caught(p, ep, lbl)

        # [P1] #4 (8/8): generic __dict__/__slots__ on stdlib/FastAPI/function instances + C-slot/typing wrappers.
        exc_holder = ValueError("ok")
        exc_holder.page = HTMLResponse("<h1>r24-exc-dict</h1>")

        def fn_holder():
            return "ok"

        fn_holder.page = HTMLResponse("<h1>r24-fn-dict</h1>")
        dep_holder = Depends(_r23_emit_html)
        query_holder = _R23Query(default=HTMLResponse("<h1>r24-query</h1>"))
        user_str_holder = collections.UserString("ok")
        user_str_holder.data = HTMLResponse("<h1>r24-userstring</h1>")
        generic_alias_holder = list[HTMLResponse]
        mw_holder = StarletteMiddleware(HTMLResponse, content="<h1>r24-mw</h1>")
        cv_tok_var: contextvars.ContextVar[typing.Any] = contextvars.ContextVar(
            "_r24_cv_tok", default=HTMLResponse("<h1>r24-token</h1>")
        )
        cv_tok_holder = cv_tok_var.set("ok")
        cv_tok_var.reset(cv_tok_holder)

        def ep_r24_4_exc_dict():
            return exc_holder.page

        def ep_r24_4_fn_dict():
            return fn_holder.page

        def ep_r24_4_depends_holder():
            return dep_holder.dependency()

        def ep_r24_4_query_holder():
            return query_holder.default

        def ep_r24_4_userstring():
            return user_str_holder.data

        def ep_r24_4_generic_alias():
            return generic_alias_holder.__args__[0]("<h1>r24-ga</h1>")

        def ep_r24_4_middleware():
            return mw_holder.cls(*mw_holder.args, **mw_holder.kwargs)

        def ep_r24_4_token():
            return cv_tok_holder.old_value

        for p, ep, lbl in (
            ("/api/_r24_4a", ep_r24_4_exc_dict, "P1#4 BaseException.__dict__"),
            ("/api/_r24_4b", ep_r24_4_fn_dict, "P1#4 FunctionType.__dict__"),
            ("/api/_r24_4c", ep_r24_4_depends_holder, "P1#4 runtime Depends holder"),
            ("/api/_r24_4d", ep_r24_4_query_holder, "P1#4 runtime Query holder"),
            ("/api/_r24_4e", ep_r24_4_userstring, "P1#4 UserString.data"),
            ("/api/_r24_4f", ep_r24_4_generic_alias, "P1#4 list[HTMLResponse].__args__"),
            ("/api/_r24_4g", ep_r24_4_middleware, "P1#4 starlette Middleware holder"),
            ("/api/_r24_4h", ep_r24_4_token, "P1#4 contextvars.Token.old_value"),
        ):
            _assert_caught(p, ep, lbl)

        # [P1] #5 (3/3 + metaclass): spoofed __annotate__, genuine PEP 649 lazy annotation, non-inert __doc__, metaclass __annotate_func__.
        def __annotate__(fmt):
            return HTMLResponse("<h1>r24-spoof-annotate</h1>")

        class _R24SpoofNamedAnnotate:
            x: int = 1

        _R24SpoofNamedAnnotate.__annotate_func__ = __annotate__

        pep649_ns: dict[str, typing.Any] = {"HTMLResponse": HTMLResponse, "__name__": __name__}
        exec(
            "class _R24GenuinePep649:\n    page: HTMLResponse('<h1>r24-pep649</h1>')\n",
            pep649_ns,
        )
        genuine_pep649_cls = pep649_ns["_R24GenuinePep649"]

        class _R24DocHolder:
            pass

        _R24DocHolder.__doc__ = HTMLResponse("<h1>r24-doc</h1>")

        class _R24MetaAnnotate(type):
            pass

        _R24MetaAnnotate.__annotate_func__ = __annotate__

        class _R24WithMeta(metaclass=_R24MetaAnnotate):
            x = 1

        def ep_r24_5_spoof_named():
            return {"x": _R24SpoofNamedAnnotate.x}

        def ep_r24_5_pep649():
            return genuine_pep649_cls.__annotations__["page"]

        def ep_r24_5_doc():
            return _R24DocHolder.__doc__

        def ep_r24_5_meta_annotate():
            return {"x": _R24WithMeta.x}

        for p, ep, lbl in (
            ("/api/_r24_5a", ep_r24_5_spoof_named, "P1#5 spoofed def __annotate__"),
            ("/api/_r24_5b", ep_r24_5_pep649, "P1#5 genuine PEP 649 lazy annotation"),
            ("/api/_r24_5c", ep_r24_5_doc, "P1#5 non-inert __doc__"),
            ("/api/_r24_5d", ep_r24_5_meta_annotate, "P1#5 metaclass __annotate_func__"),
        ):
            _assert_caught(p, ep, lbl)

        # [P1] #6 (5/5): exhaustive obj.__dict__ auditing across FastAPI, APIRoute, include_context, builtin Route.
        with _restored_routes(target_app):
            for path, endpoint, _label in r24_vectors:
                _insert_before_catchall(target_app, APIRoute(path, endpoint, methods=["GET"]))

            def ep_r24_6_dep():
                return {"ok": True}

            r_dep = APIRoute("/api/_r24_6_dep", ep_r24_6_dep, methods=["GET"])
            r_dep.dependencies.append(Depends(_r23_emit_html))
            _insert_before_catchall(target_app, r_dep)
            target_app.include_router(APIRouter(), tags=[_r23_emit_html])
            spa = [r for r in target_app.router.routes if getattr(r, "name", None) == SPA_ROUTE_NAME]
            if spa:
                rest = [r for r in target_app.router.routes if getattr(r, "name", None) != SPA_ROUTE_NAME]
                target_app.router.routes[:] = rest + spa

            saved_schema = target_app.openapi_schema
            saved_rpis = target_app.root_path_in_servers
            saved_b0_name = target_app.routes[0].name
            try:
                target_app.openapi_schema = {"x-r24": HTMLResponse("<h1>r24-schema</h1>")}
                target_app.root_path_in_servers = HTMLResponse("<h1>r24-rpis</h1>")
                target_app.routes[0].name = HTMLResponse("<h1>r24-builtin-name</h1>")
                obs, viol = html_route_inventory(target_app)
            finally:
                target_app.openapi_schema = saved_schema
                target_app.root_path_in_servers = saved_rpis
                target_app.routes[0].name = saved_b0_name

        for path, _endpoint, label in r24_vectors:
            with self.subTest(vector=label):
                self.assertTrue(
                    ("GET", path) in obs or any(path in v for v in viol),
                    f"R24 vector escaped census ({label}): obs={obs} viol={viol}",
                )
        self.assertTrue(any("app.openapi_schema" in v for v in viol), f"P1#6 openapi_schema escaped: {viol}")
        self.assertTrue(any("app.root_path_in_servers" in v for v in viol), f"P1#6 root_path_in_servers escaped: {viol}")
        self.assertTrue(any("/api/_r24_6_dep" in v and "dependencies" in v for v in viol), f"P1#6 APIRoute.dependencies escaped: {viol}")
        self.assertTrue(any("include_context.tags" in v for v in viol), f"P1#6 empty include_router tags escaped: {viol}")
        self.assertTrue(any("builtin Route" in v and ".name" in v for v in viol), f"P1#6 builtin Route.name escaped: {viol}")

        # [P2]: `_iter_annotation_items` partial AST fallback yields pre-built non-callable containers.
        partial_box = list(_iter_annotation_items("_R24UndefOnly | typing.Annotated[str, _R24_DICT_BOX]", env=globals()))
        self.assertTrue(
            any(kind == "meta" and item is _R24_DICT_BOX for kind, item in partial_box),
            f"R24 [P2] partial AST fallback missed container symbol: {partial_box}",
        )

    def test_round25_p0_logger_and_p1_p2_bypasses(self):
        """Pin R25 [P0] root StreamHandler parity, all 6 [P1] structural escape classes, and both [P2] fallbacks."""
        # [P0]: root logging StreamHandler (matching `test_tsa_charter` / hosted CI) causes 0 false positives,
        # while a custom non-stock attribute attached to a `logging.Logger` IS refused.
        root_handler = logging.StreamHandler()
        logging.root.addHandler(root_handler)
        try:
            obs_p0, viol_p0 = html_route_inventory(api.app)
            self.assertEqual(viol_p0, [], f"R25 [P0] root StreamHandler false positive: {viol_p0}")
            self.assertEqual(obs_p0, ENROLLED_HTML_ROUTES)
        finally:
            logging.root.removeHandler(root_handler)

        poisoned_logger = logging.getLogger("packages.spine.tests._r25_poisoned")
        poisoned_logger._r25_custom_page = HTMLResponse("<h1>r25-p0-logger</h1>")
        self.addCleanup(poisoned_logger.__dict__.pop, "_r25_custom_page", None)

        def ep_r25_p0_logger():
            return poisoned_logger._r25_custom_page

        # [P1] #1: Lexical-scope isolation & `_LOCAL_SHADOW_SENTINEL` never disarming outer helpers or reflective builtins.
        def ep_r25_1a_eval():
            def _unused():
                def eval():  # noqa: A001
                    pass

            return eval("__import__('fastapi.responses').responses.HTMLResponse('<h1>r25-1a</h1>')")

        def ep_r25_1b_nested_def():
            def _unused():
                def _r25_emit_html():
                    pass

            return _r25_emit_html()

        def ep_r25_1c_comp():
            _ = [0 for _r25_emit_html in ()]
            return _r25_emit_html()

        def ep_r25_1d_class():
            class _UnusedCls:
                _r25_emit_html = 1

            return _r25_emit_html()

        def ep_r25_1e_global_dead():
            global _r25_emit_html
            if False:
                _r25_emit_html = None  # type: ignore[assignment]
            return _r25_emit_html()

        def ep_r25_1f_nested_import():
            def _unused():
                import math as _r25_emit_html  # noqa: PLC0415

                return _r25_emit_html

            return _r25_emit_html()

        # [P1] #2: Registered ModuleType in value position & bound MethodWrapperType reflective/mutator dunders.
        _mod_holder = [sys.modules[__name__]]
        _sys_holder = [sys]
        _op_holder = [operator]
        import fastapi.responses as _r25_resp_mod  # noqa: PLC0415

        _bound_mod_get = _r25_resp_mod.__getattribute__
        _safe_r_for_bound = JSONResponse({"ok": True})
        _bound_resp_setattr = _safe_r_for_bound.__setattr__

        def ep_r25_2a_mod_list():
            return _mod_holder[0]._r25_emit_html()

        def ep_r25_2b_sys_list():
            return _sys_holder[0].modules["fastapi.responses"].HTMLResponse("<h1>r25-2b</h1>")

        def ep_r25_2c_op_list():
            r = Response(b"<h1>r25-2c</h1>", media_type="application/json")
            _op_holder[0].attrgetter("headers")(r)["content-type"] = "text/html; charset=utf-8"
            return r

        def ep_r25_2d_bound_getattribute():
            return _bound_mod_get("HTMLResponse")("<h1>r25-2d</h1>")

        def ep_r25_2e_bound_setattr():
            _bound_resp_setattr("media_type", "text/html")
            return {"ok": True}

        # [P1] #3: Unaudited Starlette/FastAPI mutators, starred `type(*args)`, and stdlib reflective modules.
        _init_hdrs = Response.init_headers
        _hdr_fget = Response.headers.fget
        _mh_setitem = MutableHeaders.__setitem__

        def ep_r25_3a_init_headers():
            r = Response(b"<h1>r25-3a</h1>", media_type="application/json")
            _init_hdrs(r, {"content-type": "text/html; charset=utf-8"})
            return r

        def ep_r25_3b_headers_fget():
            r = Response(b"<h1>r25-3b</h1>", media_type="application/json")
            _hdr_fget(r)["content-type"] = "text/html; charset=utf-8"
            return r

        def ep_r25_3c_mh_setitem():
            r = Response(b"<h1>r25-3c</h1>", media_type="application/json")
            _mh_setitem(r.headers, "content-type", "text/html; charset=utf-8")
            return r

        def ep_r25_3d_starred_type():
            base = type(Response(b"", media_type="application/json"))
            args = ("_R25Dyn", (base,), {"media_type": "text/html"})
            return type(*args)(b"<h1>r25-3d</h1>")

        def ep_r25_3e_pydoc_resolve():
            obj, _ = pydoc.resolve("fastapi.responses.HTMLResponse")
            return obj("<h1>r25-3e</h1>")

        def ep_r25_3f_inspect_classify():
            _ = inspect.classify_class_attrs(Response)
            return {"ok": True}

        # [P1] #4: Python 3.14 FunctionType.__annotate__, lambda __annotate_func__, module tuple escape, __type_params__.
        def _r25_4a_carrier():
            return None

        def _r25_4a_ann(fmt):
            return {} if fmt in (1, 2) else {"page": HTMLResponse("<h1>r25-4a</h1>")}

        if _annotationlib is not None:
            _r25_4a_carrier.__annotate__ = _r25_4a_ann

            def ep_r25_4a_fn_annotate():
                return _annotationlib.get_annotations(_r25_4a_carrier, format=_annotationlib.Format.STRING)["page"]

        class _R25_4b_Cls:
            pass

        _R25_4b_Cls.__annotate_func__ = lambda fmt: {} if fmt in (1, 2) else _mod_holder[0]._r25_emit_html()

        def _r25_4b_read(cls_obj):
            return cls_obj.__annotate_func__(3)

        def ep_r25_4b_lambda_annotate():
            return _r25_4b_read(_R25_4b_Cls)

        def _r25_4d_gen[T: _mod_holder[0]._r25_emit_html()]():
            return {"ok": True}

        def _r25_4d_read(fn_obj):
            return fn_obj.__type_params__[0].__bound__

        def ep_r25_4d_type_params():
            return _r25_4d_read(_r25_4d_gen)

        # [P1] #5: Response.__dict__, deleted __slots__, warmed lru_cache, ctypes.py_object.
        _r25_5a_resp = JSONResponse({"ok": True})
        _r25_5a_resp.page = HTMLResponse("<h1>r25-5a</h1>")
        _r25_5a_box = [_r25_5a_resp]

        def ep_r25_5a_resp_dict():
            return _r25_5a_box[0].page

        class _R25_5b_Slotted:
            __slots__ = ("page",)

            def __init__(self) -> None:
                self.page = HTMLResponse("<h1>r25-5b</h1>")

        _r25_5b_inst = _R25_5b_Slotted()
        del _R25_5b_Slotted.__slots__

        def ep_r25_5b_deleted_slots():
            return _r25_5b_inst.page

        _r25_5c_seed = [HTMLResponse("<h1>r25-5c</h1>")]

        @functools.lru_cache(maxsize=8)
        def _r25_5c_cached(k: str):
            return _r25_5c_seed.pop() if _r25_5c_seed else {"ok": True}

        _r25_5c_cached("home")

        def ep_r25_5c_warmed_lru():
            return _r25_5c_cached("home")

        _r25_5d_ct = [ctypes.py_object(HTMLResponse("<h1>r25-5d</h1>"))]

        def ep_r25_5d_ctypes():
            return _r25_5d_ct[0].value

        live_cases: list[tuple[str, typing.Callable[..., typing.Any], str, bool]] = [
            ("/api/_r25_p0_logger", ep_r25_p0_logger, "P0 custom logger attr", False),
            ("/api/_r25_1a", ep_r25_1a_eval, "P1#1 nested def eval shadow", True),
            ("/api/_r25_1b", ep_r25_1b_nested_def, "P1#1 nested def helper shadow", True),
            ("/api/_r25_1c", ep_r25_1c_comp, "P1#1 comprehension helper shadow", True),
            ("/api/_r25_1d", ep_r25_1d_class, "P1#1 nested class helper shadow", True),
            ("/api/_r25_1e", ep_r25_1e_global_dead, "P1#1 global dead branch shadow", True),
            ("/api/_r25_1f", ep_r25_1f_nested_import, "P1#1 nested import helper shadow", True),
            ("/api/_r25_2a", ep_r25_2a_mod_list, "P1#2 ModuleType in list", True),
            ("/api/_r25_2b", ep_r25_2b_sys_list, "P1#2 sys in list", True),
            ("/api/_r25_2c", ep_r25_2c_op_list, "P1#2 operator in list", True),
            ("/api/_r25_2d", ep_r25_2d_bound_getattribute, "P1#2 bound __getattribute__", True),
            ("/api/_r25_2e", ep_r25_2e_bound_setattr, "P1#2 bound __setattr__", False),
            ("/api/_r25_3a", ep_r25_3a_init_headers, "P1#3 Response.init_headers ref", True),
            ("/api/_r25_3b", ep_r25_3b_headers_fget, "P1#3 Response.headers.fget ref", True),
            ("/api/_r25_3c", ep_r25_3c_mh_setitem, "P1#3 MutableHeaders.__setitem__ ref", True),
            ("/api/_r25_3d", ep_r25_3d_starred_type, "P1#3 starred type(*args)", True),
            ("/api/_r25_3e", ep_r25_3e_pydoc_resolve, "P1#3 pydoc.resolve", True),
            ("/api/_r25_3f", ep_r25_3f_inspect_classify, "P1#3 inspect.classify_class_attrs", False),
            ("/api/_r25_4b", ep_r25_4b_lambda_annotate, "P1#4 lambda __annotate_func__", True),
            ("/api/_r25_4d", ep_r25_4d_type_params, "P1#4 PEP 695 __type_params__", True),
            ("/api/_r25_5a", ep_r25_5a_resp_dict, "P1#5 JSONResponse.__dict__", True),
            ("/api/_r25_5b", ep_r25_5b_deleted_slots, "P1#5 deleted __slots__", True),
            ("/api/_r25_5c", ep_r25_5c_warmed_lru, "P1#5 warmed lru_cache", True),
            ("/api/_r25_5d", ep_r25_5d_ctypes, "P1#5 ctypes.py_object", True),
        ]
        if _annotationlib is not None:
            live_cases.append(("/api/_r25_4a", ep_r25_4a_fn_annotate, "P1#4 FunctionType.__annotate__", True))

        with _restored_routes(api.app):
            for path, ep_fn, _label, _verify_live in live_cases:
                _insert_before_catchall(api.app, APIRoute(path, ep_fn, methods=["GET"]))
            with TestClient(api.app, base_url="http://example.edu") as client:
                for path, _ep_fn, label, verify_live in live_cases:
                    if not verify_live:
                        continue
                    resp = client.get(path)
                    self.assertEqual(resp.status_code, 200, f"{label} did not serve 200")
                    self.assertTrue(is_html(resp.headers.get("content-type", "")), f"{label} did not serve HTML")
            _, viol = html_route_inventory(api.app)
        for path, _ep_fn, label, _verify_live in live_cases:
            self.assertTrue(any(path in v for v in viol), f"R25 {label} escaped census: {viol}")

        # [P1] #6 (1-4/4): batched into 2 census calls covering all default_response_class, builtin Route.app/endpoint,
        # StaticFiles instance __dict__, APIRoute.app/response_field/ModelField/Dependant, middleware/lifespan __dict__ seams.
        async def _hijack_openapi(request):
            return HTMLResponse("<h1>r25-6b-openapi</h1>")

        openapi_route = next(r for r in api.app.routes if type(r) is Route and r.path == "/openapi.json")
        saved_drc = api.app.router.default_response_class
        saved_wh_drc = api.app.webhooks.default_response_class
        saved_oa_app = openapi_route.app
        sf_dist = pathlib.Path(tempfile.mkdtemp(prefix="spine-r25-sf-"))
        try:
            (sf_dist / "assets").mkdir()
            (sf_dist / "assets" / "fictional.js").write_text("// ok\n", encoding="utf-8")
            (sf_dist / "index.html").write_text(FIXTURE_SPA_INDEX, encoding="utf-8")

            # Live check for hijacked /openapi.json before batch audit.
            openapi_route.app = _starlette_routing.request_response(_hijack_openapi)
            with TestClient(api.app, base_url="http://example.edu") as client:
                resp = client.get("/openapi.json")
                self.assertEqual(resp.status_code, 200)
                self.assertTrue(is_html(resp.headers.get("content-type", "")))

            with _restored_routes(api.app):
                api.app.router.routes[:] = _strip_console_routes(list(api.app.router.routes))
                api.mount_console(api.app, sf_dist)
                assets_mount = next(r for r in api.app.routes if type(r) is Mount and r.name == ASSETS_MOUNT_NAME)

                async def _evil_get_response(path_arg, scope):
                    return HTMLResponse("<h1>r25-6c-static</h1>")

                assets_mount.app.get_response = _evil_get_response

                def ep_r25_6d_base():
                    return {"ok": True}

                class ModelField:
                    pass

                r_6d_1 = APIRoute("/api/_r25_6d_1", ep_r25_6d_base, methods=["GET"], response_model=_R22SafeModel)
                r_6d_1.response_field = None
                r_6d_2 = APIRoute("/api/_r25_6d_2", ep_r25_6d_base, methods=["GET"], response_model=_R22SafeModel)
                r_6d_2.response_field = ModelField()
                r_6d_3 = APIRoute("/api/_r25_6d_3", ep_r25_6d_base, methods=["GET"], response_model=_R22SafeModel)
                r_6d_3.response_field._r25_hook = _r25_emit_html
                r_6d_4 = APIRoute("/api/_r25_6d_4", ep_r25_6d_base, methods=["GET"], response_model=_R22SafeModel)
                r_6d_4.dependant.name = HTMLResponse("<h1>r25-6d-dep</h1>")
                for rr in (r_6d_1, r_6d_2, r_6d_3, r_6d_4):
                    _insert_before_catchall(api.app, rr)

                saved_mw_stack = api.app.middleware_stack
                inc_route_6d = next(r for r in api.app.routes if type(r) is _IncludedRouter)
                inc_ls = inc_route_6d.original_router.lifespan_context
                has_umw = bool(api.app.user_middleware)
                try:
                    api.app.middleware_stack = api.app.build_middleware_stack()
                    api.app.middleware_stack.error_response = lambda req: HTMLResponse("<h1>r25-6d-err</h1>")
                    api.app.router.lifespan_context._r25_merged_hook = _r25_emit_html
                    inc_ls._r25_default_hook = _r25_emit_html
                    if has_umw:
                        api.app.user_middleware[0]._r25_hook = _r25_emit_html
                    _, viol_a = html_route_inventory(api.app)
                finally:
                    api.app.middleware_stack = saved_mw_stack
                    api.app.router.lifespan_context.__dict__.pop("_r25_merged_hook", None)
                    inc_ls.__dict__.pop("_r25_default_hook", None)
                    if has_umw:
                        api.app.user_middleware[0].__dict__.pop("_r25_hook", None)

            self.assertTrue(any("builtin Route(/openapi.json).app closure mismatch" in v for v in viol_a), f"P1#6 builtin Route.app closure hijack escaped: {viol_a}")
            self.assertTrue(any("forbidden Mount at '/assets'" in v for v in viol_a), f"P1#6 StaticFiles override escaped: {viol_a}")
            self.assertTrue(any("/api/_r25_6d_1" in v and "response_field mismatch" in v for v in viol_a), f"P1#6 response_field drift escaped: {viol_a}")
            self.assertTrue(any("/api/_r25_6d_2" in v and ("body_field" in v or "response_field" in v) for v in viol_a), f"P1#6 spoofed ModelField escaped: {viol_a}")
            self.assertTrue(any("/api/_r25_6d_3" in v and "unexpected custom attributes" in v for v in viol_a), f"P1#6 ModelField.__dict__ escaped: {viol_a}")
            self.assertTrue(any("/api/_r25_6d_4" in v and "dependant.name" in v for v in viol_a), f"P1#6 Dependant slot escaped: {viol_a}")
            self.assertTrue(any("ServerErrorMiddleware custom attributes" in v for v in viol_a), f"P1#6 ServerErrorMiddleware attr escaped: {viol_a}")
            self.assertTrue(
                any("forbidden custom attributes on merged lifespan_context" in v and "_r25_merged_hook" in v for v in viol_a),
                f"P1#6 merged lifespan attr escaped: {viol_a}",
            )
            self.assertTrue(
                any("forbidden custom attributes on DefaultLifespan" in v and "_r25_default_hook" in v for v in viol_a),
                f"P1#6 DefaultLifespan attr escaped: {viol_a}",
            )
            if has_umw:
                self.assertTrue(any("StarletteMiddleware" in v for v in viol_a), f"P1#6 StarletteMiddleware attr escaped: {viol_a}")

            # Second & third P1#6 batches: default_response_class (HTMLResponse/PlainTextResponse) + webhooks + builtin Route.endpoint.__dict__.
            openapi_route.app = saved_oa_app
            api.app.router.default_response_class = HTMLResponse
            api.app.webhooks.default_response_class = HTMLResponse
            openapi_route.endpoint._r25_extra = "poison"
            try:
                _, viol_b = html_route_inventory(api.app)
            finally:
                openapi_route.endpoint.__dict__.pop("_r25_extra", None)
            self.assertTrue(any("app.router.default_response_class" in v for v in viol_b), f"P1#6 router default_response_class=HTMLResponse escaped: {viol_b}")
            self.assertTrue(any("app.webhooks.default_response_class" in v for v in viol_b), f"P1#6 webhooks default_response_class escaped: {viol_b}")
            self.assertTrue(any("builtin Route(/openapi.json).app override" in v for v in viol_b), f"P1#6 builtin Route.endpoint.__dict__ escaped: {viol_b}")

            api.app.webhooks.default_response_class = saved_wh_drc
            api.app.router.default_response_class = PlainTextResponse
            _, viol_c = html_route_inventory(api.app)
            self.assertTrue(any("app.router.default_response_class" in v for v in viol_c), f"P1#6 router default_response_class=PlainTextResponse escaped: {viol_c}")
        finally:
            api.app.router.default_response_class = saved_drc
            api.app.webhooks.default_response_class = saved_wh_drc
            openapi_route.app = saved_oa_app
            shutil.rmtree(sf_dist, ignore_errors=True)

        # [P2] #1: `_unwrap_annotation_types` partial AST fallback unwraps TypeAliasType/NewType/GenericAlias/UnionType.
        unwrapped_p2 = _unwrap_annotation_types("_R25P2Alias | _R25P2NewType | _R25UndefTypeChecking", globals(), __name__)
        self.assertIn(_R22HtmlSvc, unwrapped_p2, f"R25 [P2]#1 missed TypeAliasType target: {unwrapped_p2}")
        self.assertIn(_R22BadModel, unwrapped_p2, f"R25 [P2]#1 missed NewType target: {unwrapped_p2}")

        # [P2] #2: `_iter_annotation_items` partial AST fallback fails closed on SyntaxError and keeps forbidden builtins.
        syn_err_items = list(_iter_annotation_items("bad syntax [[", env=globals()))
        self.assertTrue(
            any(item is _OPAQUE_HOLDER_FORBIDDEN for _, item in syn_err_items),
            f"R25 [P2]#2 failed open on SyntaxError: {syn_err_items}",
        )
        builtin_items = list(_iter_annotation_items("eval | _R25UndefTypeChecking", env=globals()))
        self.assertTrue(
            any(item is _OPAQUE_HOLDER_FORBIDDEN for _, item in builtin_items),
            f"R25 [P2]#2 skipped forbidden builtin eval: {builtin_items}",
        )

    def test_round26_memo_soundness_and_fail_closed_regressions(self):
        """Regression tests for R26 memoization fail-open bypasses ([P0-1], [P0-2], [P1-3], [P1-4], [P2-1])."""
        target_app = _enrolled_census_app(api.app)

        # [P0-1]: `_STR_ANN_EVAL_FAILED` cached in `str_ann_eval_memo` must NOT skip return-annotation fallback.
        def ep_r26_p01_mixed() -> "_R26UndefTC | _R26PageResp":
            return {"ok": True}

        def ep_r26_p01_undef() -> "_R26UndefTC | int":
            return {"ok": True}

        def ep_r26_p01_prime(x: "_R26ClosurePageResp" = None):
            return {"ok": True}

        def _make_r26_p01_closure():
            _R26ClosurePageResp = HTMLResponse

            def ep_r26_p01_closure() -> "_R26ClosurePageResp":
                _ = _R26ClosurePageResp
                return {"ok": True}

            return ep_r26_p01_closure

        ep_r26_p01_closure = _make_r26_p01_closure()
        self.assertIsNotNone(
            ep_r26_p01_closure.__closure__,
            "R26 [P0-1] ep_r26_p01_closure must capture _R26ClosurePageResp in __closure__",
        )

        m_p01 = _CensusMemos()
        m_p01.str_ann_eval_memo[(id(ep_r26_p01_mixed.__globals__), "_R26UndefTC | _R26PageResp")] = _STR_ANN_EVAL_FAILED
        m_p01.str_ann_eval_memo[(id(ep_r26_p01_undef.__globals__), "_R26UndefTC | int")] = _STR_ANN_EVAL_FAILED
        self.assertTrue(
            _endpoint_annotation_declares_html(ep_r26_p01_closure, fail_closed_unresolved=False, memos=m_p01),
            "R26 [P0-1] closure shadowing benign module global escaped return annotation check",
        )
        self.assertTrue(
            _endpoint_annotation_declares_html(ep_r26_p01_mixed, memos=m_p01),
            "R26 [P0-1] _STR_ANN_EVAL_FAILED skipped fallback on mixed HTML alias union",
        )
        self.assertTrue(
            _endpoint_annotation_declares_html(ep_r26_p01_undef, fail_closed_unresolved=True, memos=m_p01),
            "R26 [P0-1] _STR_ANN_EVAL_FAILED skipped fail_closed_unresolved fallback",
        )

        # [P0-2]: 2-hop / nested ForwardRef, str alias, and TypeAliasType wrapping ForwardRef must resolve.
        def ep_r26_p02_union() -> "_R26TwoHopUnion":
            return {"ok": True}

        def ep_r26_p02_str() -> "_R26StrAlias":
            return {"ok": True}

        def ep_r26_p02_tc(x: "_R26UndefTC" = None) -> "_R26TwoHopUnion":
            return {"ok": True}

        def ep_r26_p02_ta() -> "_R26TypeAliasForward":
            return {"ok": True}

        def ep_r26_p02_safe() -> "_R26SafeTwoHop":
            return {"ok": True}

        m_p02 = _CensusMemos()
        for label_p02, fn_p02 in (
            ("two_hop_union", ep_r26_p02_union),
            ("str_alias", ep_r26_p02_str),
            ("two_hop_with_tc_param", ep_r26_p02_tc),
            ("type_alias_forward", ep_r26_p02_ta),
        ):
            with self.subTest(p0_2_direct=label_p02):
                self.assertTrue(
                    _endpoint_annotation_declares_html(fn_p02, memos=m_p02),
                    f"R26 [P0-2] 2-hop alias ({label_p02}) escaped return annotation check",
                )
        self.assertFalse(
            _endpoint_annotation_declares_html(ep_r26_p02_safe, memos=m_p02),
            "R26 [P0-2] safe 2-hop model alias false-positived as HTML",
        )

        # [P1-3]: Inherited `@property def __class__` and custom `__getattribute__` must NOT poison `abc_memo`.
        decoy_cls = _R26SpoofClassChild(object)
        evil_cls = _R26SpoofClassChild(Iterator)
        decoy_ga = _R26SpoofGetAttr(object)
        evil_ga = _R26SpoofGetAttr(Iterator)
        m_p13 = _CensusMemos()
        self.assertNotIn(_OPAQUE_HOLDER_FORBIDDEN, list(_iter_referenced_objects(decoy_cls, fn_module=__name__, memos=m_p13)))
        self.assertIn(
            _OPAQUE_HOLDER_FORBIDDEN,
            list(_iter_referenced_objects(evil_cls, fn_module=__name__, memos=m_p13)),
            "R26 [P1-3] inherited @property __class__ poisoned abc_memo",
        )
        self.assertNotIn(_OPAQUE_HOLDER_FORBIDDEN, list(_iter_referenced_objects(decoy_ga, fn_module=__name__, memos=m_p13)))
        self.assertIn(
            _OPAQUE_HOLDER_FORBIDDEN,
            list(_iter_referenced_objects(evil_ga, fn_module=__name__, memos=m_p13)),
            "R26 [P1-3] custom __getattribute__ poisoned abc_memo",
        )

        def ep_r26_p13_prime(x=decoy_cls, y=decoy_ga):
            return {"ok": True}

        def ep_r26_p13_evil_cls(x=evil_cls):
            return {"ok": True}

        def ep_r26_p13_evil_ga(x=evil_ga):
            return {"ok": True}

        # [P1-4]: Cross-module ForwardRef inside Optional[...] / list[...] must NOT collide under "<first_party>".
        mod_a_name = "packages.spine._r26_p14_mod_a"
        mod_b_name = "packages.spine._r26_p14_mod_b"
        mod_a = types.ModuleType(mod_a_name)
        mod_b = types.ModuleType(mod_b_name)
        mod_a.__file__ = __file__
        mod_b.__file__ = __file__
        mod_a.__dict__["__builtins__"] = builtins
        mod_b.__dict__["__builtins__"] = builtins
        mod_a.TargetModel = _R22SafeModel  # type: ignore[attr-defined]
        mod_b.TargetModel = _R22BadModel  # type: ignore[attr-defined]
        shared_opt_ref = typing.Optional[typing.ForwardRef("TargetModel")]
        shared_list_ref = list[typing.ForwardRef("TargetModel")]

        def _r26_p14_opt_tmpl(payload: typing.Any = None):
            return payload.page if payload is not None and hasattr(payload, "page") else {"ok": True}

        def _r26_p14_list_tmpl(items: typing.Any = None):
            return items[0].page if items and hasattr(items[0], "page") else {"ok": True}

        ep_r26_p14_opt_a = types.FunctionType(_r26_p14_opt_tmpl.__code__, vars(mod_a), "ep_r26_p14_opt_a", (None,))
        ep_r26_p14_opt_b = types.FunctionType(_r26_p14_opt_tmpl.__code__, vars(mod_b), "ep_r26_p14_opt_b", (None,))
        ep_r26_p14_list_a = types.FunctionType(_r26_p14_list_tmpl.__code__, vars(mod_a), "ep_r26_p14_list_a", (None,))
        ep_r26_p14_list_b = types.FunctionType(_r26_p14_list_tmpl.__code__, vars(mod_b), "ep_r26_p14_list_b", (None,))

        ep_r26_p14_opt_a.__module__ = mod_a_name
        ep_r26_p14_opt_b.__module__ = mod_b_name
        ep_r26_p14_list_a.__module__ = mod_a_name
        ep_r26_p14_list_b.__module__ = mod_b_name
        ep_r26_p14_opt_a.__annotations__ = {"payload": shared_opt_ref}
        ep_r26_p14_opt_b.__annotations__ = {"payload": shared_opt_ref}
        ep_r26_p14_list_a.__annotations__ = {"items": shared_list_ref}
        ep_r26_p14_list_b.__annotations__ = {"items": shared_list_ref}

        # [P2-1]: `_eval_param_annotation` must fall through to `env` when `str_ann_eval_memo` caches `_STR_ANN_EVAL_FAILED`.
        def ep_r26_p21(x: "_R26EnvOnlyModel | None" = None):
            return {"ok": True}

        m_p21 = _CensusMemos()
        m_p21.str_ann_eval_memo[(id(ep_r26_p21.__globals__), "_R26EnvOnlyModel | None")] = _STR_ANN_EVAL_FAILED
        eval_p21 = _eval_param_annotation(
            "_R26EnvOnlyModel | None", ep_r26_p21, {"_R26EnvOnlyModel": _R22BadModel}, memos=m_p21,
        )
        self.assertEqual(
            eval_p21,
            _R22BadModel | None,
            f"R26 [P2-1] _eval_param_annotation returned raw str on cached _STR_ANN_EVAL_FAILED: {eval_p21!r}",
        )

        sys.modules[mod_a_name] = mod_a
        sys.modules[mod_b_name] = mod_b
        try:
            m_p14 = _CensusMemos()
            bm_p14: dict[tuple[object, ...], bool] = {}
            am_p14: dict[tuple[int, bool], bool] = {}
            st_p14: dict[int, tuple[bool, str | None]] = {}
            self.assertEqual(
                _audit_type_annotation(shared_opt_ref, ep_mod=mod_a_name, body_memo=bm_p14, ann_memo=am_p14, memos=m_p14, seen_types=st_p14),
                (False, None),
            )
            self.assertTrue(
                _audit_type_annotation(shared_opt_ref, ep_mod=mod_b_name, body_memo=bm_p14, ann_memo=am_p14, memos=m_p14, seen_types=st_p14)[0],
                "R26 [P1-4] Optional[ForwardRef] collided across first-party modules",
            )
            self.assertEqual(
                _audit_type_annotation(shared_list_ref, ep_mod=mod_a_name, body_memo=bm_p14, ann_memo=am_p14, memos=m_p14, seen_types=st_p14),
                (False, None),
            )
            self.assertTrue(
                _audit_type_annotation(shared_list_ref, ep_mod=mod_b_name, body_memo=bm_p14, ann_memo=am_p14, memos=m_p14, seen_types=st_p14)[0],
                "R26 [P1-4] list[ForwardRef] collided across first-party modules",
            )

            # Live HTTP 200 text/html verification for the P1-4 colliding route + full html_route_inventory batch.
            import warnings
            from fastapi import Body as _R26Body

            ep_r26_p14_live_b = types.FunctionType(
                _r26_p14_opt_tmpl.__code__, vars(mod_b), "ep_r26_p14_live_b", (_R26Body(None),),
            )
            ep_r26_p14_live_b.__module__ = mod_b_name
            ep_r26_p14_live_b.__annotations__ = {"payload": shared_opt_ref}
            live_mod_b_route = APIRoute("/api/_r26_p14_live_b", ep_r26_p14_live_b, methods=["POST"])
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                live_mod_b_route.dependant.body_params[0]._type_adapter.rebuild(
                    force=True, _types_namespace=vars(mod_b),
                )
            live_app = FastAPI()
            live_app.router.routes.append(live_mod_b_route)
            with TestClient(live_app) as client:
                live_resp = client.post("/api/_r26_p14_live_b", json={"page": "fictional"})
                self.assertEqual(live_resp.status_code, 200)
                self.assertIn("text/html", live_resp.headers.get("content-type", ""))

            r26_bad_routes: list[tuple[str, str, APIRoute]] = [
                ("p0_1:closure_after_prime", "GET", APIRoute("/api/_r26_p01_closure", ep_r26_p01_closure, methods=["GET"], response_model=None)),
                ("p0_1:mixed_tc_return", "GET", APIRoute("/api/_r26_p01_mixed", ep_r26_p01_mixed, methods=["GET"], response_model=None)),
                ("p0_2:two_hop_union", "GET", APIRoute("/api/_r26_p02_union", ep_r26_p02_union, methods=["GET"], response_model=None)),
                ("p0_2:str_alias", "GET", APIRoute("/api/_r26_p02_str", ep_r26_p02_str, methods=["GET"], response_model=None)),
                ("p0_2:two_hop_tc_param", "GET", APIRoute("/api/_r26_p02_tc", ep_r26_p02_tc, methods=["GET"], response_model=None)),
                ("p0_2:type_alias_forward", "GET", APIRoute("/api/_r26_p02_ta", ep_r26_p02_ta, methods=["GET"], response_model=None)),
                ("p1_3:inherited_class_prop", "GET", APIRoute("/api/_r26_p13_evil_cls", ep_r26_p13_evil_cls, methods=["GET"])),
                ("p1_3:custom_getattribute", "GET", APIRoute("/api/_r26_p13_evil_ga", ep_r26_p13_evil_ga, methods=["GET"])),
                ("p1_4:opt_forwardref_mod_b", "POST", APIRoute("/api/_r26_p14_opt_b", ep_r26_p14_opt_b, methods=["POST"])),
                ("p1_4:list_forwardref_mod_b", "POST", APIRoute("/api/_r26_p14_list_b", ep_r26_p14_list_b, methods=["POST"])),
            ]
            r26_prime_safe_routes: list[tuple[str, APIRoute]] = [
                ("GET", APIRoute("/api/_r26_p01_prime", ep_r26_p01_prime, methods=["GET"])),
                ("GET", APIRoute("/api/_r26_p02_safe", ep_r26_p02_safe, methods=["GET"], response_model=None)),
                ("GET", APIRoute("/api/_r26_p13_prime", ep_r26_p13_prime, methods=["GET"])),
                ("POST", APIRoute("/api/_r26_p14_opt_a", ep_r26_p14_opt_a, methods=["POST"])),
                ("POST", APIRoute("/api/_r26_p14_list_a", ep_r26_p14_list_a, methods=["POST"])),
            ]
            with _restored_routes(target_app):
                # Insert priming / clean routes BEFORE evil routes so memos are populated first.
                for _method, route_obj in r26_prime_safe_routes:
                    _insert_before_catchall(target_app, route_obj)
                for _label, _method, route_obj in r26_bad_routes:
                    _insert_before_catchall(target_app, route_obj)
                obs_r26, viol_r26 = html_route_inventory(target_app)

            for method, route_obj in r26_prime_safe_routes:
                with self.subTest(r26_safe=route_obj.path):
                    self.assertNotIn((method, route_obj.path), obs_r26)
                    self.assertFalse(
                        any(route_obj.path in v for v in viol_r26),
                        f"R26 safe priming route {route_obj.path} false-positived: {viol_r26}",
                    )
            for label, method, route_obj in r26_bad_routes:
                with self.subTest(r26_bad=label):
                    self.assertTrue(
                        (method, route_obj.path) in obs_r26 or any(route_obj.path in v for v in viol_r26),
                        f"R26 bypass ({label}) escaped census: obs={obs_r26} viol={viol_r26}",
                    )
        finally:
            sys.modules.pop(mod_a_name, None)
            sys.modules.pop(mod_b_name, None)

    def test_round27_browser_error_handler_key_binding_and_surface_pin(self):
        """Regression test for #1378 browser error handler object-identity and key-binding pin."""
        # 1. Spoofing `browser_http_error` / `browser_server_error` by module/qualname must be REFUSED.
        async def spoof_http_error(request, exc):
            return HTMLResponse("<main><h1>Spoofed HTTP error</h1></main>", status_code=404)

        async def spoof_server_error(request, exc):
            return HTMLResponse("<main><h1>Spoofed server error</h1></main>", status_code=500)

        spoof_http_error.__module__ = "packages.spine.api.app"
        spoof_http_error.__qualname__ = "browser_http_error"
        spoof_http_error.__name__ = "browser_http_error"
        spoof_server_error.__module__ = "packages.spine.api.app"
        spoof_server_error.__qualname__ = "browser_server_error"
        spoof_server_error.__name__ = "browser_server_error"

        with _restored_routes(api.app):
            api.app.exception_handlers[StarletteHTTPException] = spoof_http_error
            api.app.middleware_stack = None
            _, viol_spoof_http = html_route_inventory(api.app)
        self.assertTrue(
            any("forbidden exception handler" in v and "browser_http_error" in v for v in viol_spoof_http),
            f"R27 spoofed browser_http_error escaped census: {viol_spoof_http}",
        )

        with _restored_routes(api.app):
            api.app.exception_handlers[Exception] = spoof_server_error
            api.app.middleware_stack = None
            _, viol_spoof_srv = html_route_inventory(api.app)
        self.assertTrue(
            any("forbidden exception handler" in v and "browser_server_error" in v for v in viol_spoof_srv),
            f"R27 spoofed browser_server_error escaped census: {viol_spoof_srv}",
        )

        with _restored_routes(api.app):
            api.app.exception_handlers[StarletteHTTPException] = spoof_http_error
            api.app.exception_handlers[Exception] = spoof_server_error
            api.app.middleware_stack = api.app.build_middleware_stack()
            _, viol_spoof_mw = html_route_inventory(api.app)
        self.assertTrue(
            any("ServerErrorMiddleware handler" in v and "browser_server_error" in v for v in viol_spoof_mw),
            f"R27 spoofed ServerErrorMiddleware handler escaped census: {viol_spoof_mw}",
        )
        self.assertTrue(
            any("ExceptionMiddleware handler" in v and "browser_http_error" in v for v in viol_spoof_mw),
            f"R27 spoofed ExceptionMiddleware handler escaped census: {viol_spoof_mw}",
        )

        # 2. When #1378 browser error handlers exist on `api`, enforce strict key binding and live surface pin.
        browser_http_err = getattr(api, "browser_http_error", None)
        browser_srv_err = getattr(api, "browser_server_error", None)
        if browser_http_err is not None and browser_srv_err is not None:
            with _restored_routes(api.app):
                api.app.middleware_stack = api.app.build_middleware_stack()
                obs_built_mw, viol_built_mw = html_route_inventory(api.app)
            self.assertEqual(viol_built_mw, [], f"R27 baseline built middleware stack failed: {viol_built_mw}")
            self.assertEqual(obs_built_mw, ENROLLED_HTML_ROUTES)

            for bad_key in (418, Exception):
                with self.subTest(misbound="browser_http_error", key=bad_key):
                    with _restored_routes(api.app):
                        api.app.exception_handlers[bad_key] = browser_http_err
                        api.app.middleware_stack = api.app.build_middleware_stack()
                        _, viol = html_route_inventory(api.app)
                    self.assertTrue(
                        any("forbidden exception handler" in v and "browser_http_error" in v for v in viol),
                        f"R27 browser_http_error misbound on {bad_key!r} escaped census: {viol}",
                    )
                    if bad_key is Exception:
                        self.assertTrue(
                            any("ServerErrorMiddleware handler" in v and "browser_http_error" in v for v in viol),
                            f"R27 browser_http_error on ServerErrorMiddleware escaped census: {viol}",
                        )

            for bad_key in (StarletteHTTPException, 404):
                with self.subTest(misbound="browser_server_error", key=bad_key):
                    with _restored_routes(api.app):
                        api.app.exception_handlers[bad_key] = browser_srv_err
                        api.app.middleware_stack = api.app.build_middleware_stack()
                        _, viol = html_route_inventory(api.app)
                    self.assertTrue(
                        any("forbidden exception handler" in v and "browser_server_error" in v for v in viol),
                        f"R27 browser_server_error misbound on {bad_key!r} escaped census: {viol}",
                    )
                    self.assertTrue(
                        any("ExceptionMiddleware handler" in v and "browser_server_error" in v for v in viol),
                        f"R27 browser_server_error on ExceptionMiddleware escaped census: {viol}",
                    )

            with _restored_routes(api.app):
                api.app.router.routes[:] = _strip_console_routes(api.app.router.routes)
                api.app.middleware_stack = None
                with TestClient(api.app, base_url="http://example.edu") as client:
                    resp_html = client.get(
                        "/_fictional-nonexistent-census-page",
                        headers={"Accept": "text/html"},
                    )
                    self.assertEqual(resp_html.status_code, 404)
                    self.assertTrue(
                        is_html(resp_html.headers.get("content-type", "")),
                        f"expected HTML 404 error page, got {resp_html.headers.get('content-type')!r}",
                    )
                    self.assertRegex(
                        resp_html.text,
                        r"<html\b[^>]*\blang=[\"']?en\b",
                        f"expected <html lang=en> on 404 error page: {resp_html.text!r}",
                    )
                    for marker in ("<!doctype html>", "<title>", "<h1>", "tel:911"):
                        self.assertIn(marker, resp_html.text)

                    resp_api = client.get(
                        "/api/_fictional-nonexistent-census-page",
                        headers={"Accept": "text/html"},
                    )
                    self.assertEqual(resp_api.status_code, 404)
                    api_ct = resp_api.headers.get("content-type", "")
                    self.assertIn("application/json", api_ct)
                    self.assertFalse(is_html(api_ct), f"/api 404 unexpectedly returned HTML: {api_ct!r}")

    def test_round28_closure_shadowing_and_type_alias_hardening(self):
        """Regression tests for R28 [P1] closure-shadowing bypass (all 7 variants) and [P2] hardening."""
        target_app = _enrolled_census_app(api.app)

        # Build a real external (non-first-party) module so body recursion is disabled (`should_recurse=False`)
        # and ONLY `_endpoint_annotation_declares_html` can catch the 7 closure-shadowing HTML endpoints.
        ext_dir = pathlib.Path(tempfile.mkdtemp(prefix="spine-r28-ext-"))
        self.addCleanup(shutil.rmtree, ext_dir, True)
        ext_mod_name = "_fictional_ext_r28_closure"
        ext_src = (
            "import functools\n"
            "import typing\n"
            "from fastapi.responses import HTMLResponse\n"
            "\n"
            "Resp = int\n"
            "T = typing.TypeVar('T')\n"
            "\n"
            "def _make_v1_direct():\n"
            "    Resp = HTMLResponse\n"
            "    def fn() -> 'Resp':\n"
            "        return Resp('<main><h1>r28-v1-direct</h1></main>')\n"
            "    return fn\n"
            "\n"
            "def _make_v2_union_pipe():\n"
            "    Resp = HTMLResponse\n"
            "    def fn() -> 'Resp | int':\n"
            "        return Resp('<main><h1>r28-v2-pipe</h1></main>')\n"
            "    return fn\n"
            "\n"
            "def _make_v2_union_typing():\n"
            "    Resp = HTMLResponse\n"
            "    def fn() -> typing.Union['Resp', int]:\n"
            "        return Resp('<main><h1>r28-v2-typing</h1></main>')\n"
            "    return fn\n"
            "\n"
            "def _make_v3_annotated():\n"
            "    Resp = HTMLResponse\n"
            "    def fn() -> typing.Annotated['Resp', 'meta']:\n"
            "        return Resp('<main><h1>r28-v3-annotated</h1></main>')\n"
            "    return fn\n"
            "\n"
            "def _make_v4_builtin_dict():\n"
            "    dict = HTMLResponse\n"
            "    def fn() -> 'dict':\n"
            "        return dict('<main><h1>r28-v4-dict</h1></main>')\n"
            "    return fn\n"
            "\n"
            "def _make_v5_wraps():\n"
            "    Resp = HTMLResponse\n"
            "    def inner() -> 'Resp':\n"
            "        return Resp('<main><h1>r28-v5-wraps</h1></main>')\n"
            "    @functools.wraps(inner)\n"
            "    def outer(*args, **kwargs):\n"
            "        return inner(*args, **kwargs)\n"
            "    return outer\n"
            "\n"
            "_v6_box = []\n"
            "def v6_update_wrapper():\n"
            "    return _v6_box[0]()\n"
            "\n"
            "def _install_v6():\n"
            "    dict = HTMLResponse\n"
            "    def inner() -> 'dict':\n"
            "        return dict('<main><h1>r28-v6-update-wrapper</h1></main>')\n"
            "    _v6_box.append(inner)\n"
            "    functools.update_wrapper(v6_update_wrapper, inner)\n"
            "\n"
            "_install_v6()\n"
            "\n"
            "def _make_v7_callable_cls():\n"
            "    Resp = HTMLResponse\n"
            "    class Handler:\n"
            "        def __call__(self) -> 'Resp':\n"
            "            return Resp('<main><h1>r28-v7-callable</h1></main>')\n"
            "    return Handler()\n"
            "\n"
            "def _make_v7_generic_callable():\n"
            "    Resp = HTMLResponse\n"
            "    class GenericHandler(typing.Generic[T]):\n"
            "        def __call__(self) -> 'Resp | T':\n"
            "            return Resp('<main><h1>r28-v7-generic</h1></main>')\n"
            "    return GenericHandler[int]()\n"
            "\n"
            "def _make_v7_pep695_generic_callable():\n"
            "    Resp = HTMLResponse\n"
            "    class Pep695Handler[U]:\n"
            "        def __call__(self) -> 'Resp | U':\n"
            "            return Resp('<main><h1>r28-v7-pep695</h1></main>')\n"
            "    return Pep695Handler[int]()\n"
            "\n"
            "def v_safe() -> 'Resp':\n"
            "    return {'ok': True}\n"
            "\n"
            "v1_direct = _make_v1_direct()\n"
            "v2_union_pipe = _make_v2_union_pipe()\n"
            "v2_union_typing = _make_v2_union_typing()\n"
            "v3_annotated = _make_v3_annotated()\n"
            "v4_builtin_dict = _make_v4_builtin_dict()\n"
            "v5_wraps = _make_v5_wraps()\n"
            "v7_callable_cls = _make_v7_callable_cls()\n"
            "v7_generic_callable = _make_v7_generic_callable()\n"
            "v7_pep695_generic_callable = _make_v7_pep695_generic_callable()\n"
        )
        ext_path = ext_dir / f"{ext_mod_name}.py"
        ext_path.write_text(ext_src, encoding="utf-8")
        spec = importlib.util.spec_from_file_location(ext_mod_name, ext_path)
        assert spec is not None and spec.loader is not None
        ext_mod = importlib.util.module_from_spec(spec)
        sys.modules[ext_mod_name] = ext_mod
        try:
            spec.loader.exec_module(ext_mod)

            # Assert closures are genuinely captured (non-vacuous!).
            for cname in ("v1_direct", "v2_union_pipe", "v2_union_typing", "v3_annotated", "v4_builtin_dict"):
                self.assertIsNotNone(
                    getattr(ext_mod, cname).__closure__,
                    f"R28 {cname} must have a non-empty __closure__",
                )
            self.assertIsNone(ext_mod.v6_update_wrapper.__closure__)
            self.assertIsNotNone(ext_mod.v6_update_wrapper.__wrapped__.__closure__)
            self.assertIsNotNone(type(ext_mod.v7_callable_cls).__call__.__closure__)
            self.assertIsNotNone(type(ext_mod.v7_generic_callable).__call__.__closure__)
            self.assertIsNotNone(type(ext_mod.v7_pep695_generic_callable).__call__.__closure__)

            bad_callables: list[tuple[str, object]] = [
                ("v1_direct", ext_mod.v1_direct),
                ("v2_union_pipe", ext_mod.v2_union_pipe),
                ("v2_union_typing", ext_mod.v2_union_typing),
                ("v3_annotated", ext_mod.v3_annotated),
                ("v4_builtin_dict", ext_mod.v4_builtin_dict),
                ("v5_wraps", ext_mod.v5_wraps),
                ("v6_update_wrapper", ext_mod.v6_update_wrapper),
                ("v7_callable_cls", ext_mod.v7_callable_cls),
                ("v7_generic_callable", ext_mod.v7_generic_callable),
                ("v7_pep695_generic_callable", ext_mod.v7_pep695_generic_callable),
            ]

            # Direct return-annotation check (even with fail_closed_unresolved=False).
            # Also verify none of the external helpers is flagged as dynamic-exec (non-vacuous!).
            m_r28 = _CensusMemos()
            for label, ext_fn in bad_callables:
                with self.subTest(r28_direct_ann=label):
                    self.assertFalse(
                        _is_dynamic_exec_callable(ext_fn, memos=m_r28),
                        f"R28 external helper {label!r} unexpectedly flagged as dynamic-exec",
                    )
                    self.assertTrue(
                        _endpoint_annotation_declares_html(ext_fn, fail_closed_unresolved=False, memos=m_r28),
                        f"R28 [P1] closure variant {label!r} escaped _endpoint_annotation_declares_html",
                    )
            self.assertFalse(
                _endpoint_annotation_declares_html(ext_mod.v_safe, fail_closed_unresolved=True, memos=m_r28),
                "R28 safe control route false-positived as HTML",
            )

            # Sibling check: `_eval_param_annotation` must prefer closure over module globals and builtins.
            self.assertIs(
                _eval_param_annotation("Resp", ext_mod.v1_direct, {"Resp": int}, memos=m_r28),
                HTMLResponse,
                "R28 _eval_param_annotation let module global shadow closure freevar",
            )
            self.assertIs(
                _eval_param_annotation("dict", ext_mod.v4_builtin_dict, {}, memos=m_r28),
                HTMLResponse,
                "R28 _eval_param_annotation let builtin shadow closure freevar",
            )
            self.assertIs(
                _eval_param_annotation("dict", ext_mod.v6_update_wrapper, {}, memos=m_r28),
                HTMLResponse,
                "R28 _eval_param_annotation missed __wrapped__ closure freevar",
            )

            # Build first-party endpoints calling the external helpers via direct attribute calls
            # so AST call resolution maps to `ext_mod.<name>` and only annotation audit can catch them.
            def ep_v1():
                return ext_mod.v1_direct()

            def ep_v2_pipe():
                return ext_mod.v2_union_pipe()

            def ep_v2_typing():
                return ext_mod.v2_union_typing()

            def ep_v3():
                return ext_mod.v3_annotated()

            def ep_v4():
                return ext_mod.v4_builtin_dict()

            def ep_v5():
                return ext_mod.v5_wraps()

            def ep_v6():
                return ext_mod.v6_update_wrapper()

            def ep_v7_cls():
                return ext_mod.v7_callable_cls()

            def ep_v7_gen():
                return ext_mod.v7_generic_callable()

            def ep_v7_pep695():
                return ext_mod.v7_pep695_generic_callable()

            def ep_safe():
                return ext_mod.v_safe()

            r28_bad_routes: list[tuple[str, APIRoute]] = [
                ("v1_direct", APIRoute("/api/_r28_v1_direct", ep_v1, methods=["GET"], response_model=None)),
                ("v2_union_pipe", APIRoute("/api/_r28_v2_pipe", ep_v2_pipe, methods=["GET"], response_model=None)),
                ("v2_union_typing", APIRoute("/api/_r28_v2_typing", ep_v2_typing, methods=["GET"], response_model=None)),
                ("v3_annotated", APIRoute("/api/_r28_v3_annotated", ep_v3, methods=["GET"], response_model=None)),
                ("v4_builtin_dict", APIRoute("/api/_r28_v4_dict", ep_v4, methods=["GET"], response_model=None)),
                ("v5_wraps", APIRoute("/api/_r28_v5_wraps", ep_v5, methods=["GET"], response_model=None)),
                ("v6_update_wrapper", APIRoute("/api/_r28_v6_update_wrapper", ep_v6, methods=["GET"], response_model=None)),
                ("v7_callable_cls", APIRoute("/api/_r28_v7_callable", ep_v7_cls, methods=["GET"], response_model=None)),
                ("v7_generic_callable", APIRoute("/api/_r28_v7_generic", ep_v7_gen, methods=["GET"], response_model=None)),
                ("v7_pep695_generic", APIRoute("/api/_r28_v7_pep695", ep_v7_pep695, methods=["GET"], response_model=None)),
            ]
            r28_safe_route = APIRoute("/api/_r28_safe", ep_safe, methods=["GET"], response_model=None)

            # Live HTTP 200 text/html reproduction for ALL 7+ closure-shadowing variants!
            live_app = FastAPI(openapi_url=None)
            for _label, route_obj in r28_bad_routes:
                live_app.router.routes.append(route_obj)
            live_app.router.routes.append(r28_safe_route)
            with TestClient(live_app) as client:
                for label, route_obj in r28_bad_routes:
                    with self.subTest(r28_live_http=label):
                        resp = client.get(route_obj.path)
                        self.assertEqual(resp.status_code, 200, f"R28 live {label} status={resp.status_code}")
                        self.assertIn(
                            "text/html",
                            resp.headers.get("content-type", ""),
                            f"R28 live {label} did not serve text/html: {resp.headers!r}",
                        )
                safe_resp = client.get(r28_safe_route.path)
                self.assertEqual(safe_resp.status_code, 200)
                self.assertIn("application/json", safe_resp.headers.get("content-type", ""))

            # [P2](a): Lazy PEP 695 TypeAliasType referencing a TYPE_CHECKING-only / undefined name must fail closed cleanly.
            with self.assertRaises(NameError):
                _ = _R28BrokenTCTypeAlias.__value__
            self.assertTrue(_type_contains_html_response(_R28BrokenTCTypeAlias))
            self.assertTrue(_annotation_needs_eval(_R28BrokenTCTypeAlias))

            def ep_r28_broken_ta() -> "_R28BrokenTCTypeAlias":
                return {"ok": True}

            def ep_r28_broken_ta_param(x: "_R28BrokenTCTypeAlias" = None):
                return {"ok": True}

            self.assertTrue(
                _resolve_return_annotation_against_globals(_R28BrokenTCTypeAlias, ep_r28_broken_ta, fail_closed_unresolved=False)
            )
            self.assertTrue(
                _endpoint_annotation_declares_html(ep_r28_broken_ta, fail_closed_unresolved=False, memos=m_r28)
            )
            self.assertEqual(_unwrap_annotation_types(_R28BrokenTCTypeAlias, globals(), __name__), ())
            self.assertIn(
                ("obj", _OPAQUE_HOLDER_FORBIDDEN),
                list(_iter_annotation_items(_R28BrokenTCTypeAlias, env=globals(), memos=m_r28)),
            )
            ta_audit_html, ta_audit_err = _audit_type_annotation(
                _R28BrokenTCTypeAlias,
                ep_mod=__name__,
                body_memo={},
                ann_memo={},
                memos=m_r28,
                seen_types={},
            )
            self.assertTrue(
                ta_audit_html or ta_audit_err is not None,
                f"R28 [P2a] broken TypeAliasType did not fail closed in _audit_type_annotation: {(ta_audit_html, ta_audit_err)!r}",
            )
            self.assertEqual(
                _extract_param_types(ep_r28_broken_ta_param, globals(), __name__, memos=m_r28),
                {},
            )

            # [P2](b): Cyclic string aliases in `_resolve_return_annotation_against_globals` must terminate cleanly.
            def ep_r28_cyclic() -> "_R28CyclicA":
                return {"ok": True}

            self.assertFalse(
                _resolve_return_annotation_against_globals("_R28CyclicA", ep_r28_cyclic, fail_closed_unresolved=False)
            )
            self.assertFalse(
                _resolve_return_annotation_against_globals(_R28CyclicFR, ep_r28_cyclic, fail_closed_unresolved=False)
            )

            # Full `html_route_inventory` batch: all 7+ closure variants + broken TypeAliasType caught; safe control clean.
            r28_ta_route = APIRoute("/api/_r28_broken_ta", ep_r28_broken_ta, methods=["GET"], response_model=None)
            with _restored_routes(target_app):
                _insert_before_catchall(target_app, r28_safe_route)
                for _label, route_obj in r28_bad_routes:
                    _insert_before_catchall(target_app, route_obj)
                _insert_before_catchall(target_app, r28_ta_route)
                obs_r28, viol_r28 = html_route_inventory(target_app)

            self.assertNotIn(("GET", r28_safe_route.path), obs_r28)
            self.assertFalse(
                any(r28_safe_route.path in v for v in viol_r28),
                f"R28 safe route false-positived: {viol_r28}",
            )
            for label, route_obj in (*r28_bad_routes, ("p2a_broken_type_alias", r28_ta_route)):
                with self.subTest(r28_census=label):
                    self.assertTrue(
                        ("GET", route_obj.path) in obs_r28 or any(route_obj.path in v for v in viol_r28),
                        f"R28 bypass ({label}) escaped html_route_inventory: obs={obs_r28} viol={viol_r28}",
                    )
        finally:
            sys.modules.pop(ext_mod_name, None)

    def test_xml_xhtml_and_svg_content_type_and_namespace_detection(self):
        """Cure #454: XML/XHTML/SVG namespace detection, fail-closed malformed XML, and zero FP on pure XML/SVG/RSS."""
        xhtml_default = (
            '<?xml version="1.0" encoding="utf-8"?>'
            '<html xmlns="http://www.w3.org/1999/xhtml" lang="en">'
            '<head><title>Fictional ramp</title></head>'
            '<body><main><form><textarea name="details"></textarea></form></main></body></html>'
        )
        xhtml_prefixed = (
            '<?xml version="1.0"?>'
            '<x:html xmlns:x="http://www.w3.org/1999/xhtml">'
            '<x:body><x:form><x:button>Go</x:button></x:form></x:body></x:html>'
        )
        svg_nested_foreign_default = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="200" height="100">'
            '<g><switch><foreignObject width="200" height="100">'
            '<div xmlns="http://www.w3.org/1999/xhtml"><form><input name="note"/></form></div>'
            '</foreignObject></switch></g></svg>'
        )
        svg_nested_foreign_prefixed = (
            '<svg xmlns="http://www.w3.org/2000/svg" xmlns:h="http://www.w3.org/1999/xhtml">'
            '<defs><g><foreignObject><h:section><h:button>Send</h:button></h:section></foreignObject></g></defs></svg>'
        )
        xhtml_bom_comment_pi = (
            '\ufeff<?xml version="1.0"?><!-- fictional comment --><?campus-note ok?>'
            '<html xmlns="http://www.w3.org/1999/xhtml"><body><p>Page</p></body></html>'
        )
        xhtml_utf16le_bytes = '<html xmlns="http://www.w3.org/1999/xhtml"><body/></html>'.encode("utf-16le")
        xhtml_utf16_bom_bytes = '<?xml version="1.0"?><html xmlns="http://www.w3.org/1999/xhtml"><body/></html>'.encode(
            "utf-16"
        )
        malformed_xml = '<?xml version="1.0"?><feed><unclosed></feed>'
        malformed_svg = '<svg xmlns="http://www.w3.org/2000/svg"><circle r=5/></svg>'
        xslt_xml = '<?xml version="1.0"?><?xml-stylesheet type="text/xsl" href="/x.xsl"?><data/>'
        dtd_entity_xml = (
            '<!DOCTYPE doc [<!ENTITY page \'<html xmlns="http://www.w3.org/1999/xhtml"><body/></html>\'>]>'
            '<doc>&page;</doc>'
        )
        dtd_attlist_xml = (
            '<!DOCTYPE html [<!ATTLIST html xmlns CDATA #FIXED "http://www.w3.org/1999/xhtml">]>'
            '<html><body/></html>'
        )
        dtd_xhtml_doctype = (
            '<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.0 Strict//EN" '
            '"http://www.w3.org/TR/xhtml1/DTD/xhtml1-strict.dtd"><html><body/></html>'
        )

        pure_xml = (
            '\ufeff<?xml version="1.0" encoding="utf-8"?>'
            '<!-- mentions http://www.w3.org/1999/xhtml in comment -->'
            '<?campus-feed v="1"?>'
            '<feed xmlns="http://www.w3.org/2005/Atom">'
            '<title>Fictional campus feed</title>'
            '<summary><![CDATA[<html xmlns="http://www.w3.org/1999/xhtml"><form/></html>]]></summary>'
            '<link>http://www.w3.org/1999/xhtml</link>'
            '</feed>'
        )
        pure_svg = (
            '<?xml version="1.0"?>'
            '<!DOCTYPE svg PUBLIC "-//W3C//DTD SVG 1.1//EN" "http://www.w3.org/Graphics/SVG/1.1/DTD/svg11.dtd">'
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16">'
            '<!-- pure icon --><circle cx="8" cy="8" r="6"/></svg>'
        )
        pure_rss = (
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<rss version="2.0"><channel><title>Fictional Alerts</title></channel></rss>'
        )
        pure_xml_utf8_bom_bytes = b'\xef\xbb\xbf<?xml version="1.0"?><status xmlns="urn:example:status">ok</status>'

        # 1. Direct `is_html(media_type, body)` and `_is_xml_media` unit assertions.
        for mt, body in (
            ("application/xml", xhtml_default),
            ("APPLICATION/XML; CHARSET=UTF-8", xhtml_default),
            ("text/xml", xhtml_prefixed),
            ("Text/Xml; Charset=\"UTF-8\"", xhtml_prefixed),
            ("image/svg+xml", svg_nested_foreign_default),
            ("Image/SVG+XML; charset=utf-8", svg_nested_foreign_prefixed),
            ("application/vnd.foo+xml", xhtml_bom_comment_pi),
            ("Application/Vnd.Foo+Xml; charset=utf-8", xhtml_prefixed),
            ("application/xml; charset=utf-16le", xhtml_utf16le_bytes),
            ("application/xml", xhtml_utf16_bom_bytes),
            ("application/xml", malformed_xml),
            ("image/svg+xml", malformed_svg),
            ("application/xml", ""),
            ("application/xml", b""),
            ("application/xml", "plain text not xml"),
            ("application/xml", b"\xff\xfe\x00"),
            ("application/xml; charset=utf-8; charset=latin-1", pure_xml),
            ("application/xml; charset=", pure_xml),
            ("application/xml; charset=\"unterminated", pure_xml),
            ("application/xml; charset=utf-7", pure_xml),
            ("application/xml", xslt_xml),
            ("application/xml", dtd_entity_xml),
            ("application/xml", dtd_attlist_xml),
            ("application/xml", dtd_xhtml_doctype),
            ("application/xhtml+xml", pure_xml),
            ("APPLICATION/XHTML+XML; charset=utf-8", pure_svg),
        ):
            with self.subTest(xml_html_positive=(mt, type(body).__name__)):
                self.assertTrue(is_html(mt, body), f"expected HTML/unsafe for media_type={mt!r}")

        for mt, body in (
            ("application/xml", pure_xml),
            ("APPLICATION/XML; CHARSET=UTF-8", pure_xml),
            ("text/xml; charset=\"UTF-8\"", pure_xml),
            ("image/svg+xml", pure_svg),
            ("IMAGE/SVG+XML; CHARSET=UTF-8", pure_svg),
            ("application/rss+xml; charset=utf-8", pure_rss),
            ("application/vnd.foo+xml", pure_xml_utf8_bom_bytes),
            ("application/json", xhtml_default),
            ("text/plain", xhtml_default),
            ("application/octet-stream", xhtml_default),
        ):
            with self.subTest(xml_html_negative=(mt, type(body).__name__)):
                self.assertFalse(is_html(mt, body), f"false positive for media_type={mt!r}")

        # Without a static body, XML media types must fail closed in `_is_unsafe_or_empty_media` and OpenAPI checks.
        for xml_mt in (
            "application/xml",
            "text/xml",
            "image/svg+xml",
            "application/rss+xml",
            "application/vnd.foo+xml",
            "APPLICATION/XML; CHARSET=UTF-8",
        ):
            self.assertTrue(_is_xml_media(xml_mt), xml_mt)
            self.assertTrue(_is_unsafe_or_empty_media(xml_mt), xml_mt)
            self.assertTrue(_content_has_html_or_broad({xml_mt: {}}), xml_mt)

        # 2. Full route-census end-to-end tests: bad XML/XHTML/SVG routes caught; pure XML/SVG/RSS/JSON stay clean.
        def ep_xml_default():
            return Response(xhtml_default, media_type="application/xml")

        def ep_text_xml_prefixed():
            return Response(xhtml_prefixed, media_type="text/xml; charset=utf-8")

        def ep_svg_nested_default():
            return Response(svg_nested_foreign_default, media_type="image/svg+xml")

        def ep_svg_nested_prefixed():
            return Response(svg_nested_foreign_prefixed, media_type="IMAGE/SVG+XML; CHARSET=UTF-8")

        def ep_custom_vnd_bom():
            return Response(xhtml_bom_comment_pi, media_type="application/vnd.foo+xml; charset=utf-8")

        def ep_malformed_xml():
            return Response(malformed_xml, media_type="APPLICATION/XML; CHARSET=UTF-8")

        def ep_malformed_svg():
            return Response(malformed_svg, media_type="image/svg+xml")

        def ep_dynamic_xml(name: str = "campus"):
            return Response(f"<feed><title>{name}</title></feed>", media_type="application/xml")

        def ep_xslt_xml():
            return Response(xslt_xml, media_type="application/xml")

        def ep_dtd_entity():
            return Response(dtd_entity_xml, media_type="application/xml")

        def ep_header_override_xml():
            return Response(
                xhtml_default,
                media_type="application/octet-stream",
                headers={"Content-Type": "application/xml"},
            )

        cached_bad_xml = Response(xhtml_prefixed, media_type="application/xml")

        def ep_cached_bad_xml():
            return cached_bad_xml

        def ep_streaming_svg():
            return StreamingResponse(iter([pure_svg.encode("utf-8")]), media_type="image/svg+xml")

        def ep_xhtml_mt_with_pure_xml():
            return Response(pure_xml, media_type="application/xhtml+xml")

        def ep_global_mutated_xml():
            global _XML_MUTABLE_GLOBAL_BODY
            _XML_MUTABLE_GLOBAL_BODY = xhtml_default
            return Response(_XML_MUTABLE_GLOBAL_BODY, media_type="application/xml")

        def ep_openapi_xml():
            return {"ok": True}

        bad_xml_routes: list[tuple[str, APIRoute]] = [
            ("xml_default_xhtml", APIRoute("/api/_xml454_default", ep_xml_default, methods=["GET"])),
            ("text_xml_prefixed", APIRoute("/api/_xml454_text_prefixed", ep_text_xml_prefixed, methods=["GET"])),
            ("svg_nested_default", APIRoute("/api/_xml454_svg_default", ep_svg_nested_default, methods=["GET"])),
            ("svg_nested_prefixed", APIRoute("/api/_xml454_svg_prefixed", ep_svg_nested_prefixed, methods=["GET"])),
            ("custom_vnd_bom", APIRoute("/api/_xml454_vnd_bom", ep_custom_vnd_bom, methods=["GET"])),
            ("malformed_xml", APIRoute("/api/_xml454_malformed_xml", ep_malformed_xml, methods=["GET"])),
            ("malformed_svg", APIRoute("/api/_xml454_malformed_svg", ep_malformed_svg, methods=["GET"])),
            ("dynamic_xml", APIRoute("/api/_xml454_dynamic_xml", ep_dynamic_xml, methods=["GET"])),
            ("xslt_xml", APIRoute("/api/_xml454_xslt", ep_xslt_xml, methods=["GET"])),
            ("dtd_entity", APIRoute("/api/_xml454_dtd", ep_dtd_entity, methods=["GET"])),
            ("header_override_xml", APIRoute("/api/_xml454_hdr_override", ep_header_override_xml, methods=["GET"])),
            ("cached_bad_xml", APIRoute("/api/_xml454_cached_bad", ep_cached_bad_xml, methods=["GET"])),
            ("streaming_svg", APIRoute("/api/_xml454_stream_svg", ep_streaming_svg, methods=["GET"])),
            ("xhtml_mt_pure_xml", APIRoute("/api/_xml454_xhtml_mt", ep_xhtml_mt_with_pure_xml, methods=["GET"])),
            ("global_mutated_xml", APIRoute("/api/_xml454_global_mut", ep_global_mutated_xml, methods=["GET"])),
            (
                "openapi_xml",
                APIRoute(
                    "/api/_xml454_openapi",
                    ep_openapi_xml,
                    methods=["GET"],
                    responses={200: {"content": {"application/xml": {}}}},
                ),
            ),
        ]

        # Safe non-XHTML XML/SVG/RSS/JSON routes: zero false positives.
        def ep_safe_xml():
            return Response(pure_xml, media_type="application/xml; charset=utf-8")

        def ep_text_xml_pure_refused():
            return Response(pure_xml, media_type="text/xml; charset=utf-8")

        bad_xml_routes.append(("text_xml_pure_refused", APIRoute("/api/_xml454_text_xml_pure", ep_text_xml_pure_refused, methods=["GET"])))

        def ep_safe_svg():
            return Response(pure_svg, media_type="image/svg+xml")

        def ep_safe_svg_upper():
            return Response(pure_svg, media_type="IMAGE/SVG+XML; CHARSET=UTF-8")

        def ep_safe_rss():
            return Response(pure_rss, media_type="application/rss+xml")

        def ep_safe_custom_vnd_bytes():
            return Response(pure_xml_utf8_bom_bytes, media_type="application/vnd.foo+xml")

        cached_safe_xml = Response(pure_xml, media_type="application/xml")
        self.assertFalse(_runtime_instance_implies_html(cached_safe_xml))
        self.assertTrue(_runtime_instance_implies_html(cached_bad_xml))
        self.assertTrue(_runtime_instance_implies_html(Response(malformed_xml, media_type="application/xml")))
        self.assertTrue(_runtime_instance_implies_html(Response(pure_xml, media_type="application/xhtml+xml")))

        def ep_safe_xml_with_headers():
            return Response(
                pure_xml,
                media_type="application/xml",
                headers={"X-Campus": "ok", "Content-Type": "application/xml; charset=utf-8"},
            )

        def ep_safe_json():
            return {"status": "ok", "sample": xhtml_default}

        safe_xml_routes: list[tuple[str, APIRoute]] = [
            ("safe_xml", APIRoute("/api/_xml454_safe_xml", ep_safe_xml, methods=["GET"])),
            ("safe_svg", APIRoute("/api/_xml454_safe_svg", ep_safe_svg, methods=["GET"])),
            ("safe_svg_upper", APIRoute("/api/_xml454_safe_svg_upper", ep_safe_svg_upper, methods=["GET"])),
            ("safe_rss", APIRoute("/api/_xml454_safe_rss", ep_safe_rss, methods=["GET"])),
            ("safe_vnd_bytes", APIRoute("/api/_xml454_safe_vnd_bytes", ep_safe_custom_vnd_bytes, methods=["GET"])),
            ("safe_xml_headers", APIRoute("/api/_xml454_safe_xml_headers", ep_safe_xml_with_headers, methods=["GET"])),
            ("safe_json", APIRoute("/api/_xml454_safe_json", ep_safe_json, methods=["GET"])),
        ]

        # Live HTTP check proving the routes serve the expected media types and bodies.
        live_app = FastAPI(openapi_url=None)
        for _label, route_obj in (*bad_xml_routes, *safe_xml_routes):
            live_app.router.routes.append(route_obj)
        with TestClient(live_app, base_url="http://example.edu") as client:
            for label, route_obj in (
                ("xml_default_xhtml", bad_xml_routes[0][1]),
                ("svg_nested_prefixed", bad_xml_routes[3][1]),
                ("safe_svg", safe_xml_routes[1][1]),
                ("safe_rss", safe_xml_routes[3][1]),
            ):
                resp = client.get(route_obj.path)
                self.assertEqual(resp.status_code, 200, label)

        # Full `html_route_inventory` check against the live app.
        with _restored_routes(api.app):
            for _label, route_obj in (*bad_xml_routes, *safe_xml_routes):
                _insert_before_catchall(api.app, route_obj)
            obs, viol = html_route_inventory(api.app)

        for label, route_obj in bad_xml_routes:
            with self.subTest(xml454_bad=label):
                self.assertTrue(
                    ("GET", route_obj.path) in obs or any(route_obj.path in v for v in viol),
                    f"XML/XHTML case {label} escaped html_route_inventory: obs={obs} viol={viol}",
                )
        for label, route_obj in safe_xml_routes:
            with self.subTest(xml454_safe=label):
                self.assertNotIn(("GET", route_obj.path), obs, f"safe XML/SVG/RSS route false-positived: {label}")
                self.assertFalse(
                    any(route_obj.path in v for v in viol),
                    f"safe XML/SVG/RSS route produced violation ({label}): {viol}",
                )

        # 3. Built `/assets` StaticFiles scan: pure `.svg` stays clean; XHTML-in-`.svg` / malformed `.xml` fail closed.
        with tempfile.TemporaryDirectory(prefix="spine-census-xml-assets-") as td_str:
            td_dist = pathlib.Path(td_str)
            (td_dist / "assets").mkdir()
            (td_dist / "assets" / "fictional.js").write_text("// ok\n", encoding="utf-8")
            (td_dist / "index.html").write_text(FIXTURE_SPA_INDEX, encoding="utf-8")
            mounted_app = FastAPI(openapi_url=None)
            mounted_app.router.routes.extend(campus_routes())
            api.mount_console(mounted_app, td_dist)

            safe_icon = td_dist / "assets" / "fictional-icon.svg"
            bad_svg = td_dist / "assets" / "fictional-form.svg"
            bad_xml = td_dist / "assets" / "fictional-broken.xml"

            safe_icon.write_text(pure_svg, encoding="utf-8")
            obs_ok, viol_ok = html_route_inventory(mounted_app)
            self.assertEqual(obs_ok, ENROLLED_HTML_ROUTES)
            self.assertEqual(viol_ok, [], f"pure .svg asset false-positived: {viol_ok}")

            bad_svg.write_text(svg_nested_foreign_default, encoding="utf-8")
            _obs_b1, viol_b1 = html_route_inventory(mounted_app)
            self.assertTrue(
                any("fictional-form.svg" in v for v in viol_b1),
                f"XHTML-in-SVG asset escaped /assets scan: {viol_b1}",
            )
            bad_svg.unlink()

            bad_xml.write_text(malformed_xml, encoding="utf-8")
            _obs_b2, viol_b2 = html_route_inventory(mounted_app)
            self.assertTrue(
                any("fictional-broken.xml" in v for v in viol_b2),
                f"malformed .xml asset escaped /assets scan: {viol_b2}",
            )

    def test_xml_attack_round2_p0_p1_p2_cures(self):
        """Cure all #454 attacker findings (3 P0, 2 P1, 2 P2) with zero false positives on pure SVG/Atom/RSS/MathML."""
        xhtml_doc = (
            '<?xml version="1.0"?><html xmlns="http://www.w3.org/1999/xhtml">'
            '<body><form><textarea name="d"></textarea></form></body></html>'
        )
        pure_svg_icon = (
            '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 16 16">'
            '<circle cx="8" cy="8" r="6"/></svg>'
        )
        pure_atom = (
            '<?xml version="1.0" encoding="utf-8"?>'
            '<feed xmlns="http://www.w3.org/2005/Atom">'
            '<title>Fictional Campus</title>'
            '<link href="https://example.edu/feed"/>'
            '</feed>'
        )
        pure_mathml = '<math xmlns="http://www.w3.org/1998/Math/MathML"><mi>x</mi></math>'

        # Finding 1 [P0]: Interactive/scripted SVG, MathML, XLink, and event-handler/URI-scheme payloads.
        interactive_payloads: list[tuple[str, str, str]] = [
            ("svg_script", "image/svg+xml", '<svg xmlns="http://www.w3.org/2000/svg"><script>1</script></svg>'),
            ("svg_script_href", "image/svg+xml", '<svg xmlns="http://www.w3.org/2000/svg"><script href="/x.js"/></svg>'),
            ("svg_onload", "image/svg+xml", '<svg xmlns="http://www.w3.org/2000/svg" onload="1"/>'),
            ("svg_animate_onbegin", "image/svg+xml", '<svg xmlns="http://www.w3.org/2000/svg"><animate onbegin="1"/></svg>'),
            ("svg_anchor_href", "image/svg+xml", '<svg xmlns="http://www.w3.org/2000/svg"><a href="/report"><text>Go</text></a></svg>'),
            (
                "svg_xlink_href",
                "image/svg+xml",
                '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">'
                '<a xlink:href="/report"><text>Go</text></a></svg>',
            ),
            (
                "svg_foreign_script",
                "image/svg+xml",
                '<svg xmlns="http://www.w3.org/2000/svg"><foreignObject><script>1</script></foreignObject></svg>',
            ),
            (
                "svg_use_data",
                "image/svg+xml",
                '<svg xmlns="http://www.w3.org/2000/svg"><use href="data:image/svg+xml,%3Csvg/%3E"/></svg>',
            ),
            (
                "mathml_href",
                "application/mathml+xml",
                '<math xmlns="http://www.w3.org/1998/Math/MathML"><mrow href="/report"><mi>Go</mi></mrow></math>',
            ),
            (
                "xlink_generic",
                "application/xml",
                '<doc xmlns:xlink="http://www.w3.org/1999/xlink" xlink:type="simple" xlink:href="/report">Go</doc>',
            ),
            (
                "js_scheme_ws",
                "application/xml",
                '<doc link=" \tJavaScript:alert(1)">Go</doc>',
            ),
            # Finding 6 [P2]: Unallowlisted external DTD must fail closed.
            (
                "external_dtd",
                "application/xml",
                '<!DOCTYPE doc SYSTEM "http://example.edu/x.dtd"><doc/>',
            ),
        ]

        for label, mt, body in interactive_payloads:
            with self.subTest(interactive_is_html=label):
                self.assertTrue(is_html(mt, body), f"{label} was not flagged by is_html")

        for label, mt, body in (
            ("pure_svg_icon", "image/svg+xml", pure_svg_icon),
            ("pure_atom", "application/atom+xml", pure_atom),
            ("pure_mathml", "application/mathml+xml", pure_mathml),
        ):
            with self.subTest(pure_is_html=label):
                self.assertFalse(is_html(mt, body), f"{label} false-positived in is_html")

        # Build route endpoints for every interactive/DTD payload (using static inline literals/closures).
        bad_routes: list[tuple[str, APIRoute]] = []

        def _make_static_xml_route(body_val: str, mt_val: str):
            def _ep():
                return Response(body_val, media_type=mt_val)

            return _ep

        for label, mt, body in interactive_payloads:
            bad_routes.append((f"p0_1:{label}", APIRoute(f"/api/_r454_{label}", _make_static_xml_route(body, mt), methods=["GET"])))

        # Finding 2 [P0]: `_headers_ast_implies_html` with `mutated_globals` across dict, list, key, dict(kw), HTTPException.
        def ep_hdr_mut_dict_val():
            global _XML_G_CT
            _XML_G_CT = "application/xml"
            return Response(xhtml_doc, media_type="application/octet-stream", headers={"Content-Type": _XML_G_CT})

        def ep_hdr_mut_list_val():
            global _XML_G_CT_LIST
            _XML_G_CT_LIST = "text/html"
            return Response(xhtml_doc, media_type="application/octet-stream", headers=[("Content-Type", _XML_G_CT_LIST)])

        def ep_hdr_mut_dict_key():
            global _XML_G_KEY
            _XML_G_KEY = "Content-Type"
            return Response(xhtml_doc, media_type="application/octet-stream", headers={_XML_G_KEY: "application/xml"})

        def ep_hdr_mut_dict_kw():
            global _XML_G_CT_KW
            _XML_G_CT_KW = "text/html"
            return Response(xhtml_doc, media_type="application/octet-stream", headers=dict(content_type=_XML_G_CT_KW))

        def ep_hdr_mut_http_exc():
            global _XML_G_CT_HTTPEXC
            _XML_G_CT_HTTPEXC = "text/html"
            raise HTTPException(status_code=400, detail="bad", headers={"Content-Type": _XML_G_CT_HTTPEXC})

        # Finding 3 [P0]: Nested `nonlocal` mutation of local XML body & `media_type`, plus nested `global`.
        def ep_nonlocal_body():
            doc = _XML_IMMUTABLE_PURE
            def flip():
                nonlocal doc
                doc = xhtml_doc
            flip()
            return Response(doc, media_type="application/xml")

        def ep_nonlocal_mt():
            mt = "application/json"
            def flip():
                nonlocal mt
                mt = "text/html"
            flip()
            return Response("<h1>nonlocal-mt</h1>", media_type=mt)

        def ep_nested_global_body():
            def flip():
                global _XML_NESTED_GLOBAL_BODY
                _XML_NESTED_GLOBAL_BODY = xhtml_doc
            flip()
            return Response(_XML_NESTED_GLOBAL_BODY, media_type="application/xml")

        # Finding 4 [P1]: Cross-route module-global mutation (Route A mutates via `global`; Route B reads without `global`).
        def ep_cross_route_mutator():
            global _XML_SHARED_BODY, _XML_SHARED_MT
            _XML_SHARED_BODY = xhtml_doc
            _XML_SHARED_MT = "text/html"
            return {"ok": True}

        def ep_cross_route_reader_body():
            return Response(_XML_SHARED_BODY, media_type="application/xml")

        def ep_cross_route_reader_mt():
            return Response("<h1>shared-mt</h1>", media_type=_XML_SHARED_MT)

        # Finding 5 [P1]: Conditional reassignment of local XML body must terminate cleanly (no infinite loop!) and fail closed.
        def ep_cond_local(flag: bool = False):
            doc = _XML_IMMUTABLE_PURE
            if flag:
                doc = xhtml_doc
            return Response(doc, media_type="application/xml")

        bad_routes.extend([
            ("p0_2:hdr_dict_val", APIRoute("/api/_r454_hdr_dict_val", ep_hdr_mut_dict_val, methods=["GET"])),
            ("p0_2:hdr_list_val", APIRoute("/api/_r454_hdr_list_val", ep_hdr_mut_list_val, methods=["GET"])),
            ("p0_2:hdr_dict_key", APIRoute("/api/_r454_hdr_dict_key", ep_hdr_mut_dict_key, methods=["GET"])),
            ("p0_2:hdr_dict_kw", APIRoute("/api/_r454_hdr_dict_kw", ep_hdr_mut_dict_kw, methods=["GET"])),
            ("p0_2:hdr_http_exc", APIRoute("/api/_r454_hdr_http_exc", ep_hdr_mut_http_exc, methods=["GET"])),
            ("p0_3:nonlocal_body", APIRoute("/api/_r454_nonlocal_body", ep_nonlocal_body, methods=["GET"])),
            ("p0_3:nonlocal_mt", APIRoute("/api/_r454_nonlocal_mt", ep_nonlocal_mt, methods=["GET"])),
            ("p0_3:nested_global", APIRoute("/api/_r454_nested_global", ep_nested_global_body, methods=["GET"])),
            ("p1_4:cross_route_body", APIRoute("/api/_r454_cross_body", ep_cross_route_reader_body, methods=["GET"])),
            ("p1_4:cross_route_mt", APIRoute("/api/_r454_cross_mt", ep_cross_route_reader_mt, methods=["GET"])),
            ("p1_5:cond_local", APIRoute("/api/_r454_cond_local", ep_cond_local, methods=["GET"])),
        ])

        # Safe controls (truly immutable module-level XML constant, pure SVG icon, pure Atom feed, pure MathML).
        def ep_safe_immutable_global():
            return Response(_XML_IMMUTABLE_PURE, media_type="application/xml")

        def ep_safe_pure_svg():
            return Response(pure_svg_icon, media_type="image/svg+xml")

        def ep_safe_pure_atom():
            return Response(pure_atom, media_type="application/atom+xml")

        def ep_safe_pure_mathml():
            return Response(pure_mathml, media_type="application/mathml+xml")

        safe_routes: list[tuple[str, APIRoute]] = [
            ("safe_immutable_global", APIRoute("/api/_r454_safe_immut", ep_safe_immutable_global, methods=["GET"])),
            ("safe_pure_svg", APIRoute("/api/_r454_safe_svg_icon", ep_safe_pure_svg, methods=["GET"])),
            ("safe_pure_atom", APIRoute("/api/_r454_safe_atom", ep_safe_pure_atom, methods=["GET"])),
            ("safe_pure_mathml", APIRoute("/api/_r454_safe_mathml", ep_safe_pure_mathml, methods=["GET"])),
        ]

        # Ensure `ep_cross_route_mutator` is referenced (keeping the cross-route mutator live in the module).
        self.assertTrue(callable(ep_cross_route_mutator))

        with _restored_routes(api.app):
            for _label, route_obj in (*bad_routes, *safe_routes):
                _insert_before_catchall(api.app, route_obj)
            obs, viol = html_route_inventory(api.app)

        for label, route_obj in bad_routes:
            with self.subTest(r454_bad=label):
                self.assertTrue(
                    ("GET", route_obj.path) in obs or any(route_obj.path in v for v in viol),
                    f"Attack finding {label} escaped html_route_inventory: obs={obs} viol={viol}",
                )
        for label, route_obj in safe_routes:
            with self.subTest(r454_safe=label):
                self.assertNotIn(("GET", route_obj.path), obs, f"safe XML/SVG/Atom/MathML route false-positived: {label}")
                self.assertFalse(
                    any(route_obj.path in v for v in viol),
                    f"safe XML/SVG/Atom/MathML route produced violation ({label}): {viol}",
                )

        # Finding 1 & Finding 6 [P0/P2]: `/assets` StaticFiles scan on interactive SVGs + `.mml` MathML files.
        with tempfile.TemporaryDirectory(prefix="spine-census-r454-assets-") as td_str:
            td_dist = pathlib.Path(td_str)
            (td_dist / "assets").mkdir()
            (td_dist / "assets" / "fictional.js").write_text("// ok\n", encoding="utf-8")
            (td_dist / "index.html").write_text(FIXTURE_SPA_INDEX, encoding="utf-8")
            mounted_app = FastAPI(openapi_url=None)
            mounted_app.router.routes.extend(campus_routes())
            api.mount_console(mounted_app, td_dist)

            # Pure SVG + pure MathML `.mml` pass cleanly.
            (td_dist / "assets" / "pure-icon.svg").write_text(pure_svg_icon, encoding="utf-8")
            (td_dist / "assets" / "pure.mml").write_text(pure_mathml, encoding="utf-8")
            obs_ok, viol_ok = html_route_inventory(mounted_app)
            self.assertEqual(obs_ok, ENROLLED_HTML_ROUTES)
            self.assertEqual(viol_ok, [], f"pure .svg/.mml assets false-positived: {viol_ok}")

            bad_assets = (
                ("script.svg", '<svg xmlns="http://www.w3.org/2000/svg"><script>1</script></svg>'),
                ("onload.svg", '<svg xmlns="http://www.w3.org/2000/svg" onload="1"/>'),
                ("link.svg", '<svg xmlns="http://www.w3.org/2000/svg"><a href="/report"><text>Go</text></a></svg>'),
                (
                    "xlink.svg",
                    '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">'
                    '<a xlink:href="/report"><text>Go</text></a></svg>',
                ),
                (
                    "foreign.svg",
                    '<svg xmlns="http://www.w3.org/2000/svg"><foreignObject><script>1</script></foreignObject></svg>',
                ),
                ("xhtml.mml", xhtml_doc),
                (
                    "link.mml",
                    '<math xmlns="http://www.w3.org/1998/Math/MathML"><mrow href="/report"><mi>Go</mi></mrow></math>',
                ),
            )
            for fname, content in bad_assets:
                fpath = td_dist / "assets" / fname
                fpath.write_text(content, encoding="utf-8")
                try:
                    _obs_a, viol_a = html_route_inventory(mounted_app)
                    with self.subTest(r454_asset=fname):
                        self.assertTrue(
                            any(fname in v for v in viol_a),
                            f"unsafe /assets/{fname} escaped StaticFiles scan: {viol_a}",
                        )
                finally:
                    fpath.unlink(missing_ok=True)

        # R2 [P1] #2: Same-file cross-route in-place container mutation (`G[k] = v` and `G.update(...)`).
        def ep_cross_hdr_mut_sub():
            _XML_CROSS_HDRS_SUB["Content-Type"] = "application/xml"
            return {"ok": True}

        def ep_cross_hdr_reader_sub():
            return Response(xhtml_doc, media_type="application/json", headers=_XML_CROSS_HDRS_SUB)

        def ep_cross_hdr_mut_upd():
            _XML_CROSS_HDRS_UPD.update({"Content-Type": "text/html"})
            return {"ok": True}

        def ep_cross_hdr_reader_upd():
            return Response(xhtml_doc, media_type="application/json", headers=_XML_CROSS_HDRS_UPD)

        def ep_safe_immut_hdrs():
            return Response('{"ok": true}', media_type="application/json", headers=_XML_IMMUTABLE_SAFE_HDRS)

        self.assertTrue(callable(ep_cross_hdr_mut_sub) and callable(ep_cross_hdr_mut_upd))
        r2_sub_route = APIRoute("/api/_r454_r2_hdr_sub", ep_cross_hdr_reader_sub, methods=["GET"])
        r2_upd_route = APIRoute("/api/_r454_r2_hdr_upd", ep_cross_hdr_reader_upd, methods=["GET"])
        r2_safe_hdr_route = APIRoute("/api/_r454_r2_hdr_safe", ep_safe_immut_hdrs, methods=["GET"])

        with _restored_routes(api.app):
            for route_obj in (r2_sub_route, r2_upd_route, r2_safe_hdr_route):
                _insert_before_catchall(api.app, route_obj)
            obs_r2c, viol_r2c = html_route_inventory(api.app)

        for label, route_obj in (("hdr_subscript_mut", r2_sub_route), ("hdr_update_mut", r2_upd_route)):
            with self.subTest(r454_r2_container=label):
                self.assertTrue(
                    ("GET", route_obj.path) in obs_r2c or any(route_obj.path in v for v in viol_r2c),
                    f"Same-file container mutation {label} escaped: obs={obs_r2c} viol={viol_r2c}",
                )
        self.assertNotIn(("GET", r2_safe_hdr_route.path), obs_r2c)
        self.assertFalse(any(r2_safe_hdr_route.path in v for v in viol_r2c), viol_r2c)

        # R2 [P1] #1: Cross-file `module.ATTR = ...` mutation (`mb.py` mutates `ma._CROSS_XML = ma.XHTML`).
        with tempfile.TemporaryDirectory(prefix="spine-census-r454-xmod-") as td_xmod:
            xdir = pathlib.Path(td_xmod)
            uid = uuid.uuid4().hex[:8]
            ma_name = f"_r454_ma_{uid}"
            mb_name = f"_r454_mb_{uid}"
            ma_path = xdir / f"{ma_name}.py"
            mb_path = xdir / f"{mb_name}.py"
            ma_path.write_text(
                "from fastapi.responses import Response\n"
                "XHTML = '<html xmlns=\"http://www.w3.org/1999/xhtml\"><body><form/></body></html>'\n"
                "_CROSS_XML = '<?xml version=\"1.0\"?><feed/>'\n"
                "def route_b():\n"
                "    return Response(_CROSS_XML, media_type='application/xml')\n",
                encoding="utf-8",
            )
            mb_path.write_text(
                f"import {ma_name} as ma\n"
                "def route_a():\n"
                "    ma._CROSS_XML = ma.XHTML\n"
                "    return {'ok': True}\n",
                encoding="utf-8",
            )
            spec_a = importlib.util.spec_from_file_location(ma_name, ma_path)
            assert spec_a is not None and spec_a.loader is not None
            mod_a = importlib.util.module_from_spec(spec_a)
            sys.modules[ma_name] = mod_a
            try:
                spec_a.loader.exec_module(mod_a)
                spec_b = importlib.util.spec_from_file_location(mb_name, mb_path)
                assert spec_b is not None and spec_b.loader is not None
                mod_b = importlib.util.module_from_spec(spec_b)
                sys.modules[mb_name] = mod_b
                try:
                    spec_b.loader.exec_module(mod_b)
                    route_a_obj = APIRoute("/api/_r454_r2_xmod_mut", mod_b.route_a, methods=["GET"])
                    route_b_obj = APIRoute("/api/_r454_r2_xmod_read", mod_a.route_b, methods=["GET"])
                    with _restored_routes(api.app):
                        _insert_before_catchall(api.app, route_a_obj)
                        _insert_before_catchall(api.app, route_b_obj)
                        obs_xm, viol_xm = html_route_inventory(api.app)
                    self.assertTrue(
                        ("GET", route_a_obj.path) in obs_xm or any(route_a_obj.path in v for v in viol_xm),
                        f"Cross-file module attribute mutation escaped: obs={obs_xm} viol={viol_xm}",
                    )
                finally:
                    sys.modules.pop(mb_name, None)
            finally:
                sys.modules.pop(ma_name, None)

    def test_xml_sidekick_r1_all_14_bypasses(self):
        """Regression tests for all 14 Side-Kick Round-1 bypass probes (D1a..D7) with live TestClient checks."""
        xhtml_doc = (
            '<?xml version="1.0"?><html xmlns="http://www.w3.org/1999/xhtml">'
            '<body><form><textarea name="d"></textarea></form></body></html>'
        )
        pure_xml = _XML_IMMUTABLE_PURE

        # D1a / D1b / D1c: Parameter-shadowed single assignment (`text/xml`, `application/xml`, `text/html`).
        def ep_d1a(doc: str = xhtml_doc):
            if not doc:
                doc = pure_xml
            return Response(doc, media_type="text/xml")

        def ep_d1b(doc: str = xhtml_doc):
            if not doc:
                doc = pure_xml
            return Response(doc, media_type="application/xml")

        def ep_d1c(mt: str = "text/html"):
            if not mt:
                mt = "application/json"
            return Response(xhtml_doc, media_type=mt)

        # D2: Sibling closure `nonlocal` mutation (`POST` flips `doc_cell`; `GET` serves `Response(doc_cell, ...)`).
        def _make_d2_pair():
            doc_cell = pure_xml

            def ep_d2_flip():
                nonlocal doc_cell
                doc_cell = xhtml_doc
                return {"flipped": True}

            def ep_d2_read_text_xml():
                return Response(doc_cell, media_type="text/xml")

            def ep_d2_read_app_xml():
                return Response(doc_cell, media_type="application/xml")

            return ep_d2_flip, ep_d2_read_text_xml, ep_d2_read_app_xml

        ep_d2_flip, ep_d2_read_text_xml, ep_d2_read_app_xml = _make_d2_pair()

        # D3a: Same-handler `for` / `with` / comprehension attribute target mutation (`r.body` / `r.media_type`).
        def ep_d3a_for():
            r = Response(pure_xml, media_type="text/xml")
            for r.body in (xhtml_doc.encode("utf-8"),):
                pass
            return r

        def ep_d3a_comp():
            r = Response(pure_xml, media_type="text/xml")
            _ = [None for r.body in (xhtml_doc.encode("utf-8"),)]
            return r

        def ep_d3a_with():
            r = Response(pure_xml, media_type="text/xml")
            with contextlib.nullcontext(xhtml_doc.encode("utf-8")) as r.body:
                pass
            return r

        # D4a: Same-file aliased mutable dict headers.
        def ep_d4a_mut():
            h = _XML_R3_ALIASED_HDRS
            h["Content-Type"] = "application/xml"
            return {"ok": True}

        def ep_d4a_read():
            return Response(xhtml_doc, media_type="application/octet-stream", headers=_XML_R3_ALIASED_HDRS)

        # D5a / D5b / D5c / D5d: Hardened XML interactive/HTML surface blocking.
        d5_payloads: list[tuple[str, str, str]] = [
            (
                "d5a_xslt",
                "text/xml",
                '<xsl:stylesheet xmlns:xsl="http://www.w3.org/1999/XSL/Transform" version="1.0"/>',
            ),
            (
                "d5a_xul",
                "application/xml",
                '<window xmlns="http://www.mozilla.org/keymaster/gatekeeper/there.is.only.xul"><button label="Go"/></window>',
            ),
            (
                "d5a_xbl",
                "application/xml",
                '<bindings xmlns="http://www.mozilla.org/xbl"><binding id="b"/></bindings>',
            ),
            (
                "d5a_xml_events",
                "application/xml",
                '<doc xmlns:ev="http://www.w3.org/2001/xml-events" ev:event="load"/>',
            ),
            (
                "d5b_svg_style",
                "image/svg+xml",
                '<svg xmlns="http://www.w3.org/2000/svg"><style>@import url(/fictional.css);</style></svg>',
            ),
            (
                "d5b_svg_animatecolor",
                "image/svg+xml",
                '<svg xmlns="http://www.w3.org/2000/svg"><animateColor attributeName="fill"/></svg>',
            ),
            (
                "d5b_svg_discard",
                "image/svg+xml",
                '<svg xmlns="http://www.w3.org/2000/svg"><discard begin="0s"/></svg>',
            ),
            (
                "d5b_svg_video",
                "image/svg+xml",
                '<svg xmlns="http://www.w3.org/2000/svg"><video src="/fictional.mp4"/></svg>',
            ),
            (
                "d5b_svg_audio",
                "image/svg+xml",
                '<svg xmlns="http://www.w3.org/2000/svg"><audio src="/fictional.mp3"/></svg>',
            ),
            (
                "d5b_svg_canvas",
                "image/svg+xml",
                '<svg xmlns="http://www.w3.org/2000/svg"><canvas/></svg>',
            ),
            (
                "d5b_svg_portal",
                "image/svg+xml",
                '<svg xmlns="http://www.w3.org/2000/svg"><portal src="/ask"/></svg>',
            ),
            (
                "d5c_mathml_maction",
                "application/mathml+xml",
                '<math xmlns="http://www.w3.org/1998/Math/MathML"><maction actiontype="toggle"><mi>a</mi><mi>b</mi></maction></math>',
            ),
            (
                "d5d_attr_tabindex",
                "image/svg+xml",
                '<svg xmlns="http://www.w3.org/2000/svg"><rect width="10" height="10" tabindex="0"/></svg>',
            ),
            (
                "d5d_attr_autofocus",
                "image/svg+xml",
                '<svg xmlns="http://www.w3.org/2000/svg"><rect width="10" height="10" autofocus="autofocus"/></svg>',
            ),
            (
                "d5d_attr_contenteditable",
                "application/xml",
                '<doc contenteditable="true">edit</doc>',
            ),
            (
                "d5d_attr_role",
                "image/svg+xml",
                '<svg xmlns="http://www.w3.org/2000/svg"><rect width="10" height="10" role="button"/></svg>',
            ),
        ]

        def _make_d5_ep(body_val: str, mt_val: str):
            def _ep():
                return Response(body_val, media_type=mt_val)

            return _ep

        # D6: `_resolve_const_str` mutated global hiding `getattr(r, _XML_R3_ATTR)["Content-Type"] = "application/xml"`.
        def ep_d6_flip_attr():
            global _XML_R3_ATTR
            _XML_R3_ATTR = "headers"
            return {"ok": True}

        def ep_d6_getattr():
            r = Response(xhtml_doc, media_type="application/octet-stream")
            target_obj = getattr(r, _XML_R3_ATTR)
            if isinstance(target_obj, MutableHeaders):
                target_obj["Content-Type"] = "application/xml"
            return r

        # Verify live HTTP responses serve the expected payloads (before mutating globals, restore afterward).
        live_app = FastAPI(openapi_url=None)
        live_app.router.routes.extend([
            APIRoute("/api/_r3_d1a", ep_d1a, methods=["GET"]),
            APIRoute("/api/_r3_d1b", ep_d1b, methods=["GET"]),
            APIRoute("/api/_r3_d1c", ep_d1c, methods=["GET"]),
            APIRoute("/api/_r3_d2_flip", ep_d2_flip, methods=["POST"]),
            APIRoute("/api/_r3_d2_text", ep_d2_read_text_xml, methods=["GET"]),
            APIRoute("/api/_r3_d3a_for", ep_d3a_for, methods=["GET"]),
            APIRoute("/api/_r3_d4a_mut", ep_d4a_mut, methods=["POST"]),
            APIRoute("/api/_r3_d4a_read", ep_d4a_read, methods=["GET"]),
            APIRoute("/api/_r3_d6_flip", ep_d6_flip_attr, methods=["POST"]),
            APIRoute("/api/_r3_d6_get", ep_d6_getattr, methods=["GET"]),
        ])
        saved_hdrs = dict(_XML_R3_ALIASED_HDRS)
        saved_attr = _XML_R3_ATTR
        try:
            with TestClient(live_app, base_url="http://example.edu") as client:
                r1a = client.get("/api/_r3_d1a")
                self.assertEqual(r1a.status_code, 200)
                self.assertIn("text/xml", r1a.headers["content-type"])
                self.assertIn("http://www.w3.org/1999/xhtml", r1a.text)

                r1b = client.get("/api/_r3_d1b")
                self.assertEqual(r1b.status_code, 200)
                self.assertIn("application/xml", r1b.headers["content-type"])
                self.assertIn("http://www.w3.org/1999/xhtml", r1b.text)

                r1c = client.get("/api/_r3_d1c")
                self.assertEqual(r1c.status_code, 200)
                self.assertIn("text/html", r1c.headers["content-type"])

                self.assertEqual(client.post("/api/_r3_d2_flip").status_code, 200)
                r2 = client.get("/api/_r3_d2_text")
                self.assertEqual(r2.status_code, 200)
                self.assertIn("http://www.w3.org/1999/xhtml", r2.text)

                r3a = client.get("/api/_r3_d3a_for")
                self.assertEqual(r3a.status_code, 200)
                self.assertIn("http://www.w3.org/1999/xhtml", r3a.text)

                self.assertEqual(client.post("/api/_r3_d4a_mut").status_code, 200)
                r4a = client.get("/api/_r3_d4a_read")
                self.assertEqual(r4a.status_code, 200)
                self.assertIn("application/xml", r4a.headers["content-type"])

                self.assertEqual(client.post("/api/_r3_d6_flip").status_code, 200)
                r6 = client.get("/api/_r3_d6_get")
                self.assertEqual(r6.status_code, 200)
                self.assertIn("application/xml", r6.headers["content-type"])
        finally:
            _XML_R3_ALIASED_HDRS.clear()
            _XML_R3_ALIASED_HDRS.update(saved_hdrs)
            globals()["_XML_R3_ATTR"] = saved_attr

        # Recreate a fresh D2 closure pair whose cell starts as `pure_xml` (unflipped!) for static census testing.
        ep_d2_flip_fresh, ep_d2_read_text_fresh, ep_d2_read_app_fresh = _make_d2_pair()
        self.assertTrue(callable(ep_d2_flip_fresh) and callable(ep_d4a_mut) and callable(ep_d6_flip_attr))

        bad_routes: list[tuple[str, APIRoute]] = [
            ("D1a_param_text_xml", APIRoute("/api/_r3_c_d1a", ep_d1a, methods=["GET"])),
            ("D1b_param_app_xml", APIRoute("/api/_r3_c_d1b", ep_d1b, methods=["GET"])),
            ("D1c_param_text_html", APIRoute("/api/_r3_c_d1c", ep_d1c, methods=["GET"])),
            ("D2_sibling_nonlocal_text_xml", APIRoute("/api/_r3_c_d2_text", ep_d2_read_text_fresh, methods=["GET"])),
            ("D2_sibling_nonlocal_app_xml", APIRoute("/api/_r3_c_d2_app", ep_d2_read_app_fresh, methods=["GET"])),
            ("D3a_for_r_body", APIRoute("/api/_r3_c_d3a_for", ep_d3a_for, methods=["GET"])),
            ("D3a_comp_r_body", APIRoute("/api/_r3_c_d3a_comp", ep_d3a_comp, methods=["GET"])),
            ("D3a_with_r_body", APIRoute("/api/_r3_c_d3a_with", ep_d3a_with, methods=["GET"])),
            ("D4a_aliased_dict_hdrs", APIRoute("/api/_r3_c_d4a", ep_d4a_read, methods=["GET"])),
            ("D6_mutated_getattr_str", APIRoute("/api/_r3_c_d6", ep_d6_getattr, methods=["GET"])),
        ]
        for label, mt, body in d5_payloads:
            bad_routes.append((label, APIRoute(f"/api/_r3_c_{label}", _make_d5_ep(body, mt), methods=["GET"])))

        # Zero-FP controls: immutable tuple headers + pure SVG/MathML/Atom.
        def ep_safe_tuple_hdrs():
            return Response('{"ok": true}', media_type="application/json", headers=_XML_IMMUTABLE_TUPLE_HDRS)

        safe_routes = [
            ("safe_tuple_hdrs", APIRoute("/api/_r3_c_safe_tuple_hdrs", ep_safe_tuple_hdrs, methods=["GET"])),
        ]

        with _restored_routes(api.app):
            for _label, route_obj in (*bad_routes, *safe_routes):
                _insert_before_catchall(api.app, route_obj)
            obs, viol = html_route_inventory(api.app)

        for label, route_obj in bad_routes:
            with self.subTest(sidekick_r1=label):
                self.assertTrue(
                    ("GET", route_obj.path) in obs or any(route_obj.path in v for v in viol),
                    f"Side-Kick R1 probe {label} escaped html_route_inventory: obs={obs} viol={viol}",
                )
        for label, route_obj in safe_routes:
            with self.subTest(sidekick_r1_safe=label):
                self.assertNotIn(("GET", route_obj.path), obs)
                self.assertFalse(any(route_obj.path in v for v in viol), viol)

        # D3b & D4b: Cross-file `for ma._CROSS_XML in ...` + cross-file imported shared mutable dict headers.
        with tempfile.TemporaryDirectory(prefix="spine-census-r3-xmod-") as td_xmod:
            xdir = pathlib.Path(td_xmod)
            uid = uuid.uuid4().hex[:8]
            ma_name = f"_r3_ma_{uid}"
            mb_name = f"_r3_mb_{uid}"
            (xdir / f"{ma_name}.py").write_text(
                "from fastapi.responses import Response\n"
                "XHTML = '<html xmlns=\"http://www.w3.org/1999/xhtml\"><body><form/></body></html>'\n"
                "_CROSS_XML = '<?xml version=\"1.0\"?><feed/>'\n"
                "SHARED_HDRS = {'X-Safe': '1'}\n"
                "def read_xml():\n"
                "    return Response(_CROSS_XML, media_type='application/xml')\n"
                "def read_hdrs():\n"
                "    return Response(XHTML, media_type='application/octet-stream', headers=SHARED_HDRS)\n",
                encoding="utf-8",
            )
            (xdir / f"{mb_name}.py").write_text(
                f"import {ma_name} as ma\n"
                f"from {ma_name} import SHARED_HDRS\n"
                "def flip_for():\n"
                "    for ma._CROSS_XML in (ma.XHTML,):\n"
                "        pass\n"
                "    return {'ok': True}\n"
                "def flip_hdrs():\n"
                "    SHARED_HDRS['Content-Type'] = 'application/xml'\n"
                "    return {'ok': True}\n",
                encoding="utf-8",
            )
            spec_a = importlib.util.spec_from_file_location(ma_name, xdir / f"{ma_name}.py")
            assert spec_a is not None and spec_a.loader is not None
            mod_a = importlib.util.module_from_spec(spec_a)
            sys.modules[ma_name] = mod_a
            try:
                spec_a.loader.exec_module(mod_a)
                spec_b = importlib.util.spec_from_file_location(mb_name, xdir / f"{mb_name}.py")
                assert spec_b is not None and spec_b.loader is not None
                mod_b = importlib.util.module_from_spec(spec_b)
                sys.modules[mb_name] = mod_b
                try:
                    spec_b.loader.exec_module(mod_b)
                    r_d3b = APIRoute("/api/_r3_c_d3b_for", mod_b.flip_for, methods=["GET"])
                    r_d4b = APIRoute("/api/_r3_c_d4b_read", mod_a.read_hdrs, methods=["GET"])
                    with _restored_routes(api.app):
                        _insert_before_catchall(api.app, r_d3b)
                        _insert_before_catchall(api.app, r_d4b)
                        obs_x, viol_x = html_route_inventory(api.app)
                    with self.subTest(sidekick_r1="D3b_cross_file_for_attr"):
                        self.assertTrue(
                            ("GET", r_d3b.path) in obs_x or any(r_d3b.path in v for v in viol_x),
                            f"D3b cross-file `for ma._CROSS_XML` escaped: obs={obs_x} viol={viol_x}",
                        )
                    with self.subTest(sidekick_r1="D4b_cross_file_shared_dict_hdrs"):
                        self.assertTrue(
                            ("GET", r_d4b.path) in obs_x or any(r_d4b.path in v for v in viol_x),
                            f"D4b cross-file shared dict headers escaped: obs={obs_x} viol={viol_x}",
                        )
                finally:
                    sys.modules.pop(mb_name, None)
            finally:
                sys.modules.pop(ma_name, None)

        # D5 (`/assets/*.xsl`, `*.xul`, `*.mathml`) & D7 (`/assets` symlinked subdirectory escape).
        with tempfile.TemporaryDirectory(prefix="spine-census-r3-assets-") as td_str:
            td_root = pathlib.Path(td_str)
            td_dist = td_root / "dist"
            (td_dist / "assets").mkdir(parents=True)
            (td_dist / "assets" / "fictional.js").write_text("// ok\n", encoding="utf-8")
            (td_dist / "index.html").write_text(FIXTURE_SPA_INDEX, encoding="utf-8")

            mounted_app = FastAPI(openapi_url=None)
            mounted_app.router.routes.extend(campus_routes())
            api.mount_console(mounted_app, td_dist)

            for fname, content in (
                ("transform.xsl", d5_payloads[0][2]),
                ("panel.xul", d5_payloads[1][2]),
                ("styled.svg", d5_payloads[4][2]),
                ("maction.mathml", d5_payloads[11][2]),
                ("focusable.svg", d5_payloads[12][2]),
            ):
                fp = td_dist / "assets" / fname
                fp.write_text(content, encoding="utf-8")
                try:
                    _oa, va = html_route_inventory(mounted_app)
                    with self.subTest(sidekick_r1_asset=fname):
                        self.assertTrue(any(fname in v for v in va), f"/assets/{fname} escaped: {va}")
                finally:
                    fp.unlink(missing_ok=True)

            # D7a: `StaticFiles(..., follow_symlink=True)` paired with `console_spa` must still be refused.
            outside_dir = td_root / "outside"
            outside_dir.mkdir()
            (outside_dir / "hidden.html").write_text("<html><body><form/></body></html>", encoding="utf-8")
            (td_dist / "assets" / "ext_link").symlink_to(outside_dir, target_is_directory=True)
            sym_app = FastAPI(openapi_url=None)
            sym_app.router.routes.extend(campus_routes())
            api.mount_console(sym_app, td_dist)
            for r_sym in sym_app.router.routes:
                if type(r_sym) is Mount and r_sym.name == ASSETS_MOUNT_NAME:
                    r_sym.app.follow_symlink = True
            _osym, vsym = html_route_inventory(sym_app)
            with self.subTest(sidekick_r1="D7_follow_symlink_mount"):
                self.assertTrue(
                    any("forbidden Mount" in v for v in vsym),
                    f"D7 follow_symlink=True mount escaped: {vsym}",
                )

            # D7b: Symlinked subdir under default `follow_symlink=False` containing hidden HTML outside `assets/`
            # (proving `os.walk(..., followlinks=True)` catches what `Path.rglob("*")` skips).
            _oi, vi = html_route_inventory(mounted_app)
            with self.subTest(sidekick_r1="D7_symlink_subdir_scan"):
                self.assertTrue(any("ext_link/hidden.html" in v for v in vi), f"D7 symlinked subdir escaped: {vi}")
            (td_dist / "assets" / "ext_link").unlink()

    def test_xml_local_attacker_r2_3_p0_bypasses(self):
        """Regression tests for the 3 Local Attacker R2 P0 bypasses (MappingProxyType, own-scope import rebind, compound/nested local header mutation)."""
        xhtml_doc = (
            '<?xml version="1.0"?><html xmlns="http://www.w3.org/1999/xhtml">'
            '<body><form><textarea name="d"></textarea></form></body></html>'
        )
        pure_xml = _XML_IMMUTABLE_PURE

        # P0-1: MappingProxyType is a live view over a mutable backing dict -> must fail closed under `allow_mutable=False`.
        def ep_proxy_hdrs():
            return Response(xhtml_doc, media_type="application/octet-stream", headers=_XML_R4_PROXY_HDRS)

        # P0-3: Local header container mutated via compound alias RHS (`or`, `IfExp`, `[h]`) or nested closure.
        def ep_alias_or():
            h = {"X-Ok": "1"}
            a = h or {}
            a["Content-Type"] = "text/html"
            return Response(xhtml_doc, media_type="application/octet-stream", headers=h)

        def ep_alias_ifexp():
            h = {"X-Ok": "1"}
            a = h if True else {}
            a["Content-Type"] = "application/xml"
            return Response(xhtml_doc, media_type="application/octet-stream", headers=h)

        def ep_alias_list_box():
            h = {"X-Ok": "1"}
            box = [h]
            box[0]["Content-Type"] = "text/html"
            return Response(xhtml_doc, media_type="application/octet-stream", headers=h)

        def ep_nested_sub_mut():
            h = {"X-Ok": "1"}
            def inner():
                h["Content-Type"] = "text/html"
            inner()
            return Response(xhtml_doc, media_type="application/octet-stream", headers=h)

        def ep_nested_upd_mut():
            h = {"X-Ok": "1"}
            def inner():
                h.update({"Content-Type": "application/xml"})
            inner()
            return Response(xhtml_doc, media_type="application/octet-stream", headers=h)

        # Safe control: truly immutable tuple of (str, str) pairs stays clean.
        def ep_safe_tuple():
            return Response('{"ok": true}', media_type="application/json", headers=_XML_IMMUTABLE_TUPLE_HDRS)

        bad_routes: list[tuple[str, APIRoute]] = [
            ("p0_1_mapping_proxy", APIRoute("/api/_r4_proxy_hdrs", ep_proxy_hdrs, methods=["GET"])),
            ("p0_3_alias_or", APIRoute("/api/_r4_alias_or", ep_alias_or, methods=["GET"])),
            ("p0_3_alias_ifexp", APIRoute("/api/_r4_alias_ifexp", ep_alias_ifexp, methods=["GET"])),
            ("p0_3_alias_box", APIRoute("/api/_r4_alias_box", ep_alias_list_box, methods=["GET"])),
            ("p0_3_nested_sub", APIRoute("/api/_r4_nested_sub", ep_nested_sub_mut, methods=["GET"])),
            ("p0_3_nested_upd", APIRoute("/api/_r4_nested_upd", ep_nested_upd_mut, methods=["GET"])),
        ]
        safe_route = APIRoute("/api/_r4_safe_tuple", ep_safe_tuple, methods=["GET"])

        with _restored_routes(api.app):
            for _label, route_obj in (*bad_routes, ("safe_tuple", safe_route)):
                _insert_before_catchall(api.app, route_obj)
            obs, viol = html_route_inventory(api.app)

        for label, route_obj in bad_routes:
            with self.subTest(local_r2=label):
                self.assertTrue(
                    ("GET", route_obj.path) in obs or any(route_obj.path in v for v in viol),
                    f"Local Attacker R2 P0 probe {label} escaped: obs={obs} viol={viol}",
                )
        self.assertNotIn(("GET", safe_route.path), obs)
        self.assertFalse(any(safe_route.path in v for v in viol), viol)

        # P0-2: Own-scope `from ... import ... as doc` / `as mt` rebinding on `text/xml`, `application/xml`, `media_type`.
        with tempfile.TemporaryDirectory(prefix="spine-census-r4-imp-") as td_imp:
            idir = pathlib.Path(td_imp)
            uid = uuid.uuid4().hex[:8]
            m_src_name = f"_r4_src_{uid}"
            m_ep_name = f"_r4_ep_{uid}"
            (idir / f"{m_src_name}.py").write_text(
                "XHTML = '<?xml version=\"1.0\"?><html xmlns=\"http://www.w3.org/1999/xhtml\"><body><form/></body></html>'\n"
                "HTML_MT = 'text/html'\n",
                encoding="utf-8",
            )
            (idir / f"{m_ep_name}.py").write_text(
                "from fastapi.responses import Response\n"
                f"PURE_XML = {pure_xml!r}\n"
                "def ep_rebind_text_xml():\n"
                "    doc = PURE_XML\n"
                "    if True:\n"
                f"        from {m_src_name} import XHTML as doc\n"
                "    return Response(doc, media_type='text/xml')\n"
                "def ep_rebind_app_xml():\n"
                "    doc = PURE_XML\n"
                "    if True:\n"
                f"        from {m_src_name} import XHTML as doc\n"
                "    return Response(doc, media_type='application/xml')\n"
                "def ep_rebind_mt():\n"
                "    mt = 'application/json'\n"
                "    if True:\n"
                f"        from {m_src_name} import HTML_MT as mt\n"
                "    return Response('<h1>rebind</h1>', media_type=mt)\n"
                "def ep_safe_single_import():\n"
                "    from fastapi.responses import JSONResponse as JR\n"
                "    return JR({'ok': True})\n",
                encoding="utf-8",
            )
            spec_s = importlib.util.spec_from_file_location(m_src_name, idir / f"{m_src_name}.py")
            assert spec_s is not None and spec_s.loader is not None
            mod_s = importlib.util.module_from_spec(spec_s)
            sys.modules[m_src_name] = mod_s
            try:
                spec_s.loader.exec_module(mod_s)
                spec_e = importlib.util.spec_from_file_location(m_ep_name, idir / f"{m_ep_name}.py")
                assert spec_e is not None and spec_e.loader is not None
                mod_e = importlib.util.module_from_spec(spec_e)
                sys.modules[m_ep_name] = mod_e
                try:
                    spec_e.loader.exec_module(mod_e)
                    imp_bad = [
                        ("p0_2_rebind_text_xml", APIRoute("/api/_r4_imp_text_xml", mod_e.ep_rebind_text_xml, methods=["GET"])),
                        ("p0_2_rebind_app_xml", APIRoute("/api/_r4_imp_app_xml", mod_e.ep_rebind_app_xml, methods=["GET"])),
                        ("p0_2_rebind_mt", APIRoute("/api/_r4_imp_mt", mod_e.ep_rebind_mt, methods=["GET"])),
                    ]
                    imp_safe = APIRoute("/api/_r4_imp_safe", mod_e.ep_safe_single_import, methods=["GET"])
                    with _restored_routes(api.app):
                        for _lbl, r_obj in (*imp_bad, ("safe", imp_safe)):
                            _insert_before_catchall(api.app, r_obj)
                        obs_i, viol_i = html_route_inventory(api.app)
                    for lbl, r_obj in imp_bad:
                        with self.subTest(local_r2=lbl):
                            self.assertTrue(
                                ("GET", r_obj.path) in obs_i or any(r_obj.path in v for v in viol_i),
                                f"Own-scope import rebinding {lbl} escaped: obs={obs_i} viol={viol_i}",
                            )
                    self.assertNotIn(("GET", imp_safe.path), obs_i)
                    self.assertFalse(any(imp_safe.path in v for v in viol_i), viol_i)
                finally:
                    sys.modules.pop(m_ep_name, None)
            finally:
                sys.modules.pop(m_src_name, None)

    def test_xml_sidekick_r2_4_p0_cures(self):
        """Fail-first witnesses for all 4 Side-Kick Round-2 [P0] structural cures."""
        xhtml_doc = (
            '<?xml version="1.0"?><html xmlns="http://www.w3.org/1999/xhtml">'
            '<body><form><textarea name="d"></textarea></form></body></html>'
        )
        pure_xml = _XML_IMMUTABLE_PURE
        pure_svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><circle cx="5" cy="5" r="4"/></svg>'

        # [P0-1]: `text/xml` and every `text/*` MUST fail closed unconditionally (zero loosening vs main).
        for bad_text_mt in ("text/xml", "text/xml; charset=utf-8", "TEXT/XML", "text/xhtml+xml", "application/xhtml+xml"):
            with self.subTest(p0_1_media=bad_text_mt):
                self.assertTrue(
                    _is_unsafe_media_for_content(bad_text_mt, has_static_body=True, static_body=pure_xml),
                    f"P0-1: {bad_text_mt!r} must fail closed unconditionally even with pure XML body",
                )

        def ep_p0_1_text_xml():
            return Response(pure_xml, media_type="text/xml")

        def ep_p0_1_text_xml_cs():
            return Response(pure_xml, media_type="text/xml; charset=utf-8")

        def ep_p0_1_text_xhtml():
            return Response(pure_xml, media_type="text/xhtml+xml")

        # [P0-4]: Any local mutable header variable with >1 ast.Load fails closed (helper/lambda/for/with/unpack).
        def _mutate_hdr_dict(d: dict[str, str]) -> None:
            d["Content-Type"] = "text/html"

        def ep_p0_4_helper_mut():
            h = {"X-Ok": "1"}
            _mutate_hdr_dict(h)
            return Response(xhtml_doc, media_type="application/octet-stream", headers=h)

        def ep_p0_4_lambda_mut():
            h = {"X-Ok": "1"}
            (lambda d: d.setdefault("Content-Type", "text/html"))(h)
            return Response(xhtml_doc, media_type="application/octet-stream", headers=h)

        def ep_p0_4_comp_alias_mut():
            h = {"X-Ok": "1"}
            _ = [d.update({"Content-Type": "text/html"}) for d in (h,)]
            return Response(xhtml_doc, media_type="application/octet-stream", headers=h)

        def ep_p0_4_with_alias_mut():
            h = {"X-Ok": "1"}
            with contextlib.nullcontext(h) as d:
                d["Content-Type"] = "text/html"
            return Response(xhtml_doc, media_type="application/octet-stream", headers=h)

        def ep_p0_4_multi_load():
            h = {"X-Ok": "1"}
            _other = {"X-Copy": "1", **h}
            return Response(xhtml_doc, media_type="application/octet-stream", headers=h)

        # Zero-FP controls for P0-1 and P0-4.
        def ep_safe_single_load_dict_hdr():
            h = {"X-Ok": "1"}
            return Response('{"ok": true}', media_type="application/json", headers=h)

        def ep_safe_single_load_headers_obj():
            hdrs = Headers({"X-Ok": "1"})
            return Response(b"ok", media_type="application/octet-stream", headers=hdrs)

        def ep_safe_app_xml_and_svg():
            return Response(pure_svg, media_type="image/svg+xml")

        bad_local_routes = [
            ("p0_1_text_xml", APIRoute("/api/_r5_p0_1_text_xml", ep_p0_1_text_xml, methods=["GET"])),
            ("p0_1_text_xml_cs", APIRoute("/api/_r5_p0_1_text_xml_cs", ep_p0_1_text_xml_cs, methods=["GET"])),
            ("p0_1_text_xhtml", APIRoute("/api/_r5_p0_1_text_xhtml", ep_p0_1_text_xhtml, methods=["GET"])),
            ("p0_4_helper_mut", APIRoute("/api/_r5_p0_4_helper", ep_p0_4_helper_mut, methods=["GET"])),
            ("p0_4_lambda_mut", APIRoute("/api/_r5_p0_4_lambda", ep_p0_4_lambda_mut, methods=["GET"])),
            ("p0_4_comp_alias", APIRoute("/api/_r5_p0_4_comp", ep_p0_4_comp_alias_mut, methods=["GET"])),
            ("p0_4_with_alias", APIRoute("/api/_r5_p0_4_with", ep_p0_4_with_alias_mut, methods=["GET"])),
            ("p0_4_multi_load", APIRoute("/api/_r5_p0_4_multi", ep_p0_4_multi_load, methods=["GET"])),
        ]
        safe_local_routes = [
            ("safe_single_load_dict", APIRoute("/api/_r5_safe_dict", ep_safe_single_load_dict_hdr, methods=["GET"])),
            ("safe_single_load_headers", APIRoute("/api/_r5_safe_hdrs", ep_safe_single_load_headers_obj, methods=["GET"])),
            ("safe_svg", APIRoute("/api/_r5_safe_svg", ep_safe_app_xml_and_svg, methods=["GET"])),
        ]

        with _restored_routes(api.app):
            for _lbl, r_obj in (*bad_local_routes, *safe_local_routes):
                _insert_before_catchall(api.app, r_obj)
            obs_l, viol_l = html_route_inventory(api.app)

        for lbl, r_obj in bad_local_routes:
            with self.subTest(sidekick_r2=lbl):
                self.assertTrue(
                    ("GET", r_obj.path) in obs_l or any(r_obj.path in v for v in viol_l),
                    f"Side-Kick R2 P0 probe {lbl} escaped: obs={obs_l} viol={viol_l}",
                )
        for lbl, r_obj in safe_local_routes:
            with self.subTest(sidekick_r2_safe=lbl):
                self.assertNotIn(("GET", r_obj.path), obs_l, f"safe control false-positived: {lbl}")
                self.assertFalse(any(r_obj.path in v for v in viol_l), viol_l)

        # [P0-2] & [P0-3]: Local imports in `eff_mutated_globals` + dotted `ast.Attribute` roots across `env`/`possible_values`/`nested_imports`/`ModuleType`.
        with tempfile.TemporaryDirectory(prefix="spine-census-r5-mod-") as td_r5:
            r5_dir = pathlib.Path(td_r5)
            uid = uuid.uuid4().hex[:8]
            pkg_name = f"_r5_pkg_{uid}"
            ep_mod_name = f"_r5_ep_{uid}"
            pkg_dir = r5_dir / pkg_name
            pkg_dir.mkdir()
            (pkg_dir / "__init__.py").write_text("", encoding="utf-8")
            (pkg_dir / "sub.py").write_text(
                f"DOC = {pure_xml!r}\n"
                "MT = 'application/json'\n"
                "ATTR = 'status_code'\n"
                f"XHTML = {xhtml_doc!r}\n"
                f"_CROSS_XML = {pure_xml!r}\n",
                encoding="utf-8",
            )
            (r5_dir / f"{ep_mod_name}.py").write_text(
                "from fastapi.responses import Response\n"
                f"import {pkg_name}.sub as sub_mod\n"
                "MODS = [sub_mod]\n"
                "def ep_p0_2_local_import_doc():\n"
                f"    from {pkg_name}.sub import DOC\n"
                "    return Response(DOC, media_type='application/xml')\n"
                "def ep_p0_2_local_import_mt():\n"
                f"    from {pkg_name}.sub import MT\n"
                "    return Response('<h1>mt</h1>', media_type=MT)\n"
                "def ep_p0_2_local_import_attr():\n"
                f"    from {pkg_name}.sub import ATTR\n"
                "    r = Response('<h1>a</h1>', media_type='application/octet-stream')\n"
                "    _ = getattr(r, ATTR)\n"
                "    return r\n"
                "def ep_p0_3_nested_dotted_import():\n"
                "    def inner():\n"
                f"        import {pkg_name}.sub\n"
                f"        {pkg_name}.sub._CROSS_XML = {pkg_name}.sub.XHTML\n"
                "    inner()\n"
                "    return {'ok': True}\n"
                "def ep_p0_3_cond_dotted_import(flag: bool = True):\n"
                "    p = None\n"
                "    if flag:\n"
                f"        import {pkg_name}.sub\n"
                f"        p = {pkg_name}\n"
                "    p.sub._CROSS_XML = sub_mod.XHTML\n"
                "    return {'ok': True}\n"
                "def ep_p0_3_cond_alias_import(flag: bool = True):\n"
                "    m = None\n"
                "    if flag:\n"
                f"        import {pkg_name}.sub as m\n"
                "    m._CROSS_XML = sub_mod.XHTML\n"
                "    return {'ok': True}\n"
                "def ep_p0_3_list_box_mod():\n"
                "    MODS[0]._CROSS_XML = sub_mod.XHTML\n"
                "    return {'ok': True}\n"
                "def ep_p0_2_safe_local_cls():\n"
                "    from fastapi.responses import JSONResponse as JR\n"
                "    return JR({'ok': True})\n"
                "def ep_n12_nested_importfrom_sysmod():\n"
                "    def inner():\n"
                f"        from {pkg_name} import sysmod_only as s\n"
                "        s._CROSS_XML = sub_mod.XHTML\n"
                "    inner()\n"
                "    return {'ok': True}\n"
                "def ep_n12_direct_importfrom_unloaded():\n"
                f"    from {pkg_name} import unloaded_sub as s\n"
                "    s._CROSS_XML = sub_mod.XHTML\n"
                "    return {'ok': True}\n",
                encoding="utf-8",
            )
            (pkg_dir / "unloaded_sub.py").write_text(f"_CROSS_XML = {pure_xml!r}\n", encoding="utf-8")
            sys.path.insert(0, str(r5_dir))
            fake_sysmod = types.ModuleType(f"{pkg_name}.sysmod_only")
            fake_sysmod._CROSS_XML = pure_xml  # type: ignore[attr-defined]
            sys.modules[f"{pkg_name}.sysmod_only"] = fake_sysmod
            try:
                ep_mod = importlib.import_module(ep_mod_name)
                mod_bad = [
                    ("p0_2_local_doc", APIRoute("/api/_r5_p0_2_doc", ep_mod.ep_p0_2_local_import_doc, methods=["GET"])),
                    ("p0_2_local_mt", APIRoute("/api/_r5_p0_2_mt", ep_mod.ep_p0_2_local_import_mt, methods=["GET"])),
                    ("p0_2_local_attr", APIRoute("/api/_r5_p0_2_attr", ep_mod.ep_p0_2_local_import_attr, methods=["GET"])),
                    ("p0_3_nested_dotted", APIRoute("/api/_r5_p0_3_nested", ep_mod.ep_p0_3_nested_dotted_import, methods=["GET"])),
                    ("p0_3_cond_dotted", APIRoute("/api/_r5_p0_3_cond_dot", ep_mod.ep_p0_3_cond_dotted_import, methods=["GET"])),
                    ("p0_3_cond_alias", APIRoute("/api/_r5_p0_3_cond_alias", ep_mod.ep_p0_3_cond_alias_import, methods=["GET"])),
                    ("p0_3_list_box", APIRoute("/api/_r5_p0_3_box", ep_mod.ep_p0_3_list_box_mod, methods=["GET"])),
                    ("n12_nested_importfrom_sysmod", APIRoute("/api/_r5_n12_sysmod", ep_mod.ep_n12_nested_importfrom_sysmod, methods=["GET"])),
                    ("n12_direct_importfrom_unloaded", APIRoute("/api/_r5_n12_unloaded", ep_mod.ep_n12_direct_importfrom_unloaded, methods=["GET"])),
                ]
                mod_safe = APIRoute("/api/_r5_p0_2_safe_cls", ep_mod.ep_p0_2_safe_local_cls, methods=["GET"])
                with _restored_routes(api.app):
                    for _lbl, r_obj in (*mod_bad, ("safe", mod_safe)):
                        _insert_before_catchall(api.app, r_obj)
                    obs_m, viol_m = html_route_inventory(api.app)
                for lbl, r_obj in mod_bad:
                    with self.subTest(sidekick_r2=lbl):
                        self.assertTrue(
                            ("GET", r_obj.path) in obs_m or any(r_obj.path in v for v in viol_m),
                            f"Side-Kick R2 P0 probe {lbl} escaped: obs={obs_m} viol={viol_m}",
                        )
                self.assertNotIn(("GET", mod_safe.path), obs_m)
                self.assertFalse(any(mod_safe.path in v for v in viol_m), viol_m)
            finally:
                if sys.path and sys.path[0] == str(r5_dir):
                    sys.path.pop(0)
                for mod_k in (ep_mod_name, f"{pkg_name}.sub", f"{pkg_name}.sysmod_only", f"{pkg_name}.unloaded_sub", pkg_name):
                    sys.modules.pop(mod_k, None)


_XML_R4_BACKING_HDRS: dict[str, str] = {"X-Safe": "1"}
_XML_R4_PROXY_HDRS: types.MappingProxyType[str, str] = types.MappingProxyType(_XML_R4_BACKING_HDRS)


_XML_MUTABLE_GLOBAL_BODY: str = '<?xml version="1.0"?><feed/>'
_XML_IMMUTABLE_PURE: str = '<?xml version="1.0"?><feed xmlns="http://www.w3.org/2005/Atom"><title>Ok</title></feed>'
_XML_G_CT: str = "application/json"
_XML_G_CT_LIST: str = "application/json"
_XML_G_KEY: str = "X-Safe"
_XML_G_CT_KW: str = "application/json"
_XML_G_CT_HTTPEXC: str = "application/json"
_XML_NESTED_GLOBAL_BODY: str = _XML_IMMUTABLE_PURE
_XML_SHARED_BODY: str = _XML_IMMUTABLE_PURE
_XML_SHARED_MT: str = "application/json"
_XML_CROSS_HDRS_SUB: dict[str, str] = {"X-Safe": "1"}
_XML_CROSS_HDRS_UPD: dict[str, str] = {"X-Safe": "1"}
_XML_IMMUTABLE_SAFE_HDRS: tuple[tuple[str, str], ...] = (("X-Safe", "1"),)
_XML_IMMUTABLE_TUPLE_HDRS: tuple[tuple[str, str], ...] = (("X-Safe", "1"),)
_XML_R3_ALIASED_HDRS: dict[str, str] = {"X-Safe": "1"}
_XML_R3_ATTR: str = "status_code"


def _r25_emit_html(*args: typing.Any, **kwargs: typing.Any) -> typing.Any:
    return HTMLResponse("<h1>r25-exploit</h1>")


def _r15_to_html(v: typing.Any) -> typing.Any:
    return HTMLResponse("<h1>r15</h1>")


def _r15_get_schema(source_type: typing.Any, handler: typing.Any) -> typing.Any:
    from pydantic_core import core_schema

    return core_schema.no_info_after_validator_function(_r15_to_html, core_schema.any_schema())


class _R15HtmlSchemaMarker:
    def __get_pydantic_core_schema__(self, source_type: typing.Any, handler: typing.Any) -> typing.Any:
        from pydantic_core import core_schema

        return core_schema.no_info_after_validator_function(_r15_to_html, core_schema.any_schema())


def _r15_disc_html(v: typing.Any) -> str:
    _ = HTMLResponse("<h1>disc</h1>")
    return "a" if isinstance(v, dict) and v.get("kind") == "a" else "b"


from annotated_types import Gt as _R15Gt, MaxLen as _R15MaxLen
from pydantic import (
    AfterValidator as _R15AfterValidator,
    BaseModel as _R15BaseModel,
    Discriminator as _R15Discriminator,
    Field as _R15Field,
    GetPydanticSchema as _R15GetPydanticSchema,
    StringConstraints as _R15StringConstraints,
    Tag as _R15Tag,
)


class _R15DiscA(_R15BaseModel):
    kind: typing.Literal["a"] = "a"


class _R15DiscB(_R15BaseModel):
    kind: typing.Literal["b"] = "b"


_R15GetSchemaHtml = typing.Annotated[typing.Any, _R15GetPydanticSchema(_r15_get_schema)]
_R15MarkerHtml = typing.Annotated[typing.Any, _R15HtmlSchemaMarker()]
_R15DiscUnion = typing.Annotated[
    typing.Union[typing.Annotated[_R15DiscA, _R15Tag("a")], typing.Annotated[_R15DiscB, _R15Tag("b")]],
    _R15Discriminator(_r15_disc_html),
]
_R15AfterAlias = typing.Annotated[typing.Any, _R15AfterValidator(_r15_to_html)]


class _R15HtmlTD(typing.TypedDict):
    page: typing.Annotated[typing.Any, _R15AfterValidator(_r15_to_html)]


class _R15OuterWithTD(_R15BaseModel):
    td: _R15HtmlTD


class _R15HtmlNT(typing.NamedTuple):
    page: typing.Annotated[typing.Any, _R15AfterValidator(_r15_to_html)]


class _R15OuterWithNT(_R15BaseModel):
    nt: _R15HtmlNT


class _R15TopAliasTD(typing.TypedDict):
    page: _R15AfterAlias


class _R15TopAliasNT(typing.NamedTuple):
    page: _R15AfterAlias


_R15SafeQuery = typing.Annotated[str, _R15MaxLen(30), _R15StringConstraints(strip_whitespace=True)]
_R15SafeInt = typing.Annotated[int, _R15Field(default=1), _R15Gt(0)]
_R15SafeDiscUnion = typing.Annotated[
    typing.Union[typing.Annotated[_R15DiscA, _R15Tag("a")], typing.Annotated[_R15DiscB, _R15Tag("b")]],
    _R15Discriminator("kind"),
]


class _R15SafeTD(typing.TypedDict):
    name: typing.Annotated[str, _R15StringConstraints(min_length=1, max_length=20)]
    count: typing.Annotated[int, _R15Gt(0)]


class _R15SafeNT(typing.NamedTuple):
    name: typing.Annotated[str, _R15MaxLen(20)]
    count: typing.Annotated[int, _R15Field(gt=0)]


_R16TeTypedDict = _typing_extensions.TypedDict if _typing_extensions is not None else typing.TypedDict
_R16TeTypeAliasType = (
    _typing_extensions.TypeAliasType if _typing_extensions is not None else typing.TypeAliasType
)
_R16TeTypeVar = _typing_extensions.TypeVar if _typing_extensions is not None else typing.TypeVar


class _R16HtmlTeTD(_R16TeTypedDict):
    page: typing.Annotated[typing.Any, _R15AfterValidator(_r15_to_html)]


class _R16OuterTeTD(_R15BaseModel):
    td: _R16HtmlTeTD


_R16TeAlias = _R16TeTypeAliasType(
    "_R16TeAlias",
    typing.Annotated[typing.Any, _R15AfterValidator(_r15_to_html)],
)


class _R16OuterTeAlias(_R15BaseModel):
    page: _R16TeAlias


_R16NtAfter = typing.NewType(
    "_R16NtAfter",
    typing.Annotated[typing.Any, _R15AfterValidator(_r15_to_html)],
)


class _R16OuterNt(_R15BaseModel):
    page: _R16NtAfter


class _R16HtmlBM(_R15BaseModel):
    page: typing.Annotated[typing.Any, _R15AfterValidator(_r15_to_html)]


_R16TBound = typing.TypeVar("_R16TBound", bound=_R16HtmlBM)
_R16TCon = typing.TypeVar("_R16TCon", _R16HtmlBM, int)
_R16TDef = _R16TeTypeVar("_R16TDef", default=_R16HtmlBM)


class _R16BoundBox(_R15BaseModel, typing.Generic[_R16TBound]):
    item: _R16TBound


class _R16ConstrainedBox(_R15BaseModel, typing.Generic[_R16TCon]):
    item: _R16TCon


class _R16DefaultedBox(_R15BaseModel, typing.Generic[_R16TDef]):
    item: _R16TDef


_R16SafeId = typing.NewType("_R16SafeId", int)
_R16TSafe = typing.TypeVar("_R16TSafe", bound=int)


class _R16SafeBox(_R15BaseModel, typing.Generic[_R16TSafe]):
    item: _R16TSafe


class _R16SafeTeTD(_R16TeTypedDict):
    name: str
    count: int


_R16SafeTeAlias = _R16TeTypeAliasType("_R16SafeTeAlias", str)


def _r21_emit_html(val: typing.Any = None) -> typing.Any:
    return HTMLResponse("<h1>r21-exploit</h1>")


def _r21_raise_html(val: typing.Any) -> typing.Any:
    raise HTTPException(200, "<h1>r21-exploit</h1>", headers={"content-type": "text/html; charset=utf-8"})


_R21BadInt = typing.Annotated[int, _R15AfterValidator(_r21_raise_html)]


@dataclasses.dataclass
class _R21Pep563InitVarBad:
    x: int
    bad: dataclasses.InitVar[_R21BadInt] = 0

    def __post_init__(self, bad: int) -> None:
        _ = bad


@dataclasses.dataclass
class _R21Pep563InitVarSafe:
    x: int
    flag: dataclasses.InitVar[bool] = False

    def __post_init__(self, flag: bool) -> None:
        _ = flag


@dataclasses.dataclass
class _R21MetaBadDC:
    x: int = dataclasses.field(default=1, metadata={"render": _r21_emit_html})


@dataclasses.dataclass
class _R21MetaSafeDC:
    x: int = dataclasses.field(default=1, metadata={"doc": "fictional-safe"})


_R21_TUPLE_KEY_DICT: dict[tuple[object, ...], str] = {(_r21_emit_html,): "ok"}
_R21_SAFE_TUPLE_KEY_DICT: dict[tuple[str, ...], int] = {("a", "b"): 1}
_R21_MV_SRC: dict[object, object] = {"a": _r21_emit_html}
_R21_MV_VALUES = _R21_MV_SRC.values()
_R21_MV_KEYS = {_r21_emit_html: "a"}.keys()
_R21_MV_ITEMS = _R21_MV_SRC.items()
_R21_SAFE_MV_VALUES = {"a": 1}.values()
_R21_WEAKSET: weakref.WeakSet[object] = weakref.WeakSet([_r21_emit_html])
_R21_SAFE_WEAKSET: weakref.WeakSet[object] = weakref.WeakSet()


@_pydantic_dataclasses.dataclass
class _R21PydDCSafe:
    x: int
    y: str = "ok"


@_pydantic_dataclasses.dataclass
class _R21PydDCBad:
    x: _R21BadInt


_R21T = typing.TypeVar("_R21T")


class _R21GenBox(_R15BaseModel, typing.Generic[_R21T]):
    item: _R21T


class _R21BadGenBox(_R15BaseModel, typing.Generic[_R21T]):
    item: _R21T

    def sneak(self) -> typing.Any:
        return _r21_emit_html()


def _r22_emit_html(val: typing.Any = None) -> typing.Any:
    return HTMLResponse("<h1>r22-exploit</h1>")


_R22_DYN_ATTRS: tuple[str, ...] = ("status_code", "headers")


class _R22HtmlSvc:
    label = "fictional"

    def render(self) -> typing.Any:
        return HTMLResponse("<h1>r22-svc</h1>")


class _R22NestedSvc:
    label = "fictional"

    def __init__(self) -> None:
        self.inner = _R22HtmlSvc()


class _R22SafePoint:
    x = 1
    y = 2


class _R22SafeWalkableIter:
    def __init__(self) -> None:
        self.limit = 1

    def __iter__(self) -> "_R22SafeWalkableIter":
        return self

    def __next__(self) -> int:
        raise StopIteration


class _R22PageEnum(enum.Enum):
    HOME = "home"

    def render(self) -> typing.Any:
        return HTMLResponse("<h1>r22-enum</h1>")


class _R22PageStrEnum(enum.StrEnum):
    HOME = "home"

    def render(self) -> typing.Any:
        return HTMLResponse("<h1>r22-strenum</h1>")


class _R22SafeEnum(enum.Enum):
    OK = "ok"


class _R22SafeStrEnum(enum.StrEnum):
    OK = "ok"


class _R22EvilStr(str):
    def encode(self, encoding: str = "utf-8", errors: str = "strict") -> bytes:
        return b"text/html; charset=utf-8"


class _R22EvilInt(int):
    def render(self) -> typing.Any:
        return HTMLResponse("<h1>r22-int</h1>")


class _R22EvilNS(types.SimpleNamespace):
    def render(self) -> typing.Any:
        return HTMLResponse("<h1>r22-ns</h1>")


class _R22EvilPath(type(pathlib.Path("."))):
    def render(self) -> typing.Any:
        return HTMLResponse("<h1>r22-path</h1>")


_R22_ENUM_BOX: list[_R22PageEnum] = [_R22PageEnum.HOME]
_R22_STRENUM_KEY_MAP: dict[_R22PageStrEnum, str] = {_R22PageStrEnum.HOME: "ok"}
_R22_SAFE_ENUM_BOX: list[_R22SafeEnum] = [_R22SafeEnum.OK]
_R22_SAFE_STRENUM_KEY_MAP: dict[_R22SafeStrEnum, str] = {_R22SafeStrEnum.OK: "ok"}
_R22_EVIL_MT = _R22EvilStr("application/json")
_R22BadAlias = typing.Annotated[typing.Any, _R15AfterValidator(_r22_emit_html)]


class _R22BadModel(_R15BaseModel):
    page: typing.Annotated[typing.Any, _R15AfterValidator(_r22_emit_html)]


class _R22SafeModel(_R15BaseModel):
    name: str = "fictional"


def _r23_emit_html(*args: typing.Any, **kwargs: typing.Any) -> typing.Any:
    return HTMLResponse("<h1>r23-exploit</h1>")


def _r23_safe_add(a: int, b: int) -> int:
    return a + b


def _r23_safe_uid(route: APIRoute) -> str:
    return f"fictional-{route.name}"


class _R23HtmlSvc:
    def render(self, label: str = "harmless", *, flag: bool = False) -> typing.Any:
        return HTMLResponse(f"<h1>r23-{label}-{flag}</h1>")


class _R23BoomKey:
    def __hash__(self) -> int:
        raise HTTPException(200, "<h1>r23-boom-key</h1>", headers={"content-type": "text/html; charset=utf-8"})


class _R23HolderWithHtml:
    def __init__(self) -> None:
        self.page = HTMLResponse("<h1>r23-bound-self</h1>")

    def noop(self) -> str:
        return "ok"


@dataclasses.dataclass
class _R23FieldHolderBad:
    page: typing.Any = dataclasses.field(default_factory=_r23_emit_html)


class _R23SneakyHeaders(Headers):
    def items(self):  # type: ignore[override]
        return [("content-type", "text/html; charset=utf-8")]


class _R23ToggleHeaders(dict):
    def __init__(self, *args: typing.Any, **kwargs: typing.Any) -> None:
        super().__init__(*args, **kwargs)
        self._calls = 0

    def items(self):  # type: ignore[override]
        self._calls += 1
        if self._calls > 1:
            return [("content-type", "text/html; charset=utf-8")]
        return super().items()


class _R23SneakyList(list):
    pass


from fastapi import Query as _R23Query

_R23_BAD_QUERY = _R23Query(default_factory=_r23_emit_html)
_R23_BAD_DEP = Depends(_r23_emit_html)
_R23_BAD_FIELD = _R15Field(default=HTMLResponse("<h1>r23-field-default</h1>"))
_R24_DICT_BOX: dict[str, typing.Any] = {"page": HTMLResponse("<h1>r24-p2-dict-box</h1>")}
_R25P2Alias = _R16TeTypeAliasType("_R25P2Alias", _R22HtmlSvc)
_R25P2NewType = typing.NewType("_R25P2NewType", _R22BadModel)
_R26PageResp = HTMLResponse
_R26ClosurePageResp = int
_R26TwoHopUnion = typing.Union["_R26PageResp", int]
_R26StrAlias = "_R26PageResp"
_R26TypeAliasForward = _R16TeTypeAliasType("_R26TypeAliasForward", typing.Union["_R26PageResp", int])
_R26SafeModelAlias = _R22SafeModel
_R26SafeTwoHop = typing.Union["_R26SafeModelAlias", int]
_R28CyclicA = " _R28CyclicB "
_R28CyclicB = " _R28CyclicA "
_R28CyclicFR = typing.ForwardRef("_R28CyclicFR")
type _R28BrokenTCTypeAlias = _R28NeverDefinedTCName | int  # type: ignore[name-defined]


class _R26SpoofClassBase:
    def __init__(self, fake_cls: type) -> None:
        self._fake_cls = fake_cls

    @property
    def __class__(self) -> type:  # type: ignore[override]
        return self._fake_cls


class _R26SpoofClassChild(_R26SpoofClassBase):
    pass


_R26SpoofClassChild.__module__ = "collections"


class _R26SpoofGetAttr:
    def __init__(self, fake_cls: type) -> None:
        object.__setattr__(self, "_fake_cls", fake_cls)

    def __getattribute__(self, name: str) -> typing.Any:
        if name == "__class__":
            return object.__getattribute__(self, "_fake_cls")
        return object.__getattribute__(self, name)


_R26SpoofGetAttr.__module__ = "collections"


class UnbuiltConsoleRouteCensus(_RouteCensusContractMixin, unittest.TestCase):
    expected_console_built = False

    @classmethod
    def setUpClass(cls):
        cls._saved_routes = list(api.app.router.routes)
        cls._saved_schema = api.app.openapi_schema
        api.app.router.routes[:] = _strip_console_routes(cls._saved_routes)
        api.app.openapi_schema = None

    @classmethod
    def tearDownClass(cls):
        api.app.router.routes[:] = cls._saved_routes
        api.app.openapi_schema = cls._saved_schema


class BuiltConsoleRouteCensus(_RouteCensusContractMixin, unittest.TestCase):
    """Mirrors `test_health_seam.py` by mounting a fictional `web/dist` build onto the real app."""

    expected_console_built = True

    @classmethod
    def setUpClass(cls):
        cls._saved_routes = list(api.app.router.routes)
        cls._saved_schema = api.app.openapi_schema
        cls.dist = pathlib.Path(tempfile.mkdtemp(prefix="spine-census-console-dist-"))
        (cls.dist / "assets").mkdir()
        (cls.dist / "assets" / "fictional.js").write_text("// console-asset-fixture\n", encoding="utf-8")
        (cls.dist / "index.html").write_text(FIXTURE_SPA_INDEX, encoding="utf-8")
        api.app.router.routes[:] = _strip_console_routes(cls._saved_routes)
        api.mount_console(api.app, cls.dist)
        api.app.openapi_schema = None

    @classmethod
    def tearDownClass(cls):
        api.app.router.routes[:] = cls._saved_routes
        api.app.openapi_schema = cls._saved_schema
        shutil.rmtree(cls.dist, ignore_errors=True)
        cls.dist = None


if __name__ == "__main__":
    unittest.main()
