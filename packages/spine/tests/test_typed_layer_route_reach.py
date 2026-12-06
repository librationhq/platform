"""Phase 3 Track P3-3 (`3_Engineering.md` §7 OWED): route-wide reach check for the typed layer.

Promise (`3_Engineering.md` §7):
    "No path from raw outside content to an action except through the typed layer —
     kept for the edge; OWED: a reach check over every route"

This module is a zero-database (`TEST 1`, zero `db_util` import) fail-closed static +
live-FastAPI reachability verification over EVERY route, middleware, exception handler,
lifespan hook, and Python module under `packages/spine/`:

1. **Complete Live FastAPI Route & App-Hook Census** (`resolve_app_routes`, `analyze_app`):
   Introspects `app.routes` including `_IncludedRouter` (`effective_candidates` /
   `effective_low_priority_routes`), `Mount`, `APIRoute`, raw Starlette `Route`, and
   WebSocket routes; audits `app.user_middleware`, `app.exception_handlers`,
   `app.router.lifespan_context`, `on_startup`, and `on_shutdown`. Refuses duplicate
   `(method, path)` entries, unclassifiable route shapes, unindexed endpoints/hooks/
   dependencies (including `<locals>` closures), unclassified new routes, and stale entries.

2. **Whole-Package AST Call-Graph & Fail-Closed SQL-Sink Analyzer** (`SpineCallGraph`):
   Parses every non-test `.py` file in `packages/spine/` (plus virtual overlays for
   self-tests) and resolves:
   - direct/qualified/aliased/relative/wildcard (`from ... import *`) imports and
     transitive re-exports,
   - class methods, inheritance via `ClassDef.bases` + `super()`, dunder lifecycle hooks
     (`__init__`, `__call__`, `__enter__`/`__exit__`, `__aenter__`/`__aexit__`, `@property`),
   - nested `<locals>` functions, closures, lambdas, non-routing decorators (skipping
     only actual `FastAPI`/`APIRouter` route decorators),
   - conservative reference-as-edge for indexed `packages.spine.*` functions/classes and
     module-level dict/list/tuple dispatch tables (`AnnAssign`, tuple-unpack `Assign`,
     walrus `:=`, literals, keyword args),
   - indirect dispatch: `BackgroundTasks.add_task`, `run_in_threadpool`,
     `asyncio.to_thread`, `run_in_executor`, `executor.submit`, `Thread`/`Process(target=...)`,
     `functools.partial`, live FastAPI `Dependant` trees,
   - aliased `getattr`/`builtins.getattr` (static literal resolved; dynamic flagged),
     resolved `sys.modules` (including `from sys import modules`), `operator.attrgetter`,
     `operator.methodcaller`, `functools.singledispatch`, `object.__getattribute__`,
     `.__dict__`, `eval`/`exec`/`compile`/`__import__`/`importlib.import_module`/
     `globals`/`locals`/`vars`/`subprocess`/`os.system`/`os.popen`,
   - fail-closed SQL write allowlist over comment-stripped SQL (`--`, nested `/* ... */`),
     handling `INSERT INTO`, `UPDATE [ONLY]`, `DELETE FROM [ONLY]`, `TRUNCATE`,
     `MERGE INTO`, `COPY ... FROM`, double-quoted identifiers, `SET search_path`/`SET SCHEMA`,
     unqualified writes to known tables, `BinOp(Mod)`, `str.join`, `psycopg.sql.Composed`,
     `AnnAssign` constants, cross-module imported SQL constants, and full `SET`-clause
     column inspection on `spine.cards` (`base`, `resolve`, `protect`, `overlay`,
     `stale_pending`).

3. **Core Invariants**:
   - **Invariant A**: ZERO `outside_raw_ingress`, `outside_read_or_ack`, `auth_or_health`,
     or `operator_read` routes (or app-level middleware/exception/lifespan hooks) may
     transitively reach ANY action sink, unallowlisted SQL write, card state/overlay/stale
     mutation, or forbidden primitive.
   - **Invariant B & D**: Every route reaching an action sink MUST be an authorized surface
     (`operator_typed_action` with `require_operator` on its live `Dependant`, or
     capability-token `member_surface` with zero body/query/header/cookie/Request and
     closed path-word guard); EVERY node in the recursive `Dependant` tree MUST use strict
     typed annotations (forbidding `Any`, `dict`, `Mapping`, `object`, `pydantic.JsonValue`,
     unparameterized containers, non-forbid `BaseModel`/`TypedDict`/dataclasses, raw
     `Request`/`WebSocket` reads outside the closed 3 audited governed-handoff routes).
   - **Invariant C**: ZERO non-OIDC routes may reach raw LLM/understand sinks or direct
     outbound HTTP/LLM SDK clients; `packages/spine/understand/` reaches ZERO action sinks
     (except `understand/pipeline.py` moving `spine.cards.base` only) and ZERO forbidden
     primitives; ALL U-step contracts and nested models enforce `extra="forbid"`,
     `frozen=True`, and strict field annotations.
"""
from __future__ import annotations

import ast
import collections
import contextlib
import dataclasses
import datetime
import decimal
import enum
import functools
import inspect
import itertools
import pathlib
import re
import sys
import tempfile
import types
import typing
import unittest
import uuid
from collections import deque
from collections.abc import (
    Collection,
    Iterable,
    Mapping,
    MutableMapping,
    MutableSequence,
    MutableSet,
    Sequence,
    Set as AbstractSet,
)
from contextlib import asynccontextmanager
from dataclasses import dataclass, field as dc_field
from typing import Any

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import pydantic  # noqa: E402
from fastapi import APIRouter, BackgroundTasks, Depends, FastAPI, Request  # noqa: E402
from fastapi.exception_handlers import (  # noqa: E402
    http_exception_handler,
    request_validation_exception_handler,
    websocket_request_validation_exception_handler,
)
from fastapi.responses import JSONResponse  # noqa: E402
from fastapi.routing import APIRoute, APIWebSocketRoute  # noqa: E402
from fastapi.staticfiles import StaticFiles  # noqa: E402
from pydantic import (  # noqa: E402
    AfterValidator,
    BaseModel,
    ConfigDict,
    Field,
    InstanceOf,
    Json,
    JsonValue,
    PlainValidator,
    SkipValidation,
    WrapValidator,
    computed_field,
    field_validator,
    model_validator,
)
from pydantic_core import core_schema  # noqa: E402
from starlette.middleware.base import BaseHTTPMiddleware  # noqa: E402
from starlette.requests import HTTPConnection  # noqa: E402
from starlette.routing import Host, Mount, Route, Router, WebSocketRoute  # noqa: E402

from packages.spine.api import app as api_app  # noqa: E402
from packages.spine.api.session import (  # noqa: E402
    WitnessedOperator,
    require_operator,
)
from packages.spine.understand import contracts as understand_contracts  # noqa: E402

SPINE_ROOT = REPO_ROOT / "packages" / "spine"

# ── Closed Route Surface Classification ──────────────────────────────────────
VALID_SURFACES = frozenset({
    "auth_or_health",
    "outside_raw_ingress",
    "outside_read_or_ack",
    "member_surface",
    "operator_read",
    "operator_typed_action",
})

ROUTE_SURFACE_CLASSIFICATION: dict[str, str] = {
    # ── auth_or_health (9): framework docs, liveness, session sign-in seam ──
    "GET /openapi.json": "auth_or_health",
    "GET /docs": "auth_or_health",
    "GET /docs/oauth2-redirect": "auth_or_health",
    "GET /redoc": "auth_or_health",
    "GET /healthz": "auth_or_health",
    "POST /api/console/session/login": "auth_or_health",
    "POST /api/console/session/logout": "auth_or_health",
    "GET /api/console/session/oidc/start": "auth_or_health",
    "GET /api/console/session/oidc/callback": "auth_or_health",

    # ── outside_raw_ingress (5): unauthenticated raw outside content intake ─
    "POST /api/reports": "outside_raw_ingress",
    "POST /webhooks/sms/inbound": "outside_raw_ingress",
    "POST /ask": "outside_raw_ingress",
    "POST /ask/report": "outside_raw_ingress",
    "POST /r/{receipt}": "outside_raw_ingress",

    # ── outside_read_or_ack (9): outside reads, posture, DLR, opt-out, seal ─
    "GET /api/intake/safety-posture": "outside_read_or_ack",
    "GET /ask": "outside_read_or_ack",
    "GET /ask/{token}": "outside_read_or_ack",
    "GET /r/{receipt}": "outside_read_or_ack",
    "GET /n/{token}": "outside_read_or_ack",
    "GET /stop-email/{token}": "outside_read_or_ack",
    "POST /stop-email/{token}": "outside_read_or_ack",
    "POST /api/reports/{report_id}/deflection-rendered": "outside_read_or_ack",
    "POST /webhooks/email/events": "outside_read_or_ack",

    # ── member_surface (1): capability-token member verification answer ─────
    "POST /n/{token}/{word}": "member_surface",

    # ── operator_read (22): require_operator-gated read-only console routes ─
    "GET /api/console/session/whoami": "operator_read",
    "GET /api/console/queue": "operator_read",
    "GET /api/console/cards/{card_id}/evidence": "operator_read",
    "GET /api/console/send-posture": "operator_read",
    "GET /api/console/health": "operator_read",
    "GET /api/console/escalations": "operator_read",
    "GET /api/console/quarantine": "operator_read",
    "GET /api/console/cards/{card_id}/ledger": "operator_read",
    "GET /api/console/cards/{card_id}/ledger/as-recorded": "operator_read",
    "GET /api/console/cards/{card_id}/notices": "operator_read",
    "GET /api/console/stale": "operator_read",
    "GET /api/console/cards/{card_id}/late-disposition": "operator_read",
    "GET /api/console/cards/{card_id}/holds": "operator_read",
    "GET /api/console/cards/{card_id}/export": "operator_read",
    "GET /api/console/appeals": "operator_read",
    "GET /api/console/dispatch": "operator_read",
    "GET /api/console/emergency-handoff/artifacts/{artifact_id}": "operator_read",
    "GET /api/console/emergency-handoffs": "operator_read",
    "GET /api/console/cards/{card_id}/emergency-handoff": "operator_read",
    "GET /api/console/oncall/roster": "operator_read",
    "GET /api/console/pages/manual-required": "operator_read",
    "GET /api/console/record-requests": "operator_read",

    # ── operator_typed_action (37): require_operator-gated typed acting plane ─
    "POST /api/console/quarantine/{quarantine_id}/readmit": "operator_typed_action",
    "POST /api/console/cards/{card_id}/handoff-confirmed": "operator_typed_action",
    "POST /api/console/cards/{card_id}/contact-attempted": "operator_typed_action",
    "POST /api/console/cards/{card_id}/ratify": "operator_typed_action",
    "POST /api/console/cards/{card_id}/route": "operator_typed_action",
    "POST /api/console/cards/{card_id}/not-campus": "operator_typed_action",
    "POST /api/console/stale/{task_id}/resolve": "operator_typed_action",
    "POST /api/console/cards/{card_id}/audiences/{audience_idx}/discharge": "operator_typed_action",
    "POST /api/console/notices/{notice_id}/withdraw": "operator_typed_action",
    "POST /api/console/notices/{notice_id}/resolve": "operator_typed_action",
    "POST /api/console/notices/{notice_id}/approve": "operator_typed_action",
    "POST /api/console/notices/{notice_id}/reject": "operator_typed_action",
    "POST /api/console/notices/{notice_id}/instruction": "operator_typed_action",
    "POST /api/console/escalations/{task_id}/resolve": "operator_typed_action",
    "POST /api/console/send-posture/freeze": "operator_typed_action",
    "POST /api/console/send-posture/freeze/lift": "operator_typed_action",
    "POST /api/console/cards/{card_id}/corrections": "operator_typed_action",
    "POST /api/console/cards/{card_id}/confessions": "operator_typed_action",
    "POST /api/console/cards/{card_id}/reopen": "operator_typed_action",
    "POST /api/console/appeals/{appeal_id}/answer": "operator_typed_action",
    "POST /api/console/appeals/{appeal_id}/take-over": "operator_typed_action",
    "POST /api/console/pages/{page_id}/acknowledge": "operator_typed_action",
    "POST /api/console/cards/{card_id}/assign": "operator_typed_action",
    "POST /api/console/assignments/{assignment_id}/acknowledge": "operator_typed_action",
    "POST /api/console/assignments/{assignment_id}/reassign": "operator_typed_action",
    "POST /api/console/assignments/{assignment_id}/acknowledge-on-behalf": "operator_typed_action",
    "POST /api/console/cards/{card_id}/attest-verification": "operator_typed_action",
    "POST /api/console/cards/{card_id}/ride-back": "operator_typed_action",
    "POST /api/console/work-orders/{wo_id}/close": "operator_typed_action",
    "POST /api/console/emergency-handoff/artifacts": "operator_typed_action",
    "POST /api/console/emergency-handoff/artifacts/{artifact_id}/revoke": "operator_typed_action",
    "POST /api/console/emergency-handoffs/{episode_id}/claim": "operator_typed_action",
    "PUT /api/console/oncall/roster": "operator_typed_action",
    "POST /api/console/pages/{page_id}/manual-fallback": "operator_typed_action",
    "POST /api/console/record-requests/{request_id}/answer": "operator_typed_action",
    "POST /api/console/record-requests/{request_id}/pass": "operator_typed_action",
    "POST /api/console/record-requests/floods/{flood_id}/end": "operator_typed_action",
}

OPTIONAL_BUILT_CONSOLE_ROUTES: dict[str, str] = {
    "GET /{spa_path:path}": "outside_read_or_ack",
}

GOVERNED_HANDOFF_STRICT_BODY_ROUTES: dict[str, tuple[str, str]] = {
    "POST /api/console/emergency-handoff/artifacts": (
        "packages.spine.triage.handoff.ratify_artifact",
        "packages.spine.triage.handoff.artifact_body",
    ),
    "POST /api/console/emergency-handoff/artifacts/{artifact_id}/revoke": (
        "packages.spine.triage.handoff.revoke_artifact",
        "packages.spine.triage.handoff.reason_body",
    ),
    "POST /api/console/emergency-handoffs/{episode_id}/claim": (
        "packages.spine.triage.handoff.claim_handoff",
        "packages.spine.triage.handoff.reason_body",
    ),
}

# Only OIDC sign-in crossing routes may perform outbound IdP HTTP discovery/token calls.
OIDC_HTTP_ALLOWED_ROUTES = frozenset({
    "GET /api/console/session/oidc/start",
    "GET /api/console/session/oidc/callback",
})

FASTAPI_BUILTIN_DOC_ROUTES = frozenset({
    "GET /openapi.json",
    "GET /docs",
    "GET /docs/oauth2-redirect",
    "GET /redoc",
})

FASTAPI_BUILTIN_EXCEPTION_HANDLERS = frozenset({
    http_exception_handler,
    request_validation_exception_handler,
    websocket_request_validation_exception_handler,
})

# ── Closed Set of Python Action Sinks ────────────────────────────────────────
ACTION_FUNCTION_SINKS: dict[str, str] = {
    # Outbound dispatch, send plane & direct wire transports
    "packages.spine.notify.dispatch.claim_for_send": "notify_dispatch",
    "packages.spine.notify.dispatch.proceed_to_wire": "notify_dispatch",
    "packages.spine.notify.send.run_send": "notify_send",
    "packages.spine.notify.send.resume_send": "notify_send",
    "packages.spine.notify.send.release_deferred": "notify_send",
    "packages.spine.notify.send.record_unsendable": "notify_send",
    "packages.spine.notify.send.mark_ambiguous": "notify_send",
    "packages.spine.notify.send.reconcile_ambiguous": "notify_send",
    "packages.spine.notify.sms.SmsAdapter.send": "notify_wire_transport",
    "packages.spine.notify.email.EmailAdapter.send": "notify_wire_transport",
    "packages.spine.notify.wire_transport.exchange": "notify_wire_transport",
    "packages.spine.notify.wire_transport.Connection.exchange": "notify_wire_transport",
    "packages.spine.notify.wire_transport.connect": "notify_wire_transport",
    "packages.spine.notify.provider._Opened.send": "notify_wire_transport",
    "packages.spine.notify.provider._Later.send": "notify_wire_transport",
    "packages.spine.notify.provider.opened": "notify_wire_transport",
    "packages.spine.operations.alert_port.FictionalLocalPort.submit": "alert_wire_transport",
    "packages.spine.triage.handoff_fake.GovernedHandoffFake.send": "handoff_wire_transport",
    "packages.spine.triage.handoff_fake.GovernedHandoffFake.accept": "handoff_wire_transport",
    "packages.spine.notify.draft.assess_and_draft": "notify_draft",
    "packages.spine.notify.reassess.reassess_notice": "notify_reassess",
    "packages.spine.notify.living_audience.observe_standing_notices": "notify_audience",
    "packages.spine.notify.owed.hold": "notify_owed",
    "packages.spine.notify.owed.hold_unheld": "notify_owed",

    # Notice composition, approval, lifecycle, correction, confession, freeze
    "packages.spine.notify.compose.compose_notice": "notice_compose",
    "packages.spine.notify.compose.record_approval": "notice_approval",
    "packages.spine.notify.confession.mint_correction_audience": "confession",
    "packages.spine.notify.confession.compose_and_approve_confession": "confession",
    "packages.spine.notify.confession.authorize_confession_send": "confession",
    "packages.spine.notify.correction.issue_correction": "correction",
    "packages.spine.notify.correction.reopen_for_correction": "correction",
    "packages.spine.notify.freeze.set_freeze": "send_freeze",
    "packages.spine.notify.lifecycle.complete_protect": "notice_lifecycle",
    "packages.spine.notify.lifecycle.resolve_notice": "notice_lifecycle",
    "packages.spine.notify.lifecycle.expire_notice": "notice_lifecycle",
    "packages.spine.notify.lifecycle.withdraw_notice": "notice_lifecycle",
    "packages.spine.notify.lifecycle.reject_notice": "notice_lifecycle",
    "packages.spine.notify.lifecycle.withdraw_from_approved_notice": "notice_lifecycle",
    "packages.spine.notify.lifecycle.expire_due_notices": "notice_lifecycle",
    "packages.spine.notify.lifecycle.complete_recalls": "notice_lifecycle",
    "packages.spine.notify.restore_reach.open_restore_reach_tasks": "restore_reach",
    "packages.spine.notify.restore_reach.resolve_restore_reach_task": "restore_reach",

    # Paging, escalations, emergency handoffs & release
    "packages.spine.paging.sweep_pages": "paging",
    "packages.spine.paging._page": "paging",
    "packages.spine.paging.acknowledge_page": "paging",
    "packages.spine.page_delivery.beat": "page_delivery",
    "packages.spine.page_delivery.deliver_due": "page_delivery",
    "packages.spine.page_delivery.escalate_due": "page_delivery",
    "packages.spine.page_delivery.expire_backups": "page_delivery",
    "packages.spine.page_delivery.record_manual_fallback": "page_delivery",
    "packages.spine.escalation.sweep_stale": "escalation",
    "packages.spine.escalation.open_task": "escalation",
    "packages.spine.escalation.resolve_stale_task": "escalation",
    "packages.spine.escalation.sweep_appeal_clocks": "escalation",
    "packages.spine.triage.handoff.ratify_artifact": "emergency_handoff",
    "packages.spine.triage.handoff.revoke_artifact": "emergency_handoff",
    "packages.spine.triage.handoff.claim_handoff": "emergency_handoff",
    "packages.spine.triage.handoff.sweep": "emergency_handoff",
    "packages.spine.triage.release.confirm_handoff": "emergency_release",
    "packages.spine.triage.release.record_contact_attempt": "emergency_release",

    # Work orders & vendor ports, assignments, routing, triage ratification, protection, verification
    "packages.spine.workorder.store.draft_work_order": "work_order",
    "packages.spine.workorder.store.record_poll": "work_order",
    "packages.spine.workorder.store.record_manual_entry": "work_order",
    "packages.spine.workorder.store.abandon_draft": "work_order",
    "packages.spine.workorder.store.close_work_order": "work_order",
    "packages.spine.workorder.stub.StubbedVendor.create": "work_order_port",
    "packages.spine.workorder.contract.WorkOrderPort.create": "work_order_port",
    "packages.spine.assign.store.assign_card": "assignment",
    "packages.spine.assign.store.acknowledge": "assignment",
    "packages.spine.assign.store.reassign": "assignment",
    "packages.spine.assign.store.acknowledge_on_behalf": "assignment",
    "packages.spine.route.apply.commit_action": "card_transition",
    "packages.spine.route.apply.route_card": "card_routing",
    "packages.spine.route.apply.override": "card_routing",
    "packages.spine.triage.ratify.ratify": "triage_ratify",
    "packages.spine.triage.ratify.dispose_not_campus": "triage_ratify",
    "packages.spine.protect.discharge_audience": "protect_discharge",
    "packages.spine.verification.attest_verification": "verification",
    "packages.spine.ride_back.approve": "ride_back",
    "packages.spine.ride_back.send_due": "ride_back",
    "packages.spine.ride_back.housekeep": "ride_back",
    "packages.spine.ride_back.answer": "ride_back_answer",

    # Key shredding, member sign-in writes, operator adjudication, quarantine readmit, worker beat
    "packages.spine.store.envelope.shred_envelope": "key_shred",
    "packages.spine.member_sign_in.request": "member_sign_in",
    "packages.spine.member_sign_in.lane": "member_sign_in",
    "packages.spine.member_sign_in._one": "member_sign_in",
    "packages.spine.member_sign_in._done": "member_sign_in",
    "packages.spine.appeal.answer_appeal": "appeal_verdict",
    "packages.spine.appeal.take_over_appeal": "appeal_verdict",
    "packages.spine.record_requests.answer": "record_request_verdict",
    "packages.spine.record_requests.pass_to_backup": "record_request_verdict",
    "packages.spine.record_requests.close_flood": "record_request_verdict",
    "packages.spine.intake.damper.readmit_quarantined": "quarantine_readmit",
    "packages.spine.worker.beat": "worker_beat",
}

# ── Fail-Closed SQL Write Allowlist ──────────────────────────────────────────
# Every SQL write `(verb, table)` NOT explicitly allowlisted for a surface is
# automatically classified as an action sink. This catches ANY write to
# `spine.outbox`, `spine.legal_holds`, `spine.retention_clocks`,
# `spine.endpoint_suppressions`, `spine.graph_releases`, `spine.operator_roles`,
# `spine.member_sign_ins`, `UPDATE`/`DELETE` on `spine.dek_registry`, or any
# future table added to the schema.
LAWFUL_NON_ACTION_SQL_WRITES: dict[str, frozenset[tuple[str, str]]] = {
    "auth_or_health": frozenset({
        ("INSERT", "spine.operator_session_ends"),
    }),
    "operator_read": frozenset({
        ("INSERT", "spine.event_staging"),  # E10.2 access audit seal
    }),
    "outside_read_or_ack": frozenset({
        ("INSERT", "spine.event_staging"),
        ("INSERT", "spine.channel_suppressions"),
        ("UPDATE", "spine.channel_suppressions"),
        ("UPDATE", "spine.delivery_projections"),
        ("UPDATE", "spine.cards"),  # gated strictly to overlay='contact_attempted'
    }),
    "outside_raw_ingress": frozenset({
        ("INSERT", "intake_meta.content_keys"),
        ("INSERT", "spine.appeal_clocks"),
        ("INSERT", "spine.appeals"),
        ("INSERT", "spine.cards"),
        ("INSERT", "spine.channel_suppressions"),
        ("INSERT", "spine.dek_registry"),
        ("INSERT", "spine.event_staging"),
        ("INSERT", "spine.intake_overflow"),
        ("INSERT", "spine.member_contacts"),
        ("INSERT", "spine.record_requests"),
        ("INSERT", "spine.reports"),
        ("INSERT", "spine.staging_quarantine"),
        ("UPDATE", "spine.cards"),  # gated strictly to overlay in ('engaged', 'contact_attempted')
        ("UPDATE", "spine.channel_suppressions"),
        ("UPDATE", "spine.intake_overflow"),
        ("UPDATE", "spine.member_contacts"),
    }),
}

ALL_LAWFUL_NON_ACTION_SQL_WRITES: frozenset[tuple[str, str]] = frozenset().union(
    *LAWFUL_NON_ACTION_SQL_WRITES.values()
)

# SQL writes lawfully performed by `packages/spine/understand/` itself (telemetry +
# provider health + card base transition `understanding -> triage_review/triaged`).
LAWFUL_UNDERSTAND_SQL_WRITES: frozenset[tuple[str, str]] = frozenset({
    ("INSERT", "spine.event_staging"),
    ("INSERT", "spine.ai_runs"),
    ("INSERT", "spine.ai_prose"),
    ("INSERT", "spine.dek_registry"),  # envelope creation for ai_prose (never UPDATE/DELETE)
    ("INSERT", "spine.provider_health"),
    ("UPDATE", "spine.provider_health"),
    ("UPDATE", "spine.cards"),  # gated strictly to pipeline.* setting `base` (and _engage_native_refusal `overlay`)
})

# Raw model / LLM / understanding execution entry points (Invariant C).
MODEL_OR_UNDERSTAND_SINKS: dict[str, str] = {
    "packages.spine.understand.client.stream_call": "llm_wire_call",
    "packages.spine.understand.provider.make_anthropic_call": "llm_provider",
    "packages.spine.understand.provider.make_openai_compat_call": "llm_provider",
    "packages.spine.understand.pipeline.run_pipeline": "understand_pipeline",
    "packages.spine.understand.pipeline.enter_understanding": "understand_pipeline",
    "packages.spine.understand.runs.record_step": "understand_runs",
}

# Direct outbound HTTP / LLM SDK / raw network prefixes & symbols forbidden on non-OIDC routes (Invariant C).
OUTBOUND_HTTP_OR_LLM_PREFIXES = (
    "httpx.",
    "httpcore.",
    "requests.",
    "aiohttp.",
    "urllib3.",
    "anthropic.",
    "openai.",
    "urllib.request.",
    "http.client.",
    "socket.",
    "ssl.",
    "xmlrpc.",
    "smtplib.",
    "ftplib.",
    "imaplib.",
    "poplib.",
)
OUTBOUND_HTTP_OR_LLM_EXACT = frozenset({
    "httpx",
    "httpcore",
    "requests",
    "aiohttp",
    "urllib3",
    "anthropic",
    "openai",
    "urllib.request",
    "http.client",
    "socket",
    "ssl",
    "asyncio.open_connection",
    "asyncio.start_server",
    "asyncio.open_unix_connection",
    "asyncio.start_unix_server",
    "anyio.connect_tcp",
    "anyio.connect_unix",
    "anyio.create_tcp_listener",
    "anyio.create_unix_listener",
    "logging.handlers.HTTPHandler",
    "xmlrpc.client",
    "smtplib",
    "ftplib",
    "imaplib",
    "poplib",
    "packages.spine.api.oidc._fetch",
})
# Event-loop / socket method names that open network connections regardless of receiver type.
FORBIDDEN_NETWORK_METHOD_ATTRS = frozenset({
    "create_connection",
    "create_server",
    "create_datagram_endpoint",
    "create_unix_connection",
    "create_unix_server",
    "sock_connect",
    "sock_sendall",
    "sock_recv",
})
# Event-loop process-spawn method names regardless of receiver type.
FORBIDDEN_PROCESS_METHOD_ATTRS = frozenset({
    "subprocess_exec",
    "subprocess_shell",
})

# Dynamic code execution / shell / reflection / frame-access primitives (Invariant B(iii)).
FORBIDDEN_CALL_NAMES = frozenset({
    "eval",
    "exec",
    "compile",
    "__import__",
    "__builtins__",
    "globals",
    "locals",
    "vars",
    "setattr",
    "delattr",
})
# Whole-module prefixes refused fail-closed whenever imported (eliminates function-by-function denylists).
FORBIDDEN_MODULE_PREFIXES = (
    "subprocess.",
    "ctypes.",
    "pickle.",
    "marshal.",
    "runpy.",
    "pty.",
    "gc.",
    "importlib.",
    "pkgutil.",
    "pydoc.",
    "code.",
    "codeop.",
    "shelve.",
    "webbrowser.",
    "os.exec",
    "os.spawn",
)
FORBIDDEN_MODULE_EXACT = frozenset({
    "subprocess",
    "ctypes",
    "pickle",
    "marshal",
    "runpy",
    "pty",
    "gc",
    "importlib",
    "pkgutil",
    "pydoc",
    "code",
    "codeop",
    "shelve",
    "webbrowser",
})
FORBIDDEN_QUALIFIED_CALLS = frozenset({
    "builtins.eval",
    "builtins.exec",
    "builtins.compile",
    "builtins.__import__",
    "builtins.globals",
    "builtins.locals",
    "builtins.vars",
    "builtins.setattr",
    "builtins.delattr",
    "sys._getframe",
    "sys._current_frames",
    "sys.settrace",
    "sys.setprofile",
    "inspect.currentframe",
    "inspect.stack",
    "inspect.trace",
    "inspect.getouterframes",
    "inspect.getinnerframes",
    "inspect.getclosurevars",
    "types.FunctionType",
    "types.CodeType",
    "types.MethodType",
    "types.ModuleType",
    "asyncio.create_subprocess_exec",
    "asyncio.create_subprocess_shell",
    "os.system",
    "os.popen",
    "os.fork",
    "os.forkpty",
    "os.posix_spawn",
    "os.posix_spawnp",
    "operator.attrgetter",
    "operator.methodcaller",
    "functools.singledispatch",
    "object.__getattribute__",
})
FORBIDDEN_DUNDER_ATTRS = frozenset({
    "__dict__",
    "__globals__",
    "__builtins__",
    "__subclasses__",
    "__getattribute__",
    "__code__",
    "__closure__",
    "__reduce__",
    "__reduce_ex__",
    "f_builtins",
    "f_globals",
    "f_locals",
    "f_back",
    "f_code",
})

# ── SQL Parsing Regexes (applied after PostgreSQL-aware comment stripping) ───
_IDENT_PART = r'(?:"[a-zA-Z_][a-zA-Z0-9_]*"|[a-zA-Z_][a-zA-Z0-9_]*)'
_QUAL_TABLE = rf"({_IDENT_PART})\s*\.\s*({_IDENT_PART})"
_SQL_KEYWORDS_NOT_TABLES = frozenset({
    "only", "table", "into", "from", "set", "select", "values", "where",
    "default", "returning", "using", "on", "as", "the", "a", "an", "this",
    "that", "all", "any", "each", "first", "last", "next", "now", "when",
    "if", "or", "and", "not", "by", "of", "for", "to", "in", "at", "with",
})

_SQL_WRITE_QUAL_RE = re.compile(
    rf"\b(INSERT\s+INTO|UPDATE(?:\s+ONLY)?|DELETE\s+FROM(?:\s+ONLY)?|"
    rf"TRUNCATE(?:\s+TABLE)?(?:\s+ONLY)?|MERGE\s+INTO(?:\s+ONLY)?)\s+{_QUAL_TABLE}",
    re.IGNORECASE,
)
_SQL_COPY_QUAL_RE = re.compile(
    rf"\bCOPY\s+{_QUAL_TABLE}\b.*?\b(?:FROM|TO)\b",
    re.IGNORECASE | re.DOTALL,
)
_SQL_COPY_PROGRAM_RE = re.compile(
    r"\bCOPY\b.*?\b(?:FROM|TO)\s+PROGRAM\b",
    re.IGNORECASE | re.DOTALL,
)
# Unqualified SQL writes: require genuine SQL statement syntax so ALL tables
# (not a hardcoded list) are caught fail-closed without matching English prose
# or backtracking on qualified `schema.table`.
_SQL_INSERT_UNQUAL_RE = re.compile(
    rf'\bINSERT\s+INTO\s+({_IDENT_PART})(?![\w"])(?!\s*\.)\s*(?:\(|VALUES\b|SELECT\b|DEFAULT\b|OVERRIDING\b|AS\b)',
    re.IGNORECASE,
)
_SQL_UPDATE_UNQUAL_RE = re.compile(
    rf'\bUPDATE(?:\s+ONLY)?\s+({_IDENT_PART})(?![\w"])(?!\s*\.)(?:\s*\*)?(?:\s+(?:AS\s+)?(?!SET\b){_IDENT_PART})?\s+SET\b',
    re.IGNORECASE,
)
_SQL_DELETE_UNQUAL_RE = re.compile(
    rf'\bDELETE\s+FROM(?:\s+ONLY)?\s+({_IDENT_PART})(?![\w"])(?!\s*\.)(?:\s*\*)?(?:\s+(?:AS\s+)?{_IDENT_PART})?\s*(?:WHERE\b|USING\b|RETURNING\b|;|$)',
    re.IGNORECASE,
)
_SQL_MERGE_UNQUAL_RE = re.compile(
    rf'\bMERGE\s+INTO(?:\s+ONLY)?\s+({_IDENT_PART})(?![\w"])(?!\s*\.)',
    re.IGNORECASE,
)
_SQL_TRUNCATE_UNQUAL_RE = re.compile(
    rf'\bTRUNCATE(?:\s+TABLE)?(?:\s+ONLY)?\s+({_IDENT_PART})(?![\w"])(?!\s*\.)(?:\s*\*)?\s*(?:RESTART\b|CONTINUE\b|CASCADE\b|RESTRICT\b|;|$)',
    re.IGNORECASE,
)
_SQL_COPY_UNQUAL_RE = re.compile(
    rf'\bCOPY\s+({_IDENT_PART})(?![\w"])(?!\s*\.)(?:\s*\([^)]*\))?\s+(?:FROM|TO)\b',
    re.IGNORECASE | re.DOTALL,
)
_SQL_DDL_RE = re.compile(
    r"\bCREATE(?:\s+OR\s+REPLACE)?\s+(?:TEMP(?:ORARY)?\s+)?"
    r"(?:FUNCTION|PROCEDURE|TRIGGER|RULE|EVENT\s+TRIGGER|TABLE|VIEW|MATERIALIZED\s+VIEW|INDEX|SCHEMA|ROLE|USER|POLICY)\b"
    r"|\bALTER\s+(?:TABLE|SYSTEM|ROLE|USER|DATABASE|SCHEMA|FUNCTION|PROCEDURE|POLICY)\b"
    r"|\bDROP\s+(?:TABLE|FUNCTION|PROCEDURE|TRIGGER|VIEW|SCHEMA|ROLE|USER|POLICY)\b"
    r"|\b(?:GRANT|REVOKE)\s+(?:ALL|SELECT|INSERT|UPDATE|DELETE|TRUNCATE|REFERENCES|TRIGGER|EXECUTE|USAGE|CREATE|CONNECT|TEMPORARY|TEMP|SET|ALTER|MAINTAIN)\b",
    re.IGNORECASE,
)
_SQL_CREATE_ROUTINE_RE = re.compile(
    r"\bCREATE(?:\s+OR\s+REPLACE)?\s+(?:FUNCTION|PROCEDURE)\b",
    re.IGNORECASE,
)
_SQL_CALL_STMT_RE = re.compile(
    rf"^\s*CALL\s+{_IDENT_PART}(?:\s*\.\s*{_IDENT_PART})?\s*\(",
    re.IGNORECASE,
)
_SQL_EXECUTE_STMT_RE = re.compile(
    rf"^\s*EXECUTE\s+{_IDENT_PART}\b",
    re.IGNORECASE,
)
_SQL_DYNAMIC_TABLE_RE = re.compile(
    r"\b(INSERT\s+INTO|UPDATE(?:\s+ONLY)?|DELETE\s+FROM(?:\s+ONLY)?|"
    r"TRUNCATE(?:\s+TABLE)?|MERGE\s+INTO(?:\s+ONLY)?|COPY)"
    r'\s+(?:(?:"?[a-zA-Z_][a-zA-Z0-9_]*"?\s*\.\s*)?\{[^}]*\}|\{[^}]*\})',
    re.IGNORECASE,
)
_SQL_SEARCH_PATH_RE = re.compile(
    r"\bSET\s+(?:(?:LOCAL|SESSION)\s+)?(?:search_path\b|SCHEMA\b)",
    re.IGNORECASE,
)
# Closed positive allowlist for PostgreSQL `set_config(...)`: ONLY exact tenant-RLS binding is allowed.
_SQL_SET_CONFIG_CALL_RE = re.compile(r"\bset_config\s*\(", re.IGNORECASE)
_SQL_LAWFUL_SET_CONFIG_STMT_RE = re.compile(
    r"^\s*SELECT\s+set_config\s*\(\s*'app\.tenant_id'\s*,\s*(?:%s|%\([^)]+\)s)\s*,\s*(?:true|false)\s*\)\s*$",
    re.IGNORECASE,
)
# PostgreSQL Unicode-escaped identifiers/strings (`U&"..."`, `U&'...'`) are refused fail-closed.
_SQL_UNICODE_IDENT_RE = re.compile(r"\bU&[\"']", re.IGNORECASE)
_SQL_CARDS_UPDATE_RE = re.compile(
    rf'\bUPDATE(?:\s+ONLY)?\s+(?:"?spine"?\s*\.\s*)?"?cards"?(?:\s*\*)?(?:\s+(?:AS\s+)?(?!SET\b){_IDENT_PART})?\s+SET\b',
    re.IGNORECASE,
)
_SQL_CARDS_UPSERT_RE = re.compile(
    r'\bINSERT\s+INTO\s+(?:"?spine"?\s*\.\s*)?"?cards"?\b.*?\bON\s+CONFLICT\b.*?\bDO\s+UPDATE\s+SET\b',
    re.IGNORECASE | re.DOTALL,
)
_SQL_DO_BLOCK_RE = re.compile(
    r"\bDO\b(?:\s+LANGUAGE\s+[a-zA-Z_][a-zA-Z0-9_]*)?\s+",
    re.IGNORECASE,
)
_SQL_DOLLAR_TAG_RE = re.compile(r"\$(?:[a-zA-Z_][a-zA-Z0-9_]*)?\$")
_LAWFUL_OUTSIDE_OVERLAY_VALUES = frozenset({"'engaged'", "'contact_attempted'"})

# Indirect invocation functions whose argument is a callable target.
_INDIRECT_FIRST_ARG_CALLS = frozenset({
    "add_task",
    "run_in_threadpool",
    "to_thread",
    "submit",
    "partial",
})
_INDIRECT_SECOND_ARG_CALLS = frozenset({
    "run_in_executor",
})
_INDIRECT_TARGET_KWARG_CALLS = frozenset({
    "Thread",
    "Process",
})
_ROUTER_DECORATOR_METHODS = frozenset({
    "get", "post", "put", "delete", "patch", "options", "head", "trace",
    "api_route", "websocket", "exception_handler", "middleware", "on_event",
})
_FRAMEWORK_DECORATOR_NAMES = frozenset({
    "contextmanager", "asynccontextmanager", "classmethod", "staticmethod",
    "property", "dataclass", "field_validator", "model_validator",
    "model_serializer", "lru_cache", "cache", "wraps",
})
_CLASS_LIFECYCLE_DUNDERS = (
    "__init__",
    "__call__",
    "__enter__",
    "__exit__",
    "__aenter__",
    "__aexit__",
    "__await__",
    "__iter__",
    "__next__",
    "__aiter__",
    "__anext__",
    "__getattr__",
    "__del__",
    "__get__",
    "__set__",
    "render",
)


# ── Live FastAPI Route Resolution ────────────────────────────────────────────
@dataclass(frozen=True)
class ResolvedRoute:
    method: str
    path: str
    key: str
    route_type: str
    endpoint: Any
    endpoint_qualname: str | None
    dependant: Any
    route_obj: Any = None


def _single_callable_qualname(obj: Any) -> str | None:
    """Resolve the true defining `module.qualname` of a single callable layer
    (recovering the outer wrapper's defining module/qualname when `@functools.wraps`
    copied `__module__`/`__qualname__` from `__wrapped__`)."""
    if obj is None:
        return None
    if isinstance(obj, functools.partial):
        return _single_callable_qualname(obj.func)
    if hasattr(obj, "__func__"):
        obj = obj.__func__
    mod = getattr(obj, "__module__", None)
    qual = getattr(obj, "__qualname__", None)
    wrapped = getattr(obj, "__wrapped__", None)
    if wrapped is not None:
        w_mod = getattr(wrapped, "__module__", None)
        w_qual = getattr(wrapped, "__qualname__", None)
        if mod == w_mod and qual == w_qual:
            code = getattr(obj, "__code__", None)
            globs = getattr(obj, "__globals__", None)
            if code is not None and isinstance(globs, dict):
                co_qual = getattr(code, "co_qualname", None)
                g_mod = globs.get("__name__")
                if g_mod and co_qual:
                    return f"{g_mod}.{co_qual}"
    if mod and qual:
        return f"{mod}.{qual}"
    cls = type(obj)
    c_mod = getattr(cls, "__module__", None)
    c_qual = getattr(cls, "__qualname__", None)
    if c_mod and c_qual and callable(obj):
        return f"{c_mod}.{c_qual}.__call__"
    return None


def _callable_layer_qualnames(fn: Any) -> list[tuple[str | None, Any]]:
    """Walk EVERY wrapper layer (`fn`, `fn.__wrapped__`, ...) without discarding outer
    `@functools.wraps` wrappers, skipping only stdlib `contextlib` decorators."""
    if fn is None:
        return []
    layers: list[tuple[str | None, Any]] = []
    seen_ids: set[int] = set()
    seen_qns: set[str] = set()
    cur: Any = fn
    while cur is not None and id(cur) not in seen_ids:
        seen_ids.add(id(cur))
        target = cur.func if isinstance(cur, functools.partial) else cur
        qn = _single_callable_qualname(target)
        is_stdlib_wrapper = bool(qn and qn.startswith("contextlib."))
        if not is_stdlib_wrapper:
            if qn is None or qn not in seen_qns:
                if qn is not None:
                    seen_qns.add(qn)
                layers.append((qn, target))
        # Also handle callable instances whose `__call__` itself is wrapped
        if (
            not inspect.isfunction(target)
            and not inspect.ismethod(target)
            and not inspect.isclass(target)
            and callable(target)
            and hasattr(target, "__call__")
            and getattr(type(target), "__module__", "") != "builtins"
        ):
            call_attr = getattr(target, "__call__", None)
            if call_attr is not None and hasattr(call_attr, "__wrapped__"):
                for sub_qn, sub_obj in _callable_layer_qualnames(call_attr):
                    if sub_qn is None or sub_qn not in seen_qns:
                        if sub_qn is not None:
                            seen_qns.add(sub_qn)
                        layers.append((sub_qn, sub_obj))
        nxt = getattr(target, "__wrapped__", None)
        if nxt is None and isinstance(target, contextlib._GeneratorContextManager):
            nxt = getattr(target, "func", None)
        elif nxt is None and isinstance(target, contextlib._AsyncGeneratorContextManager):
            nxt = getattr(target, "func", None)
        cur = nxt
    return layers


def _endpoint_qualname(endpoint: Any) -> str | None:
    if endpoint is None:
        return None
    unwrapped = inspect.unwrap(endpoint)
    qn = _single_callable_qualname(unwrapped)
    if qn:
        return qn
    cls = type(unwrapped)
    c_mod = getattr(cls, "__module__", None)
    c_qual = getattr(cls, "__qualname__", None)
    if c_mod and c_qual and callable(unwrapped):
        return f"{c_mod}.{c_qual}.__call__"
    return None


def _route_verbs(route: Any) -> list[str]:
    raw = getattr(route, "methods", None)
    if not raw:
        return ["WS"]
    methods = set(raw)
    return sorted(methods - {"HEAD", "OPTIONS"} or methods)


def resolve_app_routes(
    target_app: FastAPI,
    *,
    allow_static_assets: bool = True,
) -> tuple[list[ResolvedRoute], list[str]]:
    """Enumerate EVERY served route on `target_app` and fail-closed unclassifiable shapes."""
    rows: list[ResolvedRoute] = []
    unknown: list[str] = []
    seen: set[int] = set()

    def take(route: Any, mount: str) -> None:
        if id(route) in seen:
            return
        seen.add(id(route))

        if hasattr(route, "effective_candidates"):
            for kid in (
                list(route.effective_candidates())
                + list(route.effective_low_priority_routes())
            ):
                take(kid, mount)
            return

        if isinstance(route, Host):
            host_label = getattr(route, "host", "") or "<host>"
            sub = getattr(route, "routes", None) or []
            mounted_app = getattr(route, "app", None)
            if not sub and mounted_app is not None:
                unknown.append(
                    f"{mount}[host:{host_label}]: opaque Host ({type(route).__name__} over "
                    f"{type(mounted_app).__name__}) cannot be statically enumerated"
                )
                return
            for kid in sub:
                take(kid, f"{mount}[host:{host_label}]")
            return

        path = mount + (getattr(route, "path", "") or "")
        shape = type(route).__name__
        dep = getattr(route, "dependant", None)

        if dep is not None:
            ep = getattr(route, "endpoint", None)
            eq = _endpoint_qualname(ep)
            for verb in _route_verbs(route):
                rows.append(
                    ResolvedRoute(
                        method=verb,
                        path=path,
                        key=f"{verb} {path}",
                        route_type=shape,
                        endpoint=ep,
                        endpoint_qualname=eq,
                        dependant=dep,
                        route_obj=route,
                    )
                )
            return

        if isinstance(route, Mount) or getattr(route, "routes", None) is not None:
            sub = getattr(route, "routes", None) or []
            mounted_app = getattr(route, "app", None)
            if not sub and mounted_app is not None:
                if (
                    allow_static_assets
                    and path == "/assets"
                    and isinstance(mounted_app, StaticFiles)
                    and not getattr(mounted_app, "html", False)
                ):
                    return
                unknown.append(
                    f"{path or '<root>'}: opaque Mount ({shape} over "
                    f"{type(mounted_app).__name__}) cannot be statically enumerated"
                )
                return
            for kid in sub:
                take(kid, path)
            return

        if getattr(route, "path", None) is not None:
            ep = getattr(route, "endpoint", None)
            eq = _endpoint_qualname(ep)
            for verb in _route_verbs(route):
                rows.append(
                    ResolvedRoute(
                        method=verb,
                        path=path,
                        key=f"{verb} {path}",
                        route_type=shape,
                        endpoint=ep,
                        endpoint_qualname=eq,
                        dependant=None,
                        route_obj=route,
                    )
                )
            return

        unknown.append(f"{shape}: route has no path, routes, or effective_candidates")

    for route in target_app.routes:
        take(route, "")
    return rows, unknown


def iter_dependant_tree(dependant: Any) -> list[Any]:
    """Return all `Dependant` nodes in BFS order (root + all nested dependencies)."""
    if dependant is None:
        return []
    out: list[Any] = []
    seen: set[int] = set()
    queue: deque[Any] = deque([dependant])
    while queue:
        node = queue.popleft()
        if id(node) in seen:
            continue
        seen.add(id(node))
        out.append(node)
        for sub in getattr(node, "dependencies", ()) or ():
            queue.append(sub)
    return out


def dependant_callables(dependant: Any) -> list[tuple[str | None, Any]]:
    """Return every dependency callable layer `(qualname, fn)` in FastAPI's resolved `Dependant` tree."""
    if dependant is None:
        return []
    out: list[tuple[str | None, Any]] = []
    for node in iter_dependant_tree(dependant)[1:]:
        call = getattr(node, "call", None)
        if call is not None:
            layers = _callable_layer_qualnames(call)
            if layers:
                out.extend(layers)
            else:
                out.append((_endpoint_qualname(call), call))
    return out


def has_operator_dependency(dependant: Any) -> bool:
    """True iff `require_operator` is wired anywhere in the route's resolved `Dependant` tree."""
    return any(fn is require_operator for _qn, fn in dependant_callables(dependant))


# ── SQL Comment Stripping & Statement Parser ─────────────────────────────────
def _strip_sql_comments(text: str) -> str:
    """Strip `-- ...` and nested `/* ... */` SQL comments while preserving
    PostgreSQL `'...'`, `E'...'` backslash escapes, `"..."`, and `$tag$...$tag$` literals."""
    out: list[str] = []
    i = 0
    n = len(text)
    in_single = False
    in_escape_single = False
    in_double = False
    dollar_tag: str | None = None
    block_depth = 0

    while i < n:
        ch = text[i]
        nxt = text[i + 1] if i + 1 < n else ""
        if block_depth > 0:
            if ch == "/" and nxt == "*":
                block_depth += 1
                i += 2
            elif ch == "*" and nxt == "/":
                block_depth -= 1
                i += 2
                if block_depth == 0:
                    out.append(" ")
            else:
                i += 1
            continue
        if dollar_tag is not None:
            if text.startswith(dollar_tag, i):
                out.append(dollar_tag)
                i += len(dollar_tag)
                dollar_tag = None
            else:
                out.append(ch)
                i += 1
            continue
        if in_escape_single:
            out.append(ch)
            if ch == "\\" and i + 1 < n:
                out.append(nxt)
                i += 2
            elif ch == "'" and nxt == "'":
                out.append(nxt)
                i += 2
            elif ch == "'":
                in_escape_single = False
                i += 1
            else:
                i += 1
            continue
        if in_single:
            out.append(ch)
            if ch == "'" and nxt == "'":
                out.append(nxt)
                i += 2
            elif ch == "'":
                in_single = False
                i += 1
            else:
                i += 1
            continue
        if in_double:
            out.append(ch)
            if ch == '"' and nxt == '"':
                out.append(nxt)
                i += 2
            elif ch == '"':
                in_double = False
                i += 1
            else:
                i += 1
            continue
        if ch == "-" and nxt == "-":
            i += 2
            while i < n and text[i] != "\n":
                i += 1
            out.append(" ")
            continue
        if ch == "/" and nxt == "*":
            block_depth = 1
            i += 2
            continue
        if ch in ("E", "e") and nxt == "'" and (
            i == 0 or not (text[i - 1].isalnum() or text[i - 1] == "_")
        ):
            in_escape_single = True
            out.append(ch)
            out.append(nxt)
            i += 2
            continue
        if ch == "$":
            m_tag = _SQL_DOLLAR_TAG_RE.match(text, i)
            if m_tag:
                dollar_tag = m_tag.group(0)
                out.append(dollar_tag)
                i = m_tag.end()
                continue
        if ch == "'":
            in_single = True
            out.append(ch)
            i += 1
            continue
        if ch == '"':
            in_double = True
            out.append(ch)
            i += 1
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def _split_top_level(text: str, sep: str = ",") -> list[str]:
    """Split `text` on `sep` outside parentheses and PG string/identifier literals."""
    parts: list[str] = []
    cur: list[str] = []
    depth = 0
    in_single = False
    in_escape_single = False
    in_double = False
    dollar_tag: str | None = None
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        nxt = text[i + 1] if i + 1 < n else ""
        if dollar_tag is not None:
            if text.startswith(dollar_tag, i):
                cur.append(dollar_tag)
                i += len(dollar_tag)
                dollar_tag = None
            else:
                cur.append(ch)
                i += 1
            continue
        if in_escape_single:
            cur.append(ch)
            if ch == "\\" and i + 1 < n:
                cur.append(nxt)
                i += 2
                continue
            if ch == "'" and nxt == "'":
                cur.append(nxt)
                i += 2
                continue
            if ch == "'":
                in_escape_single = False
            i += 1
            continue
        if in_single:
            cur.append(ch)
            if ch == "'" and nxt == "'":
                cur.append("'")
                i += 2
                continue
            if ch == "'":
                in_single = False
            i += 1
            continue
        if in_double:
            cur.append(ch)
            if ch == '"' and nxt == '"':
                cur.append('"')
                i += 2
                continue
            if ch == '"':
                in_double = False
            i += 1
            continue
        if ch in ("E", "e") and nxt == "'" and (
            i == 0 or not (text[i - 1].isalnum() or text[i - 1] == "_")
        ):
            in_escape_single = True
            cur.append(ch)
            cur.append(nxt)
            i += 2
            continue
        if ch == "$":
            m_tag = _SQL_DOLLAR_TAG_RE.match(text, i)
            if m_tag:
                dollar_tag = m_tag.group(0)
                cur.append(dollar_tag)
                i = m_tag.end()
                continue
        if ch == "'":
            in_single = True
            cur.append(ch)
        elif ch == '"':
            in_double = True
            cur.append(ch)
        elif ch == "(":
            depth += 1
            cur.append(ch)
        elif ch == ")" and depth > 0:
            depth -= 1
            cur.append(ch)
        elif ch == sep and depth == 0:
            parts.append("".join(cur))
            cur = []
        else:
            cur.append(ch)
        i += 1
    if cur:
        parts.append("".join(cur))
    return parts


def _extract_set_clause(sql_tail: str) -> str:
    """Extract the `SET ...` assignment list up to top-level WHERE/FROM/RETURNING/;."""
    depth = 0
    in_single = False
    in_escape_single = False
    in_double = False
    dollar_tag: str | None = None
    i = 0
    n = len(sql_tail)
    stop_re = re.compile(r"\b(?:WHERE|FROM|RETURNING)\b", re.IGNORECASE)
    while i < n:
        ch = sql_tail[i]
        nxt = sql_tail[i + 1] if i + 1 < n else ""
        if dollar_tag is not None:
            if sql_tail.startswith(dollar_tag, i):
                i += len(dollar_tag)
                dollar_tag = None
            else:
                i += 1
            continue
        if in_escape_single:
            if ch == "\\" and i + 1 < n:
                i += 2
                continue
            if ch == "'" and nxt == "'":
                i += 2
                continue
            if ch == "'":
                in_escape_single = False
            i += 1
            continue
        if in_single:
            if ch == "'" and nxt == "'":
                i += 2
                continue
            if ch == "'":
                in_single = False
            i += 1
            continue
        if in_double:
            if ch == '"' and nxt == '"':
                i += 2
                continue
            if ch == '"':
                in_double = False
            i += 1
            continue
        if ch in ("E", "e") and nxt == "'" and (
            i == 0 or not (sql_tail[i - 1].isalnum() or sql_tail[i - 1] == "_")
        ):
            in_escape_single = True
            i += 2
            continue
        if ch == "$":
            m_tag = _SQL_DOLLAR_TAG_RE.match(sql_tail, i)
            if m_tag:
                dollar_tag = m_tag.group(0)
                i = m_tag.end()
                continue
        if ch == "'":
            in_single = True
        elif ch == '"':
            in_double = True
        elif ch == "(":
            depth += 1
        elif ch == ")" and depth > 0:
            depth -= 1
        elif depth == 0:
            if ch == ";":
                return sql_tail[:i]
            m = stop_re.match(sql_tail, i)
            if m and (i == 0 or not (sql_tail[i - 1].isalnum() or sql_tail[i - 1] == "_")):
                return sql_tail[:i]
        i += 1
    return sql_tail


def _extract_do_bodies(cleaned: str) -> list[str]:
    """Extract string / dollar-quoted bodies from PostgreSQL `DO [LANGUAGE ...] ...` blocks."""
    bodies: list[str] = []
    n = len(cleaned)
    for m_do in _SQL_DO_BLOCK_RE.finditer(cleaned):
        pos = m_do.end()
        if pos >= n:
            continue
        m_tag = _SQL_DOLLAR_TAG_RE.match(cleaned, pos)
        if m_tag:
            tag = m_tag.group(0)
            end_idx = cleaned.find(tag, m_tag.end())
            if end_idx != -1:
                bodies.append(cleaned[m_tag.end() : end_idx])
            else:
                bodies.append(cleaned[m_tag.end() :])
            continue
        if cleaned[pos] in ("E", "e") and pos + 1 < n and cleaned[pos + 1] == "'":
            i = pos + 2
            buf: list[str] = []
            while i < n:
                ch = cleaned[i]
                nxt = cleaned[i + 1] if i + 1 < n else ""
                if ch == "\\" and i + 1 < n:
                    buf.append(nxt)
                    i += 2
                elif ch == "'" and nxt == "'":
                    buf.append("'")
                    i += 2
                elif ch == "'":
                    break
                else:
                    buf.append(ch)
                    i += 1
            bodies.append("".join(buf))
            continue
        if cleaned[pos] == "'":
            i = pos + 1
            buf = []
            while i < n:
                ch = cleaned[i]
                nxt = cleaned[i + 1] if i + 1 < n else ""
                if ch == "'" and nxt == "'":
                    buf.append("'")
                    i += 2
                elif ch == "'":
                    break
                else:
                    buf.append(ch)
                    i += 1
            bodies.append("".join(buf))
    return bodies


def _inspect_cards_set_clause(
    set_clause: str,
    card_state_mutations: set[str],
) -> None:
    """Fail-closed inspection of EVERY column assignment on `spine.cards`.
    ONLY exact literal `overlay = 'engaged'` / `overlay = 'contact_attempted'` are permitted."""
    for assign_item in _split_top_level(set_clause, ","):
        if "=" not in assign_item:
            continue
        lhs, rhs = assign_item.split("=", 1)
        lhs_clean = lhs.strip()
        rhs_clean = rhs.strip()
        if lhs_clean.startswith("(") and lhs_clean.endswith(")"):
            cols = [c.strip().strip('"').lower() for c in lhs_clean[1:-1].split(",")]
            if (
                rhs_clean.startswith("(")
                and rhs_clean.endswith(")")
                and not re.search(r"\bSELECT\b", rhs_clean, re.IGNORECASE)
            ):
                parsed_rhs = _split_top_level(rhs_clean[1:-1], ",")
                rhs_vals = (
                    parsed_rhs if len(parsed_rhs) == len(cols) else ["<expr>"] * len(cols)
                )
            else:
                rhs_vals = ["<expr>"] * len(cols)
        else:
            cols = [lhs_clean.strip('"').lower()]
            rhs_vals = [rhs_clean]
        for col, val in itertools.zip_longest(cols, rhs_vals, fillvalue="<expr>"):
            if not col:
                continue
            if col == "overlay" and val.strip().lower() in _LAWFUL_OUTSIDE_OVERLAY_VALUES:
                continue
            card_state_mutations.add(f"card_state_mutation:{col}")


def _extract_dollar_quoted_bodies(cleaned: str) -> list[str]:
    """Extract all `$tag$ ... $tag$` dollar-quoted bodies from a statement."""
    bodies: list[str] = []
    i = 0
    n = len(cleaned)
    while i < n:
        if cleaned[i] == "$":
            m_tag = _SQL_DOLLAR_TAG_RE.match(cleaned, i)
            if m_tag:
                tag = m_tag.group(0)
                end_idx = cleaned.find(tag, m_tag.end())
                if end_idx != -1:
                    bodies.append(cleaned[m_tag.end() : end_idx])
                    i = end_idx + len(tag)
                    continue
                bodies.append(cleaned[m_tag.end() :])
                break
        i += 1
    return bodies


_SQL_FAST_KEYWORDS = (
    "insert", "update", "delete", "merge", "truncate", "copy",
    "create", "alter", "drop", "grant", "revoke", "call",
    "execute", "set", "do", "u&",
)


def _extract_sql_from_string(
    text: str,
    sql_writes: set[tuple[str, str]],
    card_state_mutations: set[str],
    *,
    _depth: int = 0,
) -> None:
    if _depth > 3 or len(text) < 4:
        return
    low = text.lower()
    if not any(kw in low for kw in _SQL_FAST_KEYWORDS):
        return
    cleaned = _strip_sql_comments(text)

    # Split into top-level SQL statements using the quote-aware splitter so `;`
    # inside string literals (e.g. `'a;b'`) NEVER splits or truncates a statement!
    for stmt in _split_top_level(cleaned, ";"):
        if not stmt.strip():
            continue

        if _SQL_SEARCH_PATH_RE.search(stmt):
            sql_writes.add(("SET_SEARCH_PATH", "sql:search_path_mutation"))
        if _SQL_SET_CONFIG_CALL_RE.search(stmt) and not _SQL_LAWFUL_SET_CONFIG_STMT_RE.match(stmt):
            sql_writes.add(("SET_SEARCH_PATH", "sql:search_path_mutation"))
        if _SQL_UNICODE_IDENT_RE.search(stmt):
            sql_writes.add(("DYNAMIC_WRITE", "sql:unicode_escape_ident"))

        # Inspect PostgreSQL `DO $$ ... $$` / `DO '...'` procedural blocks recursively
        for do_body in _extract_do_bodies(stmt):
            do_clean = _strip_sql_comments(do_body)
            if re.search(r"\bEXECUTE\b", do_clean, re.IGNORECASE):
                sql_writes.add(("DYNAMIC_WRITE", "sql:do_execute"))
            _extract_sql_from_string(
                do_clean, sql_writes, card_state_mutations, _depth=_depth + 1
            )

        if _SQL_DDL_RE.search(stmt):
            sql_writes.add(("DDL", "sql:ddl_statement"))
        if _SQL_CREATE_ROUTINE_RE.search(stmt):
            for fn_body in _extract_dollar_quoted_bodies(stmt):
                fn_clean = _strip_sql_comments(fn_body)
                if re.search(r"\bEXECUTE\b", fn_clean, re.IGNORECASE):
                    sql_writes.add(("DYNAMIC_WRITE", "sql:do_execute"))
                _extract_sql_from_string(
                    fn_clean, sql_writes, card_state_mutations, _depth=_depth + 1
                )

        if _SQL_CALL_STMT_RE.search(stmt):
            sql_writes.add(("CALL", "sql:proc_call"))
        if _SQL_EXECUTE_STMT_RE.search(stmt):
            sql_writes.add(("EXECUTE", "sql:prepared_execute"))

        for m in _SQL_WRITE_QUAL_RE.finditer(stmt):
            verb = m.group(1).upper().split()[0]
            schema = m.group(2).strip('"').lower()
            table = m.group(3).strip('"').lower()
            sql_writes.add((verb, f"{schema}.{table}"))

        for m in _SQL_COPY_QUAL_RE.finditer(stmt):
            schema = m.group(1).strip('"').lower()
            table = m.group(2).strip('"').lower()
            sql_writes.add(("COPY", f"{schema}.{table}"))

        if _SQL_COPY_PROGRAM_RE.search(stmt):
            sql_writes.add(("COPY", "sql:copy_program"))

        # Fail-closed unqualified SQL writes across ALL table names (not a hardcoded allowlist)
        for verb, regex in (
            ("INSERT", _SQL_INSERT_UNQUAL_RE),
            ("UPDATE", _SQL_UPDATE_UNQUAL_RE),
            ("DELETE", _SQL_DELETE_UNQUAL_RE),
            ("MERGE", _SQL_MERGE_UNQUAL_RE),
            ("TRUNCATE", _SQL_TRUNCATE_UNQUAL_RE),
            ("COPY", _SQL_COPY_UNQUAL_RE),
        ):
            for m in regex.finditer(stmt):
                table = m.group(1).strip('"').lower()
                if table in _SQL_KEYWORDS_NOT_TABLES:
                    continue
                sql_writes.add((verb, f"unqualified.{table}"))

        if _SQL_DYNAMIC_TABLE_RE.search(stmt):
            sql_writes.add(("DYNAMIC_WRITE", "sql:dynamic_table"))

        # Fail-closed inspection of EVERY column assignment inside `UPDATE spine.cards ... SET ...`
        # AND `INSERT INTO spine.cards ... ON CONFLICT ... DO UPDATE SET ...`.
        for m_upd in _SQL_CARDS_UPDATE_RE.finditer(stmt):
            set_clause = _extract_set_clause(stmt[m_upd.end() :])
            _inspect_cards_set_clause(set_clause, card_state_mutations)

        for m_ups in _SQL_CARDS_UPSERT_RE.finditer(stmt):
            set_clause = _extract_set_clause(stmt[m_ups.end() :])
            _inspect_cards_set_clause(set_clause, card_state_mutations)


# ── Whole-Package AST Call-Graph & SQL-Sink Analyzer ─────────────────────────
@dataclass(frozen=True)
class ReachHit:
    sink: str
    category: str
    chain: tuple[str, ...]


@dataclass
class FunctionInfo:
    qualname: str
    module: str
    lineno: int
    calls: set[str]
    sql_writes: set[tuple[str, str]]
    card_state_mutations: set[str]
    forbidden_primitives: set[str]
    outbound_http_sinks: set[str]
    request_raw_reads: set[str]
    request_param_names: set[str]
    node: ast.FunctionDef | ast.AsyncFunctionDef


def _module_name_for_path(py_path: pathlib.Path, root: pathlib.Path) -> str:
    rel = py_path.relative_to(root.parents[1])
    parts = list(rel.with_suffix("").parts)
    if parts and parts[-1] == "__init__":
        parts = parts[:-1]
    return ".".join(parts)


def _docstring_nodes(tree: ast.AST) -> set[int]:
    ids: set[int] = set()
    for node in ast.walk(tree):
        if isinstance(
            node,
            (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef),
        ):
            if (
                node.body
                and isinstance(node.body[0], ast.Expr)
                and isinstance(node.body[0].value, ast.Constant)
                and isinstance(node.body[0].value.value, str)
            ):
                ids.add(id(node.body[0].value))
    return ids


def _cap_strs(items: set[str], limit: int = 16) -> set[str]:
    if len(items) <= limit:
        return items
    return set(sorted(items)[:limit])


def _eval_str_exprs(
    node: ast.AST,
    const_map: dict[str, set[str]],
    doc_ids: set[int],
    cross_const_lookup: Any = None,
    str_container_lookup: Any = None,
    call_const_lookup: Any = None,
    *,
    _depth: int = 0,
) -> set[str]:
    """Multi-value static string reconstruction supporting literals, +, %, f-strings, join,
    format/replace, sql.SQL/Identifier/Composed, subscripts, class/module attrs, and helper calls."""
    if id(node) in doc_ids or _depth > 8:
        return set()
    if isinstance(node, ast.Constant):
        if isinstance(node.value, str):
            return {node.value}
        if isinstance(node.value, bytes):
            return {node.value.decode("latin-1")}
        return set()
    if isinstance(node, ast.IfExp):
        out_if = _eval_str_exprs(
            node.body, const_map, doc_ids, cross_const_lookup,
            str_container_lookup, call_const_lookup, _depth=_depth + 1,
        )
        out_if |= _eval_str_exprs(
            node.orelse, const_map, doc_ids, cross_const_lookup,
            str_container_lookup, call_const_lookup, _depth=_depth + 1,
        )
        return _cap_strs(out_if)
    if isinstance(node, ast.Name):
        out: set[str] = set(const_map.get(node.id, ()))
        if cross_const_lookup is not None:
            out |= cross_const_lookup(node)
        return _cap_strs(out)
    if isinstance(node, ast.Attribute):
        if cross_const_lookup is not None:
            return _cap_strs(cross_const_lookup(node))
        return set()
    if isinstance(node, ast.Subscript):
        out = set()
        if isinstance(node.value, (ast.List, ast.Tuple, ast.Set)):
            for el in node.value.elts:
                out |= _eval_str_exprs(
                    el, const_map, doc_ids, cross_const_lookup,
                    str_container_lookup, call_const_lookup, _depth=_depth + 1,
                )
        elif isinstance(node.value, ast.Dict):
            for v in node.value.values:
                if v is not None:
                    out |= _eval_str_exprs(
                        v, const_map, doc_ids, cross_const_lookup,
                        str_container_lookup, call_const_lookup, _depth=_depth + 1,
                    )
        if str_container_lookup is not None:
            out |= str_container_lookup(node.value)
        return _cap_strs(out)
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        lefts = _eval_str_exprs(
            node.left, const_map, doc_ids, cross_const_lookup,
            str_container_lookup, call_const_lookup, _depth=_depth + 1,
        )
        rights = _eval_str_exprs(
            node.right, const_map, doc_ids, cross_const_lookup,
            str_container_lookup, call_const_lookup, _depth=_depth + 1,
        )
        if not lefts and not rights:
            return set()
        l_vals = lefts or {"{expr}"}
        r_vals = rights or {"{expr}"}
        out = {lv + rv for lv in l_vals for rv in r_vals}
        return _cap_strs(out)
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mod):
        tmpls = _eval_str_exprs(
            node.left, const_map, doc_ids, cross_const_lookup,
            str_container_lookup, call_const_lookup, _depth=_depth + 1,
        )
        if not tmpls:
            return set()
        out = set()
        for tmpl in tmpls:
            if isinstance(node.right, (ast.Tuple, ast.List)):
                vals = []
                for el in node.right.elts:
                    sub_v = _eval_str_exprs(
                        el, const_map, doc_ids, cross_const_lookup,
                        str_container_lookup, call_const_lookup, _depth=_depth + 1,
                    )
                    vals.append(next(iter(sorted(sub_v))) if sub_v else "{expr}")
                try:
                    out.add(tmpl % tuple(vals))
                except (TypeError, ValueError):
                    out.add(re.sub(r"%(?:\([^)]+\))?[srdf]", "{expr}", tmpl))
            else:
                rhs_vals = _eval_str_exprs(
                    node.right, const_map, doc_ids, cross_const_lookup,
                    str_container_lookup, call_const_lookup, _depth=_depth + 1,
                )
                if rhs_vals:
                    for rv in rhs_vals:
                        try:
                            out.add(tmpl % rv)
                        except (TypeError, ValueError):
                            out.add(re.sub(r"%(?:\([^)]+\))?[srdf]", "{expr}", tmpl))
                else:
                    out.add(re.sub(r"%(?:\([^)]+\))?[srdf]", "{expr}", tmpl))
        return _cap_strs(out)
    if isinstance(node, ast.JoinedStr):
        acc: list[str] = [""]
        for val in node.values:
            if isinstance(val, ast.Constant) and isinstance(val.value, str):
                acc = [a + val.value for a in acc]
            elif isinstance(val, ast.FormattedValue):
                subs = _eval_str_exprs(
                    val.value, const_map, doc_ids, cross_const_lookup,
                    str_container_lookup, call_const_lookup, _depth=_depth + 1,
                )
                choices = sorted(subs) if subs else ["{expr}"]
                acc = [a + c for a in acc for c in choices][:16]
        return set(acc)
    if isinstance(node, ast.Call):
        out = set()
        if isinstance(node.func, ast.Attribute):
            if node.func.attr == "join" and len(node.args) == 1:
                seps = _eval_str_exprs(
                    node.func.value, const_map, doc_ids, cross_const_lookup,
                    str_container_lookup, call_const_lookup, _depth=_depth + 1,
                )
                arg = node.args[0]
                if seps and isinstance(arg, (ast.List, ast.Tuple)):
                    piece_choices = []
                    for el in arg.elts:
                        sub_v = _eval_str_exprs(
                            el, const_map, doc_ids, cross_const_lookup,
                            str_container_lookup, call_const_lookup, _depth=_depth + 1,
                        )
                        piece_choices.append(sorted(sub_v) if sub_v else ["{expr}"])
                    for sep in seps:
                        combos: list[str] = [""]
                        for idx_p, choices in enumerate(piece_choices):
                            combos = [
                                (c + (sep if idx_p > 0 else "") + ch)
                                for c in combos
                                for ch in choices
                            ][:16]
                        out.update(combos)
                    return _cap_strs(out)
            if node.func.attr in ("replace", "format", "decode", "encode"):
                base_strs = _eval_str_exprs(
                    node.func.value, const_map, doc_ids, cross_const_lookup,
                    str_container_lookup, call_const_lookup, _depth=_depth + 1,
                )
                if base_strs and node.func.attr == "format":
                    fmt_args = []
                    for a in node.args:
                        av = _eval_str_exprs(
                            a, const_map, doc_ids, cross_const_lookup,
                            str_container_lookup, call_const_lookup, _depth=_depth + 1,
                        )
                        fmt_args.append(next(iter(sorted(av))) if av else "{expr}")
                    fmt_kw = {}
                    for kw in node.keywords:
                        if kw.arg:
                            kv = _eval_str_exprs(
                                kw.value, const_map, doc_ids, cross_const_lookup,
                                str_container_lookup, call_const_lookup, _depth=_depth + 1,
                            )
                            fmt_kw[kw.arg] = next(iter(sorted(kv))) if kv else "{expr}"
                    for b in base_strs:
                        try:
                            out.add(b.format(*fmt_args, **fmt_kw))
                        except (KeyError, IndexError, ValueError):
                            out.add(b)
                    return _cap_strs(out)
                return _cap_strs(base_strs)
            if node.func.attr in ("SQL", "Identifier") and node.args:
                part_lists = []
                for a in node.args:
                    av = _eval_str_exprs(
                        a, const_map, doc_ids, cross_const_lookup,
                        str_container_lookup, call_const_lookup, _depth=_depth + 1,
                    )
                    part_lists.append(sorted(av) if av else ["{expr}"])
                if node.func.attr == "Identifier":
                    combos = [""]
                    for idx_p, choices in enumerate(part_lists):
                        combos = [
                            (c + ("." if idx_p > 0 else "") + ch)
                            for c in combos
                            for ch in choices
                        ][:16]
                    return set(combos)
                return set(part_lists[0])
            if node.func.attr == "Composed" and node.args:
                arg = node.args[0]
                if isinstance(arg, (ast.List, ast.Tuple)):
                    combos = [""]
                    for el in arg.elts:
                        ev = _eval_str_exprs(
                            el, const_map, doc_ids, cross_const_lookup,
                            str_container_lookup, call_const_lookup, _depth=_depth + 1,
                        )
                        choices = sorted(ev) if ev else ["{expr}"]
                        combos = [c + ch for c in combos for ch in choices][:16]
                    return set(combos)
            if node.func.attr == "get" and str_container_lookup is not None:
                # Handle `SQL_MAP.get("k")`
                got = str_container_lookup(node.func.value)
                if got:
                    out |= got
        elif isinstance(node.func, ast.Name) and node.func.id in ("SQL", "Identifier", "Composed"):
            if node.func.id == "Composed" and node.args and isinstance(node.args[0], (ast.List, ast.Tuple)):
                combos = [""]
                for el in node.args[0].elts:
                    ev = _eval_str_exprs(
                        el, const_map, doc_ids, cross_const_lookup,
                        str_container_lookup, call_const_lookup, _depth=_depth + 1,
                    )
                    choices = sorted(ev) if ev else ["{expr}"]
                    combos = [c + ch for c in combos for ch in choices][:16]
                return set(combos)
            if node.args:
                part_lists = []
                for a in node.args:
                    av = _eval_str_exprs(
                        a, const_map, doc_ids, cross_const_lookup,
                        str_container_lookup, call_const_lookup, _depth=_depth + 1,
                    )
                    part_lists.append(sorted(av) if av else ["{expr}"])
                if node.func.id == "Identifier":
                    combos = [""]
                    for idx_p, choices in enumerate(part_lists):
                        combos = [
                            (c + ("." if idx_p > 0 else "") + ch)
                            for c in combos
                            for ch in choices
                        ][:16]
                    return set(combos)
                return set(part_lists[0])
        if call_const_lookup is not None:
            out |= call_const_lookup(node)
        return _cap_strs(out)
    return set()


def _dotted_name(node: ast.AST) -> list[str] | None:
    parts: list[str] = []
    cur = node
    while isinstance(cur, ast.Attribute):
        parts.append(cur.attr)
        cur = cur.value
    if isinstance(cur, ast.Name):
        parts.append(cur.id)
        parts.reverse()
        return parts
    return None


def _resolve_import_from(
    current_module: str,
    is_pkg_init: bool,
    module: str | None,
    level: int,
) -> str:
    if level == 0:
        return module or ""
    pkg_parts = current_module.split(".") if is_pkg_init else current_module.split(".")[:-1]
    up = level - 1
    if up > len(pkg_parts):
        base: list[str] = []
    else:
        base = pkg_parts[: len(pkg_parts) - up] if up else list(pkg_parts)
    if module:
        base.extend(module.split("."))
    return ".".join(base)


def _is_outbound_http_or_llm(sym: str) -> bool:
    # Pure RFC 2616 Accept-header parser in stdlib `urllib.request` (no network I/O).
    if sym == "urllib.request.parse_http_list" or sym.startswith("urllib.request.parse_http_list."):
        return False
    if sym in OUTBOUND_HTTP_OR_LLM_EXACT:
        return True
    return any(sym.startswith(prefix) for prefix in OUTBOUND_HTTP_OR_LLM_PREFIXES)


def _is_forbidden_module_symbol(sym: str, imported_roots: set[str]) -> bool:
    if sym in FORBIDDEN_QUALIFIED_CALLS or sym in FORBIDDEN_CALL_NAMES:
        return True
    if sym in FORBIDDEN_MODULE_EXACT or any(
        sym.startswith(prefix) for prefix in FORBIDDEN_MODULE_PREFIXES
    ):
        root = sym.split(".", 1)[0]
        return root in imported_roots
    return False


_GENERIC_BUILTIN_TYPES = frozenset({
    "str", "int", "float", "bool", "bytes", "None", "Any", "object",
    "dict", "list", "set", "tuple", "frozenset",
    "typing.Any", "typing.Optional", "typing.Union", "typing.List",
    "typing.Dict", "typing.Set", "typing.Tuple", "typing.Sequence",
    "typing.Mapping", "typing.Annotated",
})


def _iter_own_nodes(fn_node: ast.FunctionDef | ast.AsyncFunctionDef) -> list[ast.AST]:
    """Yield AST nodes belonging directly to `fn_node` (stopping at nested def/class bodies)."""
    out: list[ast.AST] = []
    stack: list[ast.AST] = list(fn_node.body)
    while stack:
        cur = stack.pop()
        out.append(cur)
        if isinstance(cur, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        for child in ast.iter_child_nodes(cur):
            stack.append(child)
    return out


class SpineCallGraph:
    """Whole-package AST call-graph & fail-closed SQL-sink analyzer for `packages/spine/`."""

    def __init__(self, module_sources: dict[str, tuple[str, bool]]) -> None:
        self.module_sources = module_sources
        self.functions: dict[str, FunctionInfo] = {}
        self.module_exports: dict[str, dict[str, set[str]]] = {}
        self.module_consts: dict[str, dict[str, set[str]]] = {}
        self.module_containers: dict[str, dict[str, set[str]]] = {}
        self.module_str_containers: dict[str, dict[str, set[str]]] = {}
        self.module_routers: dict[str, set[str]] = {}
        self.module_imported_roots: dict[str, set[str]] = {}
        self.class_bases: dict[str, list[str]] = {}
        self.class_methods: dict[str, dict[str, str]] = {}
        self.class_properties: dict[str, set[str]] = {}
        self.class_attr_types: dict[str, dict[str, set[str]]] = {}
        self.class_consts: dict[str, dict[str, set[str]]] = {}
        self.function_return_types: dict[str, set[str]] = {}
        self.function_return_consts: dict[str, set[str]] = {}
        self.function_param_types: dict[str, dict[int | str, set[str]]] = {}
        self.function_param_consts: dict[str, dict[int | str, set[str]]] = {}
        self._trees: dict[str, ast.Module] = {}
        self._build()

    @classmethod
    def from_package_tree(
        cls,
        spine_root: pathlib.Path = SPINE_ROOT,
        extra_modules: dict[str, str] | None = None,
    ) -> "SpineCallGraph":
        sources: dict[str, tuple[str, bool]] = {}
        for py_path in sorted(spine_root.rglob("*.py")):
            if "tests" in py_path.parts or "__pycache__" in py_path.parts:
                continue
            mod_name = _module_name_for_path(py_path, spine_root)
            is_pkg = py_path.name == "__init__.py"
            sources[mod_name] = (py_path.read_text(encoding="utf-8"), is_pkg)
        if extra_modules:
            for mod_name, src in extra_modules.items():
                sources[mod_name] = (src, False)
        return cls(sources)

    def with_extra_modules(self, extra_modules: dict[str, str]) -> "SpineCallGraph":
        """Clone this parsed call graph with virtual overlay modules."""
        clone = SpineCallGraph.__new__(SpineCallGraph)
        clone.module_sources = dict(self.module_sources)
        clone.functions = dict(self.functions)
        clone.module_exports = {
            k: {ek: set(ev) for ek, ev in v.items()}
            for k, v in self.module_exports.items()
        }
        clone.module_consts = {
            k: {ck: set(cv) for ck, cv in v.items()}
            for k, v in self.module_consts.items()
        }
        clone.module_containers = {
            k: {ck: set(cv) for ck, cv in v.items()}
            for k, v in self.module_containers.items()
        }
        clone.module_str_containers = {
            k: {ck: set(cv) for ck, cv in v.items()}
            for k, v in self.module_str_containers.items()
        }
        clone.module_routers = {k: set(v) for k, v in self.module_routers.items()}
        clone.module_imported_roots = {
            k: set(v) for k, v in self.module_imported_roots.items()
        }
        clone.class_bases = {k: list(v) for k, v in self.class_bases.items()}
        clone.class_methods = {k: dict(v) for k, v in self.class_methods.items()}
        clone.class_properties = {k: set(v) for k, v in self.class_properties.items()}
        clone.class_attr_types = {
            k: {ak: set(av) for ak, av in v.items()}
            for k, v in self.class_attr_types.items()
        }
        clone.class_consts = {
            k: {ak: set(av) for ak, av in v.items()}
            for k, v in self.class_consts.items()
        }
        clone.function_return_types = {
            k: set(v) for k, v in self.function_return_types.items()
        }
        clone.function_return_consts = {
            k: set(v) for k, v in self.function_return_consts.items()
        }
        clone.function_param_types = {
            k: {pk: set(pv) for pk, pv in v.items()}
            for k, v in self.function_param_types.items()
        }
        clone.function_param_consts = {
            k: {pk: set(pv) for pk, pv in v.items()}
            for k, v in self.function_param_consts.items()
        }
        clone._trees = dict(self._trees)

        for mod_name, src in extra_modules.items():
            clone.module_sources[mod_name] = (src, False)
            clone.module_imported_roots.pop(mod_name, None)
            prefix = f"{mod_name}."
            for existing in [q for q in clone.functions if q.startswith(prefix)]:
                del clone.functions[existing]
                clone.function_return_types.pop(existing, None)
                clone.function_return_consts.pop(existing, None)
                clone.function_param_types.pop(existing, None)
                clone.function_param_consts.pop(existing, None)
            for existing in [q for q in clone.class_bases if q.startswith(prefix)]:
                del clone.class_bases[existing]
                clone.class_methods.pop(existing, None)
                clone.class_properties.pop(existing, None)
                clone.class_attr_types.pop(existing, None)
                clone.class_consts.pop(existing, None)
            tree = ast.parse(src, filename=mod_name)
            clone._trees[mod_name] = tree
            doc_ids = _docstring_nodes(tree)
            exports, consts, containers, str_containers, routers = (
                clone._collect_module_symbols(mod_name, False, tree, doc_ids)
            )
            clone.module_exports[mod_name] = exports
            clone.module_consts[mod_name] = consts
            clone.module_containers[mod_name] = containers
            clone.module_str_containers[mod_name] = str_containers
            clone.module_routers[mod_name] = routers

        for mod_name in extra_modules:
            clone._expand_star_imports({mod_name: clone.module_exports[mod_name]})
            clone._register_class_metadata(mod_name, clone._trees[mod_name])

        # Fixed-point passes (up to 3) over overlay modules so multi-hop factories,
        # call-site argument propagation, `self.attr` bindings, and helper SQL resolve cleanly.
        for _pass in range(3):
            sig_before = (
                sum(len(v) for v in clone.function_return_types.values()),
                sum(len(v) for v in clone.function_return_consts.values()),
                sum(len(vv) for d in clone.function_param_types.values() for vv in d.values()),
                sum(len(vv) for d in clone.function_param_consts.values() for vv in d.values()),
                sum(len(vv) for d in clone.class_attr_types.values() for vv in d.values()),
                sum(len(vv) for d in clone.class_consts.values() for vv in d.values()),
            )
            for mod_name in extra_modules:
                tree = clone._trees[mod_name]
                doc_ids = _docstring_nodes(tree)
                clone._index_body(
                    tree.body,
                    mod_name=mod_name,
                    is_pkg=False,
                    prefix=mod_name,
                    owner_class=None,
                    doc_ids=doc_ids,
                    parent_scope={
                        k: set(v) for k, v in clone.module_exports.get(mod_name, {}).items()
                    },
                    parent_consts={
                        k: set(v) for k, v in clone.module_consts.get(mod_name, {}).items()
                    },
                    parent_routers=set(clone.module_routers.get(mod_name, set())),
                )
            sig_after = (
                sum(len(v) for v in clone.function_return_types.values()),
                sum(len(v) for v in clone.function_return_consts.values()),
                sum(len(vv) for d in clone.function_param_types.values() for vv in d.values()),
                sum(len(vv) for d in clone.function_param_consts.values() for vv in d.values()),
                sum(len(vv) for d in clone.class_attr_types.values() for vv in d.values()),
                sum(len(vv) for d in clone.class_consts.values() for vv in d.values()),
            )
            if _pass >= 1 and sig_after == sig_before:
                break
        return clone

    def _expand_star_imports(self, target_maps: dict[str, dict[str, set[str]]]) -> None:
        for exports in target_maps.values():
            star_bases = [
                next(iter(bases))
                for k, bases in list(exports.items())
                if k.startswith("__star__:") and bases
            ]
            for base in star_bases:
                src_exports = self.module_exports.get(base, {})
                for sym_name, sym_targets in src_exports.items():
                    if not sym_name.startswith("_"):
                        exports.setdefault(sym_name, set()).update(sym_targets)

    def _collect_container_symbols(
        self,
        expr: ast.AST,
        scope: dict[str, set[str]],
        mod_name: str,
        *,
        owner_class: str | None,
        local_containers: dict[str, set[str]] | None = None,
    ) -> set[str]:
        found: set[str] = set()
        if isinstance(expr, (ast.List, ast.Tuple, ast.Set)):
            for el in expr.elts:
                found |= self._collect_container_symbols(
                    el, scope, mod_name, owner_class=owner_class,
                    local_containers=local_containers,
                )
        elif isinstance(expr, ast.Dict):
            for v in expr.values:
                if v is not None:
                    found |= self._collect_container_symbols(
                        v, scope, mod_name, owner_class=owner_class,
                        local_containers=local_containers,
                    )
        else:
            found |= self._resolve_value_types(
                expr, scope, mod_name, owner_class=owner_class,
                local_containers=local_containers,
            )
        return found

    def _collect_container_strs(
        self,
        expr: ast.AST,
        const_map: dict[str, set[str]],
        doc_ids: set[int],
        cross_const_lookup: Any = None,
        str_container_lookup: Any = None,
        call_const_lookup: Any = None,
    ) -> set[str]:
        found: set[str] = set()
        if isinstance(expr, (ast.List, ast.Tuple, ast.Set)):
            for el in expr.elts:
                found |= self._collect_container_strs(
                    el, const_map, doc_ids, cross_const_lookup,
                    str_container_lookup, call_const_lookup,
                )
        elif isinstance(expr, ast.Dict):
            for v in expr.values:
                if v is not None:
                    found |= self._collect_container_strs(
                        v, const_map, doc_ids, cross_const_lookup,
                        str_container_lookup, call_const_lookup,
                    )
        else:
            found |= _eval_str_exprs(
                expr, const_map, doc_ids, cross_const_lookup,
                str_container_lookup, call_const_lookup,
            )
        return _cap_strs(found, 32)

    def _collect_module_symbols(
        self,
        mod_name: str,
        is_pkg: bool,
        tree: ast.Module,
        doc_ids: set[int],
    ) -> tuple[
        dict[str, set[str]],
        dict[str, set[str]],
        dict[str, set[str]],
        dict[str, set[str]],
        set[str],
    ]:
        exports: dict[str, set[str]] = {}
        consts: dict[str, set[str]] = {}
        containers: dict[str, set[str]] = {}
        str_containers: dict[str, set[str]] = {}
        routers: set[str] = set()

        def handle_binding(target: ast.AST, value: ast.AST) -> None:
            if isinstance(target, (ast.Tuple, ast.List)) and isinstance(
                value, (ast.Tuple, ast.List)
            ):
                for sub_t, sub_v in zip(target.elts, value.elts):
                    handle_binding(sub_t, sub_v)
                return
            if not isinstance(target, ast.Name):
                return
            if isinstance(value, ast.Call):
                callees = self._resolve_expr_symbols(
                    value.func, exports, mod_name, owner_class=None
                )
                if callees & {"fastapi.FastAPI", "fastapi.APIRouter", "FastAPI", "APIRouter"}:
                    routers.add(target.id)
            val_strs = _eval_str_exprs(value, consts, doc_ids)
            if val_strs:
                if any("{expr}" in s for s in val_strs):
                    live_mod = sys.modules.get(mod_name)
                    live_val = getattr(live_mod, target.id, None) if live_mod is not None else None
                    if isinstance(live_val, str):
                        val_strs = {live_val}
                    elif isinstance(live_val, bytes):
                        val_strs = {live_val.decode("latin-1")}
                consts.setdefault(target.id, set()).update(val_strs)
            if isinstance(value, (ast.Dict, ast.List, ast.Tuple, ast.Set)):
                syms = self._collect_container_symbols(
                    value, exports, mod_name, owner_class=None
                )
                if syms:
                    containers.setdefault(target.id, set()).update(syms)
                cstrs = self._collect_container_strs(value, consts, doc_ids)
                if cstrs:
                    str_containers.setdefault(target.id, set()).update(cstrs)
            else:
                resolved_rhs = self._resolve_value_types(
                    value, exports, mod_name, owner_class=None
                )
                if resolved_rhs:
                    exports.setdefault(target.id, set()).update(resolved_rhs)

        # Walk module-level statements (including `try:`/`if:` guards, stopping at def/class)
        # so conditional top-level imports like `try: import subprocess` are always indexed.
        mod_stack: list[ast.AST] = list(reversed(tree.body))
        while mod_stack:
            stmt = mod_stack.pop()
            if isinstance(stmt, ast.Import):
                for alias in stmt.names:
                    asname = alias.asname or alias.name.split(".")[0]
                    target = alias.name if alias.asname else alias.name.split(".")[0]
                    exports.setdefault(asname, set()).add(target)
                    self.module_imported_roots.setdefault(mod_name, set()).add(
                        target.split(".", 1)[0]
                    )
            elif isinstance(stmt, ast.ImportFrom):
                base = _resolve_import_from(mod_name, is_pkg, stmt.module, stmt.level)
                if base and not base.startswith("packages.spine."):
                    self.module_imported_roots.setdefault(mod_name, set()).add(
                        base.split(".", 1)[0]
                    )
                for alias in stmt.names:
                    if alias.name == "*":
                        exports.setdefault(f"__star__:{base}", set()).add(base)
                        continue
                    asname = alias.asname or alias.name
                    exports.setdefault(asname, set()).add(
                        f"{base}.{alias.name}" if base else alias.name
                    )
            elif isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)):
                exports.setdefault(stmt.name, set()).add(f"{mod_name}.{stmt.name}")
            elif isinstance(stmt, ast.ClassDef):
                exports.setdefault(stmt.name, set()).add(f"{mod_name}.{stmt.name}")
            elif isinstance(stmt, ast.Assign):
                for tgt in stmt.targets:
                    handle_binding(tgt, stmt.value)
            elif isinstance(stmt, ast.AnnAssign) and stmt.value is not None:
                handle_binding(stmt.target, stmt.value)
            else:
                for child_list_name in ("body", "orelse", "finalbody"):
                    child_stmts = getattr(stmt, child_list_name, None)
                    if isinstance(child_stmts, list):
                        for ch in reversed(child_stmts):
                            mod_stack.append(ch)
                if isinstance(stmt, ast.Try):
                    for h in reversed(stmt.handlers):
                        for ch in reversed(h.body):
                            mod_stack.append(ch)

        return exports, consts, containers, str_containers, routers

    def _register_class_metadata(self, mod_name: str, tree: ast.Module) -> None:
        exports = self.module_exports.get(mod_name, {})
        mod_consts = self.module_consts.get(mod_name, {})
        doc_ids = _docstring_nodes(tree)

        def walk_classes(body: list[ast.stmt], prefix: str) -> None:
            for stmt in body:
                if isinstance(stmt, ast.ClassDef):
                    cls_qn = f"{prefix}.{stmt.name}"
                    bases: list[str] = []
                    for b in stmt.bases:
                        for bsym in sorted(
                            self._resolve_expr_symbols(b, exports, mod_name, owner_class=None)
                        ):
                            bases.append(bsym)
                    methods: dict[str, str] = {}
                    props: set[str] = set()
                    cls_attr_t: dict[str, set[str]] = self.class_attr_types.setdefault(cls_qn, {})
                    cls_c: dict[str, set[str]] = self.class_consts.setdefault(cls_qn, {})
                    for member in stmt.body:
                        if isinstance(member, (ast.FunctionDef, ast.AsyncFunctionDef)):
                            m_qn = f"{cls_qn}.{member.name}"
                            methods[member.name] = m_qn
                            for dec in member.decorator_list:
                                if isinstance(dec, ast.Name) and dec.id == "property":
                                    props.add(m_qn)
                        elif isinstance(member, ast.Assign):
                            for tgt in member.targets:
                                if isinstance(tgt, ast.Name):
                                    svals = _eval_str_exprs(member.value, mod_consts, doc_ids)
                                    if svals:
                                        cls_c.setdefault(tgt.id, set()).update(svals)
                                    tvals = self._resolve_value_types(
                                        member.value, exports, mod_name, owner_class=cls_qn
                                    )
                                    if tvals:
                                        cls_attr_t.setdefault(tgt.id, set()).update(tvals)
                        elif isinstance(member, ast.AnnAssign) and isinstance(
                            member.target, ast.Name
                        ):
                            if member.value is not None:
                                svals = _eval_str_exprs(member.value, mod_consts, doc_ids)
                                if svals:
                                    cls_c.setdefault(member.target.id, set()).update(svals)
                                tvals = self._resolve_value_types(
                                    member.value, exports, mod_name, owner_class=cls_qn
                                )
                                if tvals:
                                    cls_attr_t.setdefault(member.target.id, set()).update(tvals)
                            ann_t = self._resolve_annotation_types(
                                member.annotation, exports, mod_name, owner_class=cls_qn
                            )
                            if ann_t:
                                cls_attr_t.setdefault(member.target.id, set()).update(ann_t)
                    self.class_bases[cls_qn] = bases
                    self.class_methods[cls_qn] = methods
                    self.class_properties[cls_qn] = props
                    walk_classes(stmt.body, cls_qn)

        walk_classes(tree.body, mod_name)

    def _resolve_class_method(
        self, cls_qn: str, method_name: str, *, skip_self: bool = False
    ) -> str | None:
        """Resolve `method_name` along `cls_qn`'s inheritance chain (BFS MRO approximation)."""
        queue: deque[str] = deque()
        seen: set[str] = set()
        if skip_self:
            for b in self.class_bases.get(cls_qn, []):
                queue.append(b)
        else:
            queue.append(cls_qn)
        while queue:
            cur = queue.popleft()
            if cur in seen:
                continue
            seen.add(cur)
            meths = self.class_methods.get(cur)
            if meths and method_name in meths:
                return meths[method_name]
            for b in self.class_bases.get(cur, []):
                queue.append(b)
        return None

    def _resolve_class_attr_types(self, cls_qn: str, attr_name: str) -> set[str]:
        out: set[str] = set()
        queue: deque[str] = deque([cls_qn])
        seen: set[str] = set()
        while queue:
            cur = queue.popleft()
            if cur in seen:
                continue
            seen.add(cur)
            out |= self.class_attr_types.get(cur, {}).get(attr_name, set())
            for b in self.class_bases.get(cur, []):
                queue.append(b)
        return out

    def _resolve_class_consts(self, cls_qn: str, attr_name: str) -> set[str]:
        out: set[str] = set()
        queue: deque[str] = deque([cls_qn])
        seen: set[str] = set()
        while queue:
            cur = queue.popleft()
            if cur in seen:
                continue
            seen.add(cur)
            out |= self.class_consts.get(cur, {}).get(attr_name, set())
            for b in self.class_bases.get(cur, []):
                queue.append(b)
        return out

    def _class_lifecycle_targets(self, cls_qn: str) -> set[str]:
        """Return lifecycle dunders, @property methods, and owned action-sink methods on `cls_qn`."""
        targets: set[str] = set()
        seen: set[str] = set()
        queue: deque[str] = deque([cls_qn])
        while queue:
            cur = queue.popleft()
            if cur in seen:
                continue
            seen.add(cur)
            meths = self.class_methods.get(cur, {})
            for dunder in _CLASS_LIFECYCLE_DUNDERS:
                if dunder in meths:
                    targets.add(meths[dunder])
            for m_qn in meths.values():
                if m_qn in ACTION_FUNCTION_SINKS or m_qn in MODEL_OR_UNDERSTAND_SINKS:
                    targets.add(m_qn)
            targets |= self.class_properties.get(cur, set())
            for b in self.class_bases.get(cur, []):
                queue.append(b)
        return targets

    def _build(self) -> None:
        for mod_name, (src, is_pkg) in self.module_sources.items():
            tree = ast.parse(src, filename=mod_name)
            self._trees[mod_name] = tree
            doc_ids = _docstring_nodes(tree)
            exports, consts, containers, str_containers, routers = (
                self._collect_module_symbols(mod_name, is_pkg, tree, doc_ids)
            )
            self.module_exports[mod_name] = exports
            self.module_consts[mod_name] = consts
            self.module_containers[mod_name] = containers
            self.module_str_containers[mod_name] = str_containers
            self.module_routers[mod_name] = routers

        self._expand_star_imports(self.module_exports)
        for mod_name, tree in self._trees.items():
            self._register_class_metadata(mod_name, tree)

        # Fixed-point passes (up to 3): populate return types/consts, call-site parameter
        # types/consts, and `self.attr` types across all modules until convergence.
        for _pass in range(3):
            sig_before = (
                sum(len(v) for v in self.function_return_types.values()),
                sum(len(v) for v in self.function_return_consts.values()),
                sum(len(vv) for d in self.function_param_types.values() for vv in d.values()),
                sum(len(vv) for d in self.function_param_consts.values() for vv in d.values()),
                sum(len(vv) for d in self.class_attr_types.values() for vv in d.values()),
                sum(len(vv) for d in self.class_consts.values() for vv in d.values()),
            )
            for mod_name, tree in self._trees.items():
                doc_ids = _docstring_nodes(tree)
                _, is_pkg = self.module_sources[mod_name]
                self._index_body(
                    tree.body,
                    mod_name=mod_name,
                    is_pkg=is_pkg,
                    prefix=mod_name,
                    owner_class=None,
                    doc_ids=doc_ids,
                    parent_scope={
                        k: set(v) for k, v in self.module_exports.get(mod_name, {}).items()
                    },
                    parent_consts={
                        k: set(v) for k, v in self.module_consts.get(mod_name, {}).items()
                    },
                    parent_routers=set(self.module_routers.get(mod_name, set())),
                )
            sig_after = (
                sum(len(v) for v in self.function_return_types.values()),
                sum(len(v) for v in self.function_return_consts.values()),
                sum(len(vv) for d in self.function_param_types.values() for vv in d.values()),
                sum(len(vv) for d in self.function_param_consts.values() for vv in d.values()),
                sum(len(vv) for d in self.class_attr_types.values() for vv in d.values()),
                sum(len(vv) for d in self.class_consts.values() for vv in d.values()),
            )
            if _pass >= 1 and sig_after == sig_before:
                break

    def _index_lambda_node(
        self,
        lam: ast.Lambda,
        *,
        lam_qn: str,
        mod_name: str,
        is_pkg: bool,
        owner_class: str | None,
        doc_ids: set[int],
        parent_scope: dict[str, set[str]],
        parent_consts: dict[str, set[str]],
        parent_routers: set[str],
    ) -> None:
        synth_fn = ast.FunctionDef(
            name="<lambda>",
            args=lam.args,
            body=[ast.Return(value=lam.body)],
            decorator_list=[],
            lineno=lam.lineno,
            col_offset=lam.col_offset,
        )
        info, _s, _c, _r = self._analyze_function(
            synth_fn,
            qualname=lam_qn,
            mod_name=mod_name,
            is_pkg=is_pkg,
            owner_class=owner_class,
            doc_ids=doc_ids,
            parent_scope=parent_scope,
            parent_consts=parent_consts,
            parent_routers=parent_routers,
        )
        existing = self.functions.get(lam_qn)
        if existing is not None and existing.lineno != info.lineno:
            # Conservatively merge multiple lambdas sharing the same scope qualname
            existing.calls |= info.calls
            existing.sql_writes |= info.sql_writes
            existing.card_state_mutations |= info.card_state_mutations
            existing.forbidden_primitives |= info.forbidden_primitives
            existing.outbound_http_sinks |= info.outbound_http_sinks
            existing.request_raw_reads |= info.request_raw_reads
            existing.request_param_names |= info.request_param_names
        else:
            self.functions[lam_qn] = info

    def _index_body(
        self,
        body: list[ast.stmt],
        *,
        mod_name: str,
        is_pkg: bool,
        prefix: str,
        owner_class: str | None,
        doc_ids: set[int],
        parent_scope: dict[str, set[str]],
        parent_consts: dict[str, set[str]],
        parent_routers: set[str],
    ) -> None:
        for stmt in body:
            if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)):
                qn = f"{prefix}.{stmt.name}"
                info, fn_scope, fn_consts, fn_routers = self._analyze_function(
                    stmt,
                    qualname=qn,
                    mod_name=mod_name,
                    is_pkg=is_pkg,
                    owner_class=owner_class,
                    doc_ids=doc_ids,
                    parent_scope=parent_scope,
                    parent_consts=parent_consts,
                    parent_routers=parent_routers,
                )
                self.functions[qn] = info
                self._index_nested_locals(
                    stmt.body,
                    mod_name=mod_name,
                    is_pkg=is_pkg,
                    parent_qn=qn,
                    owner_class=owner_class,
                    doc_ids=doc_ids,
                    parent_scope=fn_scope,
                    parent_consts=fn_consts,
                    parent_routers=fn_routers,
                )
            elif isinstance(stmt, ast.ClassDef):
                cls_qn = f"{prefix}.{stmt.name}"
                self._index_body(
                    stmt.body,
                    mod_name=mod_name,
                    is_pkg=is_pkg,
                    prefix=cls_qn,
                    owner_class=cls_qn,
                    doc_ids=doc_ids,
                    parent_scope=parent_scope,
                    parent_consts=parent_consts,
                    parent_routers=parent_routers,
                )
            else:
                for sub in ast.walk(stmt):
                    if isinstance(sub, ast.Lambda):
                        self._index_lambda_node(
                            sub,
                            lam_qn=f"{prefix}.<lambda>",
                            mod_name=mod_name,
                            is_pkg=is_pkg,
                            owner_class=owner_class,
                            doc_ids=doc_ids,
                            parent_scope=parent_scope,
                            parent_consts=parent_consts,
                            parent_routers=parent_routers,
                        )

    def _index_nested_locals(
        self,
        body: list[ast.stmt],
        *,
        mod_name: str,
        is_pkg: bool,
        parent_qn: str,
        owner_class: str | None,
        doc_ids: set[int],
        parent_scope: dict[str, set[str]],
        parent_consts: dict[str, set[str]],
        parent_routers: set[str],
    ) -> None:
        for node in body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                local_qn = f"{parent_qn}.<locals>.{node.name}"
                info, fn_scope, fn_consts, fn_routers = self._analyze_function(
                    node,
                    qualname=local_qn,
                    mod_name=mod_name,
                    is_pkg=is_pkg,
                    owner_class=owner_class,
                    doc_ids=doc_ids,
                    parent_scope=parent_scope,
                    parent_consts=parent_consts,
                    parent_routers=parent_routers,
                )
                self.functions[local_qn] = info
                self._index_nested_locals(
                    node.body,
                    mod_name=mod_name,
                    is_pkg=is_pkg,
                    parent_qn=local_qn,
                    owner_class=owner_class,
                    doc_ids=doc_ids,
                    parent_scope=fn_scope,
                    parent_consts=fn_consts,
                    parent_routers=fn_routers,
                )
            elif isinstance(node, ast.ClassDef):
                local_cls = f"{parent_qn}.<locals>.{node.name}"
                # Also register nested local classes so lifecycle/method dispatch works on them
                bases = []
                for b in node.bases:
                    bases.extend(
                        sorted(
                            self._resolve_expr_symbols(
                                b, parent_scope, mod_name, owner_class=owner_class
                            )
                        )
                    )
                methods = {}
                props = set()
                for member in node.body:
                    if isinstance(member, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        m_qn = f"{local_cls}.{member.name}"
                        methods[member.name] = m_qn
                        for dec in member.decorator_list:
                            if isinstance(dec, ast.Name) and dec.id == "property":
                                props.add(m_qn)
                self.class_bases[local_cls] = bases
                self.class_methods[local_cls] = methods
                self.class_properties[local_cls] = props
                self._index_body(
                    node.body,
                    mod_name=mod_name,
                    is_pkg=is_pkg,
                    prefix=local_cls,
                    owner_class=local_cls,
                    doc_ids=doc_ids,
                    parent_scope=parent_scope,
                    parent_consts=parent_consts,
                    parent_routers=parent_routers,
                )
            else:
                for sub in ast.walk(node):
                    if isinstance(sub, ast.Lambda):
                        self._index_lambda_node(
                            sub,
                            lam_qn=f"{parent_qn}.<locals>.<lambda>",
                            mod_name=mod_name,
                            is_pkg=is_pkg,
                            owner_class=owner_class,
                            doc_ids=doc_ids,
                            parent_scope=parent_scope,
                            parent_consts=parent_consts,
                            parent_routers=parent_routers,
                        )
                for child_list_name in ("body", "orelse", "finalbody"):
                    child_stmts = getattr(node, child_list_name, None)
                    if isinstance(child_stmts, list):
                        self._index_nested_locals(
                            child_stmts,
                            mod_name=mod_name,
                            is_pkg=is_pkg,
                            parent_qn=parent_qn,
                            owner_class=owner_class,
                            doc_ids=doc_ids,
                            parent_scope=parent_scope,
                            parent_consts=parent_consts,
                            parent_routers=parent_routers,
                        )
                if isinstance(node, ast.Try):
                    for h in node.handlers:
                        self._index_nested_locals(
                            h.body,
                            mod_name=mod_name,
                            is_pkg=is_pkg,
                            parent_qn=parent_qn,
                            owner_class=owner_class,
                            doc_ids=doc_ids,
                            parent_scope=parent_scope,
                            parent_consts=parent_consts,
                            parent_routers=parent_routers,
                        )

    def _canonicalize_all(self, symbol: str) -> set[str]:
        results: set[str] = set()
        queue: deque[str] = deque([symbol])
        seen: set[str] = set()
        while queue and len(seen) < 24:
            cur = queue.popleft()
            if cur in seen:
                continue
            seen.add(cur)
            if (
                cur in self.functions
                or cur in ACTION_FUNCTION_SINKS
                or cur in MODEL_OR_UNDERSTAND_SINKS
                or cur in self.class_bases
            ):
                results.add(cur)
                continue
            if "." not in cur:
                results.add(cur)
                continue
            mod_part, attr = cur.rsplit(".", 1)
            if mod_part in self.class_bases:
                m_resolved = self._resolve_class_method(mod_part, attr)
                if m_resolved:
                    results.add(m_resolved)
                    continue
            expanded = False
            exports = self.module_exports.get(mod_part)
            if exports and attr in exports:
                for nxt in exports[attr]:
                    if nxt != cur:
                        queue.append(nxt)
                        expanded = True
            if expanded:
                continue
            parts = cur.split(".")
            for split_idx in range(len(parts) - 1, 0, -1):
                m_prefix = ".".join(parts[:split_idx])
                m_exports = self.module_exports.get(m_prefix)
                if m_exports and parts[split_idx] in m_exports:
                    rest = ".".join(parts[split_idx + 1 :])
                    for base in m_exports[parts[split_idx]]:
                        nxt = f"{base}.{rest}" if rest else base
                        if nxt != cur:
                            queue.append(nxt)
                            expanded = True
                    if expanded:
                        break
            if not expanded:
                results.add(cur)
        return results

    def _canonicalize(self, symbol: str) -> str:
        cands = self._canonicalize_all(symbol)
        if not cands:
            return symbol
        for c in sorted(cands):
            if c in self.functions or c in ACTION_FUNCTION_SINKS or c in MODEL_OR_UNDERSTAND_SINKS:
                return c
        return next(iter(sorted(cands)))

    def _lookup_cross_module_consts(
        self,
        expr: ast.AST,
        scope: dict[str, set[str]],
        mod_name: str,
        *,
        owner_class: str | None = None,
        local_containers: dict[str, set[str]] | None = None,
    ) -> set[str]:
        out: set[str] = set()
        # Handle `self.Q` / `cls.Q` / `obj.Q` where `obj` has a known class
        if isinstance(expr, ast.Attribute):
            attr = expr.attr
            if isinstance(expr.value, ast.Name) and expr.value.id in ("self", "cls") and owner_class:
                out |= self._resolve_class_consts(owner_class, attr)
            base_syms = self._resolve_expr_symbols(
                expr.value, scope, mod_name, owner_class=owner_class,
                local_containers=local_containers,
            )
            for b in base_syms:
                if b in self.class_bases or b in self.class_consts:
                    out |= self._resolve_class_consts(b, attr)
                if b in self.module_consts:
                    out |= self.module_consts[b].get(attr, set())
        syms = self._resolve_expr_symbols(
            expr, scope, mod_name, owner_class=owner_class,
            local_containers=local_containers,
        )
        for sym in syms:
            if "." not in sym:
                continue
            m_part, name_part = sym.rsplit(".", 1)
            out |= self.module_consts.get(m_part, {}).get(name_part, set())
            if m_part in self.class_bases or m_part in self.class_consts:
                out |= self._resolve_class_consts(m_part, name_part)
        return _cap_strs(out)

    def _lookup_str_container(
        self,
        expr: ast.AST,
        scope: dict[str, set[str]],
        mod_name: str,
        *,
        owner_class: str | None,
        local_str_containers: dict[str, set[str]],
    ) -> set[str]:
        out: set[str] = set()
        if isinstance(expr, ast.Name):
            out |= local_str_containers.get(expr.id, set())
            out |= self.module_str_containers.get(mod_name, {}).get(expr.id, set())
        syms = self._resolve_expr_symbols(
            expr, scope, mod_name, owner_class=owner_class
        )
        for sym in syms:
            if "." in sym:
                m_part, c_part = sym.rsplit(".", 1)
                out |= self.module_str_containers.get(m_part, {}).get(c_part, set())
        return _cap_strs(out)

    def _resolve_annotation_types(
        self,
        ann_node: ast.AST | None,
        scope: dict[str, set[str]],
        mod_name: str,
        *,
        owner_class: str | None,
    ) -> set[str]:
        """Extract class/type symbols from a type annotation (unwrapping Optional/Union/Annotated)."""
        if ann_node is None:
            return set()
        if isinstance(ann_node, ast.BinOp) and isinstance(ann_node.op, ast.BitOr):
            return self._resolve_annotation_types(
                ann_node.left, scope, mod_name, owner_class=owner_class
            ) | self._resolve_annotation_types(
                ann_node.right, scope, mod_name, owner_class=owner_class
            )
        if isinstance(ann_node, ast.Subscript):
            outer = self._resolve_expr_symbols(
                ann_node.value, scope, mod_name, owner_class=owner_class
            )
            outer_tails = {s.rsplit(".", 1)[-1] for s in outer}
            if outer_tails & {"Optional", "Union"}:
                if isinstance(ann_node.slice, ast.Tuple):
                    out: set[str] = set()
                    for el in ann_node.slice.elts:
                        out |= self._resolve_annotation_types(
                            el, scope, mod_name, owner_class=owner_class
                        )
                    return out
                return self._resolve_annotation_types(
                    ann_node.slice, scope, mod_name, owner_class=owner_class
                )
            if "Annotated" in outer_tails:
                if isinstance(ann_node.slice, ast.Tuple) and ann_node.slice.elts:
                    return self._resolve_annotation_types(
                        ann_node.slice.elts[0], scope, mod_name, owner_class=owner_class
                    )
            return set()
        if isinstance(ann_node, ast.Constant) and isinstance(ann_node.value, str):
            try:
                parsed = ast.parse(ann_node.value, mode="eval").body
                return self._resolve_annotation_types(
                    parsed, scope, mod_name, owner_class=owner_class
                )
            except SyntaxError:
                return set()
        syms = self._resolve_expr_symbols(
            ann_node, scope, mod_name, owner_class=owner_class
        )
        return {s for s in syms if s not in _GENERIC_BUILTIN_TYPES}

    def _resolve_value_types(
        self,
        expr: ast.AST,
        scope: dict[str, set[str]],
        mod_name: str,
        *,
        owner_class: str | None,
        local_containers: dict[str, set[str]] | None = None,
    ) -> set[str]:
        """Resolve the runtime symbol(s)/type(s) produced by evaluating `expr`
        (including factory function returns, constructor calls, subscripts, and `self.attr`)."""
        if isinstance(expr, ast.Await):
            return self._resolve_value_types(
                expr.value, scope, mod_name, owner_class=owner_class,
                local_containers=local_containers,
            )
        if isinstance(expr, ast.Call):
            fn_syms = self._resolve_expr_symbols(
                expr.func, scope, mod_name, owner_class=owner_class,
                local_containers=local_containers,
            )
            if fn_syms & {"getattr", "builtins.getattr"}:
                return self._resolve_expr_symbols(
                    expr, scope, mod_name, owner_class=owner_class,
                    local_containers=local_containers,
                )
            out: set[str] = set()
            for fn_sym in fn_syms:
                # Only class constructors (or external unindexed callables) produce an instance
                # typed as `fn_sym`; calling an indexed function produces its RETURN type, NOT the
                # function object itself (prevents spurious cross-caller edges).
                if fn_sym in self.class_bases or fn_sym not in self.functions:
                    out.add(fn_sym)
                # Factory function call -> returns whatever `fn_sym` returns/yields
                out |= self.function_return_types.get(fn_sym, set())
            return out
        return self._resolve_expr_symbols(
            expr, scope, mod_name, owner_class=owner_class,
            local_containers=local_containers,
        )

    def _resolve_expr_symbols(
        self,
        expr: ast.AST,
        scope: dict[str, set[str]],
        mod_name: str,
        *,
        owner_class: str | None,
        local_containers: dict[str, set[str]] | None = None,
        _depth: int = 0,
    ) -> set[str]:
        if _depth > 8:
            return set()
        if isinstance(expr, ast.Await):
            return self._resolve_expr_symbols(
                expr.value, scope, mod_name, owner_class=owner_class,
                local_containers=local_containers, _depth=_depth + 1,
            )

        # Static `getattr(obj, "literal")` or aliased `builtins.getattr(obj, "literal")`
        if isinstance(expr, ast.Call) and len(expr.args) >= 2:
            fn_syms = self._resolve_expr_symbols(
                expr.func, scope, mod_name, owner_class=owner_class,
                local_containers=local_containers, _depth=_depth + 1,
            )
            if (
                fn_syms & {"getattr", "builtins.getattr"}
                and isinstance(expr.args[1], ast.Constant)
                and isinstance(expr.args[1].value, str)
            ):
                bases = self._resolve_expr_symbols(
                    expr.args[0], scope, mod_name, owner_class=owner_class,
                    local_containers=local_containers, _depth=_depth + 1,
                )
                out: set[str] = set()
                for base in bases:
                    out |= self._canonicalize_all(f"{base}.{expr.args[1].value}")
                return out

        # `Subscript`: `[SmsAdapter()][0]`, `arr[0]`, `DISPATCH["k"]`
        if isinstance(expr, ast.Subscript):
            out = set()
            if isinstance(expr.value, (ast.List, ast.Tuple, ast.Set)):
                for el in expr.value.elts:
                    out |= self._resolve_value_types(
                        el, scope, mod_name, owner_class=owner_class,
                        local_containers=local_containers,
                    )
            elif isinstance(expr.value, ast.Dict):
                for v in expr.value.values:
                    if v is not None:
                        out |= self._resolve_value_types(
                            v, scope, mod_name, owner_class=owner_class,
                            local_containers=local_containers,
                        )
            elif isinstance(expr.value, ast.Name):
                if local_containers and expr.value.id in local_containers:
                    out |= local_containers[expr.value.id]
                out |= self.module_containers.get(mod_name, {}).get(expr.value.id, set())
            else:
                val_syms = self._resolve_expr_symbols(
                    expr.value, scope, mod_name, owner_class=owner_class,
                    local_containers=local_containers, _depth=_depth + 1,
                )
                for vs in val_syms:
                    if "." in vs:
                        mp, cp = vs.rsplit(".", 1)
                        out |= self.module_containers.get(mp, {}).get(cp, set())
            return {c for s in out for c in self._canonicalize_all(s)}

        # `super().method`
        if (
            isinstance(expr, ast.Attribute)
            and isinstance(expr.value, ast.Call)
            and isinstance(expr.value.func, ast.Name)
            and expr.value.func.id == "super"
            and owner_class
        ):
            resolved = self._resolve_class_method(owner_class, expr.attr, skip_self=True)
            if resolved:
                return {resolved}

        # `ClassName().method`, `make_adapter().method`, `arr[0].method`, `self.adapter.method`
        if isinstance(expr, ast.Attribute):
            # First check dotted name fast path ONLY if `expr.value` is Name/Attribute;
            # otherwise resolve `expr.value` as a value type (Call / Subscript / Await)!
            if isinstance(expr.value, (ast.Call, ast.Subscript, ast.Await)):
                base_types = self._resolve_value_types(
                    expr.value, scope, mod_name, owner_class=owner_class,
                    local_containers=local_containers,
                )
                out = set()
                for bt in base_types:
                    out |= self._canonicalize_all(f"{bt}.{expr.attr}")
                    if bt in self.class_bases or bt in self.class_attr_types:
                        out |= self._resolve_class_attr_types(bt, expr.attr)
                return out

        parts = _dotted_name(expr)
        if not parts:
            return set()
        head = parts[0]
        tail = parts[1:]

        if head in ("self", "cls") and owner_class and tail:
            out = set()
            if len(tail) == 1:
                resolved = self._resolve_class_method(owner_class, tail[0])
                if resolved:
                    out.add(resolved)
                out |= self._resolve_class_attr_types(owner_class, tail[0])
                out |= self._canonicalize_all(f"{owner_class}.{tail[0]}")
                return out
            # Multi-hop: `self.adapter.send`
            attr_types = self._resolve_class_attr_types(owner_class, tail[0])
            rest = ".".join(tail[1:])
            for at in attr_types:
                out |= self._canonicalize_all(f"{at}.{rest}")
            out |= self._canonicalize_all(f"{owner_class}.{'.'.join(tail)}")
            return out

        if head in scope:
            out = set()
            for base in scope[head]:
                if not tail:
                    out |= self._canonicalize_all(base)
                else:
                    # Also follow `obj.attr.method` when `obj` has class type `base`
                    if len(tail) >= 2 and (base in self.class_bases or base in self.class_attr_types):
                        sub_types = self._resolve_class_attr_types(base, tail[0])
                        rest = ".".join(tail[1:])
                        for st in sub_types:
                            out |= self._canonicalize_all(f"{st}.{rest}")
                    elif len(tail) == 1 and (base in self.class_bases or base in self.class_attr_types):
                        out |= self._resolve_class_attr_types(base, tail[0])
                    out |= self._canonicalize_all(f"{base}.{'.'.join(tail)}")
            return out

        if not tail:
            mod_exp_vals = {
                v for vals in self.module_exports.get(mod_name, {}).values() for v in vals
            }
            if f"{mod_name}.{head}" in mod_exp_vals:
                return self._canonicalize_all(f"{mod_name}.{head}")
        return self._canonicalize_all(".".join(parts))

    def _is_known_router_decorator(
        self,
        dec_expr: ast.AST,
        scope: dict[str, set[str]],
        routers: set[str],
        mod_name: str,
    ) -> bool:
        if isinstance(dec_expr, ast.Name) and dec_expr.id in _FRAMEWORK_DECORATOR_NAMES:
            return True
        if isinstance(dec_expr, ast.Attribute) and dec_expr.attr in _ROUTER_DECORATOR_METHODS:
            if isinstance(dec_expr.value, ast.Name) and dec_expr.value.id in routers:
                return True
            syms = self._resolve_expr_symbols(
                dec_expr.value, scope, mod_name, owner_class=None
            )
            if syms & {"fastapi.FastAPI", "fastapi.APIRouter", "FastAPI", "APIRouter"}:
                return True
        return False

    def _analyze_function(
        self,
        fn_node: ast.FunctionDef | ast.AsyncFunctionDef,
        *,
        qualname: str,
        mod_name: str,
        is_pkg: bool,
        owner_class: str | None,
        doc_ids: set[int],
        parent_scope: dict[str, set[str]],
        parent_consts: dict[str, set[str]],
        parent_routers: set[str],
    ) -> tuple[FunctionInfo, dict[str, set[str]], dict[str, set[str]], set[str]]:
        scope: dict[str, set[str]] = {k: set(v) for k, v in parent_scope.items()}
        consts: dict[str, set[str]] = {k: set(v) for k, v in parent_consts.items()}
        local_containers: dict[str, set[str]] = {}
        local_str_containers: dict[str, set[str]] = {}
        routers = set(parent_routers)
        calls: set[str] = set()
        sql_writes: set[tuple[str, str]] = set()
        card_state_mutations: set[str] = set()
        forbidden_primitives: set[str] = set()
        outbound_http_sinks: set[str] = set()
        request_raw_reads: set[str] = set()
        request_param_names: set[str] = set()

        def cross_const(expr: ast.AST) -> set[str]:
            return self._lookup_cross_module_consts(
                expr, scope, mod_name, owner_class=owner_class,
                local_containers=local_containers,
            )

        def str_container_lookup(expr: ast.AST) -> set[str]:
            return self._lookup_str_container(
                expr, scope, mod_name, owner_class=owner_class,
                local_str_containers=local_str_containers,
            )

        def call_const_lookup(call_node: ast.Call) -> set[str]:
            out: set[str] = set()
            for fn_sym in self._resolve_expr_symbols(
                call_node.func, scope, mod_name, owner_class=owner_class,
                local_containers=local_containers,
            ):
                out |= self.function_return_consts.get(fn_sym, set())
            return out

        # Resolve parameter annotations through `scope` (catches `Request`, `HTTPConnection`,
        # `WebSocket`, `FastAPI`/`APIRouter`, AND typed service/port parameters!).
        all_args = (
            list(fn_node.args.posonlyargs)
            + list(fn_node.args.args)
            + list(fn_node.args.kwonlyargs)
        )
        param_names: set[str] = {a.arg for a in all_args}
        if fn_node.args.vararg is not None:
            param_names.add(fn_node.args.vararg.arg)
        if fn_node.args.kwarg is not None:
            param_names.add(fn_node.args.kwarg.arg)

        pos_args = list(fn_node.args.posonlyargs) + list(fn_node.args.args)
        pos_offset = 1 if (owner_class and pos_args and pos_args[0].arg in ("self", "cls")) else 0
        prop_types = self.function_param_types.get(qualname, {})
        prop_consts = self.function_param_consts.get(qualname, {})

        for idx_arg, arg in enumerate(all_args):
            # Inject call-site propagated argument types & SQL string constants (R1_1, R1_2)
            if idx_arg < len(pos_args):
                call_idx = idx_arg - pos_offset
                if call_idx >= 0:
                    if call_idx in prop_types:
                        scope.setdefault(arg.arg, set()).update(prop_types[call_idx])
                    if call_idx in prop_consts:
                        consts.setdefault(arg.arg, set()).update(prop_consts[call_idx])
            if arg.arg in prop_types:
                scope.setdefault(arg.arg, set()).update(prop_types[arg.arg])
            if arg.arg in prop_consts:
                consts.setdefault(arg.arg, set()).update(prop_consts[arg.arg])
            if arg.annotation is not None:
                ann_syms = self._resolve_annotation_types(
                    arg.annotation, scope, mod_name, owner_class=owner_class
                )
                ann_parts = _dotted_name(arg.annotation)
                if ann_syms & {
                    "fastapi.Request",
                    "starlette.requests.Request",
                    "Request",
                    "fastapi.requests.HTTPConnection",
                    "starlette.requests.HTTPConnection",
                    "HTTPConnection",
                    "fastapi.WebSocket",
                    "starlette.websockets.WebSocket",
                    "WebSocket",
                } or (ann_parts and ann_parts[-1] in ("Request", "HTTPConnection", "WebSocket")):
                    request_param_names.add(arg.arg)
                if ann_syms & {"fastapi.FastAPI", "fastapi.APIRouter", "FastAPI", "APIRouter"}:
                    routers.add(arg.arg)
                if ann_syms:
                    scope.setdefault(arg.arg, set()).update(ann_syms)

        # Record return type annotation if present
        if fn_node.returns is not None:
            ret_ann = self._resolve_annotation_types(
                fn_node.returns, scope, mod_name, owner_class=owner_class
            )
            if ret_ann:
                self.function_return_types.setdefault(qualname, set()).update(ret_ann)

        # Trace non-framework decorators (never blindly skip arbitrary `.get`!).
        for dec in fn_node.decorator_list:
            dec_expr = dec.func if isinstance(dec, ast.Call) else dec
            if self._is_known_router_decorator(dec_expr, scope, routers, mod_name):
                continue
            for sym in self._resolve_expr_symbols(
                dec_expr, scope, mod_name, owner_class=owner_class
            ):
                calls.add(sym)

        # Bind direct nested `def`/`async def`/`class` definitions into `scope` so
        # closure-returning factories & `EvilAPIRoute.get_route_handler` resolve cleanly!
        for own_sub in _iter_own_nodes(fn_node):
            if isinstance(own_sub, (ast.FunctionDef, ast.AsyncFunctionDef)):
                scope.setdefault(own_sub.name, set()).add(
                    f"{qualname}.<locals>.{own_sub.name}"
                )
            elif isinstance(own_sub, ast.ClassDef):
                scope.setdefault(own_sub.name, set()).add(
                    f"{qualname}.<locals>.{own_sub.name}"
                )

        def bind_local(target: ast.AST, value: ast.AST) -> None:
            if isinstance(target, (ast.Tuple, ast.List)) and isinstance(
                value, (ast.Tuple, ast.List)
            ):
                for sub_t, sub_v in zip(target.elts, value.elts):
                    bind_local(sub_t, sub_v)
                return
            # Track `self.attr = value` / `cls.attr = value` into `class_attr_types` & `class_consts`!
            if (
                owner_class
                and isinstance(target, ast.Attribute)
                and isinstance(target.value, ast.Name)
                and target.value.id in ("self", "cls")
            ):
                val_strs = _eval_str_exprs(
                    value, consts, doc_ids, cross_const, str_container_lookup, call_const_lookup
                )
                if val_strs:
                    self.class_consts.setdefault(owner_class, {}).setdefault(
                        target.attr, set()
                    ).update(val_strs)
                rhs_types = self._resolve_value_types(
                    value, scope, mod_name, owner_class=owner_class,
                    local_containers=local_containers,
                )
                if rhs_types:
                    self.class_attr_types.setdefault(owner_class, {}).setdefault(
                        target.attr, set()
                    ).update(rhs_types)
                return
            if not isinstance(target, ast.Name):
                return
            if isinstance(value, ast.Name) and value.id in request_param_names:
                request_param_names.add(target.id)
            # Multi-value ADD (never overwrite earlier bindings!)
            val_strs = _eval_str_exprs(
                value, consts, doc_ids, cross_const, str_container_lookup, call_const_lookup
            )
            if val_strs:
                consts.setdefault(target.id, set()).update(val_strs)
            if isinstance(value, (ast.Dict, ast.List, ast.Tuple, ast.Set)):
                syms = self._collect_container_symbols(
                    value, scope, mod_name, owner_class=owner_class,
                    local_containers=local_containers,
                )
                if syms:
                    local_containers.setdefault(target.id, set()).update(syms)
                cstrs = self._collect_container_strs(
                    value, consts, doc_ids, cross_const, str_container_lookup, call_const_lookup
                )
                if cstrs:
                    local_str_containers.setdefault(target.id, set()).update(cstrs)
            if isinstance(value, ast.Call):
                fn_syms = self._resolve_expr_symbols(
                    value.func, scope, mod_name, owner_class=owner_class,
                    local_containers=local_containers,
                )
                if fn_syms & {"fastapi.FastAPI", "fastapi.APIRouter", "FastAPI", "APIRouter"}:
                    routers.add(target.id)
            rhs_types = self._resolve_value_types(
                value, scope, mod_name, owner_class=owner_class,
                local_containers=local_containers,
            )
            if rhs_types:
                scope.setdefault(target.id, set()).update(rhs_types)

        # Track genuine imported module roots (from actual `import` / `from ... import`
        # statements at module or function scope) so local variables or parameters named
        # `requests` or `code` are never misclassified as stdlib/external module imports.
        imported_roots: set[str] = set(self.module_imported_roots.get(mod_name, ()))

        # Pass 1 inside function: local imports, local aliases/constants, with/for bindings.
        for sub in ast.walk(fn_node):
            if sub is fn_node:
                continue
            if isinstance(sub, ast.Import):
                for alias in sub.names:
                    asname = alias.asname or alias.name.split(".")[0]
                    target = alias.name if alias.asname else alias.name.split(".")[0]
                    scope.setdefault(asname, set()).add(target)
                    imported_roots.add(target.split(".", 1)[0])
            elif isinstance(sub, ast.ImportFrom):
                base = _resolve_import_from(mod_name, is_pkg, sub.module, sub.level)
                if base and not base.startswith("packages.spine."):
                    imported_roots.add(base.split(".", 1)[0])
                for alias in sub.names:
                    if alias.name == "*":
                        for sym_name, sym_targets in self.module_exports.get(base, {}).items():
                            if not sym_name.startswith("_"):
                                scope.setdefault(sym_name, set()).update(sym_targets)
                        continue
                    asname = alias.asname or alias.name
                    scope.setdefault(asname, set()).add(
                        f"{base}.{alias.name}" if base else alias.name
                    )
            elif isinstance(sub, ast.Assign):
                for tgt in sub.targets:
                    bind_local(tgt, sub.value)
            elif isinstance(sub, ast.AugAssign) and isinstance(sub.op, ast.Add) and isinstance(
                sub.target, ast.Name
            ):
                rhs_s = _eval_str_exprs(
                    sub.value, consts, doc_ids, cross_const, str_container_lookup, call_const_lookup
                )
                existing_s = consts.get(sub.target.id, set())
                if existing_s and rhs_s:
                    consts[sub.target.id] = _cap_strs(
                        existing_s | {a + b for a in existing_s for b in rhs_s}
                    )
                elif rhs_s:
                    consts.setdefault(sub.target.id, set()).update(rhs_s)
            elif isinstance(sub, ast.AnnAssign):
                if sub.value is not None:
                    bind_local(sub.target, sub.value)
                if isinstance(sub.target, ast.Name):
                    ann_t = self._resolve_annotation_types(
                        sub.annotation, scope, mod_name, owner_class=owner_class
                    )
                    if ann_t:
                        scope.setdefault(sub.target.id, set()).update(ann_t)
            elif isinstance(sub, ast.NamedExpr):
                bind_local(sub.target, sub.value)
            elif isinstance(sub, (ast.With, ast.AsyncWith)):
                for item in sub.items:
                    if isinstance(item.optional_vars, ast.Name):
                        ctx_types = self._resolve_value_types(
                            item.context_expr, scope, mod_name, owner_class=owner_class,
                            local_containers=local_containers,
                        )
                        bound_types: set[str] = set()
                        for ct in ctx_types:
                            bound_types.add(ct)
                            bound_types |= self.function_return_types.get(ct, set())
                            for enter_name in ("__enter__", "__aenter__"):
                                enter_m = self._resolve_class_method(ct, enter_name)
                                if enter_m:
                                    bound_types |= self.function_return_types.get(enter_m, set())
                        if bound_types:
                            scope.setdefault(item.optional_vars.id, set()).update(bound_types)
            elif isinstance(sub, (ast.For, ast.AsyncFor)):
                if isinstance(sub.target, ast.Name):
                    iter_syms = self._collect_container_symbols(
                        sub.iter, scope, mod_name, owner_class=owner_class,
                        local_containers=local_containers,
                    )
                    if isinstance(sub.iter, ast.Name):
                        iter_syms |= local_containers.get(sub.iter.id, set())
                        iter_syms |= self.module_containers.get(mod_name, {}).get(
                            sub.iter.id, set()
                        )
                    elif isinstance(sub.iter, ast.Call) and isinstance(
                        sub.iter.func, ast.Attribute
                    ) and sub.iter.func.attr in ("values", "items"):
                        if isinstance(sub.iter.func.value, ast.Name):
                            iter_syms |= local_containers.get(sub.iter.func.value.id, set())
                            iter_syms |= self.module_containers.get(mod_name, {}).get(
                                sub.iter.func.value.id, set()
                            )
                    if iter_syms:
                        scope.setdefault(sub.target.id, set()).update(iter_syms)
                    iter_strs = self._collect_container_strs(
                        sub.iter, consts, doc_ids, cross_const, str_container_lookup,
                        call_const_lookup,
                    )
                    if isinstance(sub.iter, ast.Name):
                        iter_strs |= local_str_containers.get(sub.iter.id, set())
                        iter_strs |= self.module_str_containers.get(mod_name, {}).get(
                            sub.iter.id, set()
                        )
                    if iter_strs:
                        consts.setdefault(sub.target.id, set()).update(iter_strs)

        # Record own `return` / `yield` value types and string constants for cross-function
        # factory resolution (`make_adapter()`, `_helper_sql()`, `@contextmanager`).
        for own_sub in _iter_own_nodes(fn_node):
            if isinstance(own_sub, (ast.Return, ast.Yield)) and own_sub.value is not None:
                ret_val = own_sub.value
                if isinstance(ret_val, ast.Name) and ret_val.id == "self" and owner_class:
                    self.function_return_types.setdefault(qualname, set()).add(owner_class)
                else:
                    rtypes = self._resolve_value_types(
                        ret_val, scope, mod_name, owner_class=owner_class,
                        local_containers=local_containers,
                    )
                    if rtypes:
                        self.function_return_types.setdefault(qualname, set()).update(rtypes)
                rstrs = _eval_str_exprs(
                    ret_val, consts, doc_ids, cross_const, str_container_lookup, call_const_lookup
                )
                if rstrs:
                    self.function_return_consts.setdefault(qualname, set()).update(rstrs)

        def is_real_outbound_http(sym: str) -> bool:
            if sym == "packages.spine.api.oidc._fetch":
                return True
            if not _is_outbound_http_or_llm(sym):
                return False
            root = sym.split(".", 1)[0]
            return root in imported_roots

        def record_symbol_edge(sym: str | None) -> None:
            if not sym:
                return
            calls.add(sym)
            if sym in self.class_bases:
                calls.update(self._class_lifecycle_targets(sym))
            if _is_forbidden_module_symbol(sym, imported_roots):
                forbidden_primitives.add(sym)
            if is_real_outbound_http(sym):
                outbound_http_sinks.add(sym)
            if "." in sym:
                m_part, c_part = sym.rsplit(".", 1)
                contained = self.module_containers.get(m_part, {}).get(c_part)
                if contained:
                    for item in contained:
                        for canon in self._canonicalize_all(item):
                            calls.add(canon)
                            if canon in self.class_bases:
                                calls.update(self._class_lifecycle_targets(canon))

        def record_symbols(syms: set[str]) -> None:
            for s in syms:
                record_symbol_edge(s)

        # Identify direct static-string `getattr(obj, "const")` call `func` nodes so
        # indirect `[getattr][0]` / `g = getattr` is flagged without breaking lawful static getattr.
        safe_static_getattr_func_ids: set[int] = set()
        # Identity comparisons (`x is fn` / `x is not fn`) compare object pointers only
        # and cannot invoke `fn` (e.g. `validation_refused` checking `endpoint is create_report`).
        identity_compare_operand_ids: set[int] = set()
        for sub in ast.walk(fn_node):
            if isinstance(sub, ast.Call) and len(sub.args) >= 2:
                if isinstance(sub.args[1], ast.Constant) and isinstance(sub.args[1].value, str):
                    f_syms = self._resolve_expr_symbols(
                        sub.func, scope, mod_name, owner_class=owner_class,
                        local_containers=local_containers,
                    )
                    if f_syms & {"getattr", "builtins.getattr"}:
                        safe_static_getattr_func_ids.add(id(sub.func))
            elif isinstance(sub, ast.Compare) and all(
                isinstance(op, (ast.Is, ast.IsNot)) for op in sub.ops
            ):
                identity_compare_operand_ids.add(id(sub.left))
                for comp in sub.comparators:
                    identity_compare_operand_ids.add(id(comp))

        # Pass 2 inside function: calls, conservative symbol references, SQL writes,
        # forbidden primitives, outbound HTTP/LLM calls, and Request raw reads.
        for sub in ast.walk(fn_node):
            if sub is fn_node:
                continue

            # SQL write extraction across string/bytes expressions & subscripts
            if isinstance(sub, (ast.Constant, ast.BinOp, ast.JoinedStr, ast.Subscript, ast.IfExp)):
                if isinstance(sub, ast.Constant) and not isinstance(sub.value, (str, bytes)):
                    pass
                else:
                    for rendered in _eval_str_exprs(
                        sub, consts, doc_ids, cross_const, str_container_lookup, call_const_lookup
                    ):
                        _extract_sql_from_string(rendered, sql_writes, card_state_mutations)

            # Reflective dunder & frame attribute access (`__dict__`, `__globals__`, `f_builtins`, etc.)
            if isinstance(sub, ast.Attribute) and sub.attr in FORBIDDEN_DUNDER_ATTRS:
                forbidden_primitives.add(f".{sub.attr}")

            # Direct reference to forbidden builtins (`[eval][0]`, `[__import__][0]`, `setattr`, etc.)
            if isinstance(sub, ast.Name):
                if sub.id in FORBIDDEN_CALL_NAMES and sub.id not in param_names:
                    forbidden_primitives.add(sub.id)
                elif (
                    sub.id == "getattr"
                    and sub.id not in param_names
                    and id(sub) not in safe_static_getattr_func_ids
                ):
                    forbidden_primitives.add("getattr_indirect")

            # Conservative reference-as-edge for any `Name`/`Attribute` resolving to
            # an indexed `packages.spine.*` callable/class, sink, container, or `sys.modules`
            # (excluding pointer-only `is`/`is not` identity comparison operands).
            if isinstance(sub, (ast.Name, ast.Attribute)) and id(sub) not in identity_compare_operand_ids:
                if isinstance(sub, ast.Name):
                    for item in local_containers.get(sub.id, ()):
                        record_symbols(self._canonicalize_all(item))
                    for item in self.module_containers.get(mod_name, {}).get(sub.id, ()):
                        record_symbols(self._canonicalize_all(item))
                ref_syms = self._resolve_expr_symbols(
                    sub, scope, mod_name, owner_class=owner_class,
                    local_containers=local_containers,
                )
                for ref_sym in ref_syms:
                    if ref_sym == "sys.modules":
                        forbidden_primitives.add("sys.modules")
                    elif (
                        ref_sym == "builtins.getattr"
                        and id(sub) not in safe_static_getattr_func_ids
                    ):
                        forbidden_primitives.add("builtins.getattr_indirect")
                    elif (
                        ref_sym in ACTION_FUNCTION_SINKS
                        or ref_sym in MODEL_OR_UNDERSTAND_SINKS
                        or _is_forbidden_module_symbol(ref_sym, imported_roots)
                        or is_real_outbound_http(ref_sym)
                        or (
                            ref_sym.startswith("packages.spine.")
                            and (ref_sym in self.functions or ref_sym in self.class_bases)
                        )
                    ):
                        record_symbol_edge(ref_sym)
                    elif "." in ref_sym:
                        m_part, c_part = ref_sym.rsplit(".", 1)
                        if c_part in self.module_containers.get(m_part, {}):
                            record_symbol_edge(ref_sym)

            if not isinstance(sub, ast.Call):
                continue

            # Event-loop / socket network & process-spawn method calls
            if isinstance(sub.func, ast.Attribute):
                if sub.func.attr in FORBIDDEN_NETWORK_METHOD_ATTRS:
                    outbound_http_sinks.add(f"loop.{sub.func.attr}")
                elif sub.func.attr in FORBIDDEN_PROCESS_METHOD_ATTRS:
                    forbidden_primitives.add(f"loop.{sub.func.attr}")

            # Evaluate call expression AND bare Name/Attribute call arguments (R1_2!) for SQL constants
            # (Constant/BinOp/JoinedStr/Subscript/IfExp/Call args are already walked directly in Pass 2).
            for rendered_call in _eval_str_exprs(
                sub, consts, doc_ids, cross_const, str_container_lookup, call_const_lookup
            ):
                _extract_sql_from_string(rendered_call, sql_writes, card_state_mutations)
            for arg_expr in list(sub.args) + [kw.value for kw in sub.keywords]:
                if isinstance(arg_expr, (ast.Name, ast.Attribute)):
                    for rendered_arg in _eval_str_exprs(
                        arg_expr, consts, doc_ids, cross_const, str_container_lookup,
                        call_const_lookup,
                    ):
                        _extract_sql_from_string(rendered_arg, sql_writes, card_state_mutations)

            # Fail-closed dynamic SQL check on `.execute(...)` / `.executemany(...)` / `.copy(sql)` / `.stream(sql)`!
            is_sql_exec_call = isinstance(sub.func, ast.Attribute) and (
                sub.func.attr in ("execute", "executemany")
                or (sub.func.attr in ("copy", "stream") and (sub.args or sub.keywords))
            )
            if is_sql_exec_call:
                sql_arg_expr: ast.AST | None = None
                if sub.args:
                    sql_arg_expr = sub.args[0]
                else:
                    for kw in sub.keywords:
                        if kw.arg in ("query", "statement", "sql"):
                            sql_arg_expr = kw.value
                            break
                if sql_arg_expr is not None:
                    exec_rendered = _eval_str_exprs(
                        sql_arg_expr, consts, doc_ids, cross_const, str_container_lookup,
                        call_const_lookup,
                    )
                    if not exec_rendered:
                        sql_writes.add(("DYNAMIC_WRITE", "sql:dynamic_execute"))
                    else:
                        for rendered_sql in exec_rendered:
                            if "{expr}" in rendered_sql:
                                for stmt in _split_top_level(
                                    _strip_sql_comments(rendered_sql), ";"
                                ):
                                    st = stmt.strip()
                                    if "{expr}" not in st:
                                        continue
                                    # Parameter-split verb (`v + ' INTO spine.outbox'`),
                                    # dynamic CTE body/tail (`WITH ... AS ({expr})` / `WITH ... ) {expr}`),
                                    # FROM-less dynamic `SELECT {expr}` (`SELECT ` + `set_config(...)`),
                                    # or ANY dynamic non-SELECT/non-WITH statement fails closed immediately!
                                    if st.startswith("{expr}"):
                                        sql_writes.add(("DYNAMIC_WRITE", "sql:dynamic_verb"))
                                    elif re.search(r"\bAS\s*\(\s*\{expr\}", st, re.IGNORECASE) or re.search(
                                        r"\)\s*\{expr\}", st
                                    ):
                                        sql_writes.add(("DYNAMIC_WRITE", "sql:dynamic_cte"))
                                    elif re.match(r"^\s*SELECT\b", st, re.IGNORECASE) and not re.search(
                                        r"\bFROM\b", st, re.IGNORECASE
                                    ):
                                        sql_writes.add(("DYNAMIC_WRITE", "sql:dynamic_select_expr"))
                                    elif not re.match(r"^\s*(?:SELECT|WITH)\b", st, re.IGNORECASE):
                                        sql_writes.add(("DYNAMIC_WRITE", "sql:dynamic_query"))

            # Check `req.body()` / `req.json()` / `req.form()` / `req.stream()`
            if (
                isinstance(sub.func, ast.Attribute)
                and sub.func.attr in ("body", "json", "form", "stream")
                and isinstance(sub.func.value, ast.Name)
                and sub.func.value.id in request_param_names
            ):
                request_raw_reads.add(f"{sub.func.value.id}.{sub.func.attr}()")

            # Resolve callee(s) FIRST (catches aliased `getattr` / `builtins.getattr`,
            # rebound `fn = set_freeze; fn = int`, `[SmsAdapter()][0].send()`, `make_adapter().send()`, etc.)
            callees = self._resolve_expr_symbols(
                sub.func, scope, mod_name, owner_class=owner_class,
                local_containers=local_containers,
            )
            if callees & {"getattr", "builtins.getattr"}:
                if (
                    len(sub.args) >= 2
                    and isinstance(sub.args[1], ast.Constant)
                    and isinstance(sub.args[1].value, str)
                ):
                    record_symbols(
                        self._resolve_expr_symbols(
                            sub, scope, mod_name, owner_class=owner_class,
                            local_containers=local_containers,
                        )
                    )
                else:
                    forbidden_primitives.add("dynamic_getattr")
                non_ga = callees - {"getattr", "builtins.getattr"}
                if not non_ga:
                    continue
                callees = non_ga

            if isinstance(sub.func, ast.Name) and sub.func.id in FORBIDDEN_CALL_NAMES:
                forbidden_primitives.add(sub.func.id)

            record_symbols(callees)

            # Propagate call-site argument types & SQL string constants into indexed callees (R1_1, R1_2)
            for callee_sym in callees:
                if callee_sym not in self.functions:
                    continue
                p_types_map = self.function_param_types.setdefault(callee_sym, {})
                p_consts_map = self.function_param_consts.setdefault(callee_sym, {})
                for idx_a, a_expr in enumerate(sub.args):
                    cur_t = p_types_map.setdefault(idx_a, set())
                    if len(cur_t) < 8:
                        a_types = self._resolve_value_types(
                            a_expr, scope, mod_name, owner_class=owner_class,
                            local_containers=local_containers,
                        )
                        for t in a_types:
                            if t not in _GENERIC_BUILTIN_TYPES and len(cur_t) < 8:
                                cur_t.add(t)
                    cur_c = p_consts_map.setdefault(idx_a, set())
                    if len(cur_c) < 8:
                        a_strs = _eval_str_exprs(
                            a_expr, consts, doc_ids, cross_const, str_container_lookup,
                            call_const_lookup,
                        )
                        for s in a_strs:
                            if any(kw in s.lower() for kw in _SQL_FAST_KEYWORDS) and len(cur_c) < 8:
                                cur_c.add(s)
                for kw in sub.keywords:
                    if not kw.arg:
                        continue
                    cur_t = p_types_map.setdefault(kw.arg, set())
                    if len(cur_t) < 8:
                        a_types = self._resolve_value_types(
                            kw.value, scope, mod_name, owner_class=owner_class,
                            local_containers=local_containers,
                        )
                        for t in a_types:
                            if t not in _GENERIC_BUILTIN_TYPES and len(cur_t) < 8:
                                cur_t.add(t)
                    cur_c = p_consts_map.setdefault(kw.arg, set())
                    if len(cur_c) < 8:
                        a_strs = _eval_str_exprs(
                            kw.value, consts, doc_ids, cross_const, str_container_lookup,
                            call_const_lookup,
                        )
                        for s in a_strs:
                            if any(kw_s in s.lower() for kw_s in _SQL_FAST_KEYWORDS) and len(cur_c) < 8:
                                cur_c.add(s)

            callee_tail = None
            if isinstance(sub.func, ast.Name):
                callee_tail = sub.func.id
            elif isinstance(sub.func, ast.Attribute):
                callee_tail = sub.func.attr

            if callee_tail in _INDIRECT_FIRST_ARG_CALLS and sub.args:
                record_symbols(
                    self._resolve_expr_symbols(
                        sub.args[0], scope, mod_name, owner_class=owner_class,
                        local_containers=local_containers,
                    )
                )
            if callee_tail in _INDIRECT_SECOND_ARG_CALLS and len(sub.args) >= 2:
                record_symbols(
                    self._resolve_expr_symbols(
                        sub.args[1], scope, mod_name, owner_class=owner_class,
                        local_containers=local_containers,
                    )
                )
            if callee_tail in _INDIRECT_TARGET_KWARG_CALLS:
                for kw in sub.keywords:
                    if kw.arg == "target":
                        record_symbols(
                            self._resolve_expr_symbols(
                                kw.value, scope, mod_name, owner_class=owner_class,
                                local_containers=local_containers,
                            )
                        )

        info = FunctionInfo(
            qualname=qualname,
            module=mod_name,
            lineno=fn_node.lineno,
            calls=calls,
            sql_writes=sql_writes,
            card_state_mutations=card_state_mutations,
            forbidden_primitives=forbidden_primitives,
            outbound_http_sinks=outbound_http_sinks,
            request_raw_reads=request_raw_reads,
            request_param_names=request_param_names,
            node=fn_node,
        )
        return info, scope, consts, routers

    def trace_from(
        self,
        entry_qualnames: list[str],
        *,
        allowed_sql_writes: frozenset[tuple[str, str]] | None = None,
    ) -> tuple[list[ReachHit], list[ReachHit], list[ReachHit], list[ReachHit], set[str]]:
        """BFS over the call graph from `entry_qualnames`.

        `allowed_sql_writes`: fail-closed SQL write allowlist; defaults to
        `ALL_LAWFUL_NON_ACTION_SQL_WRITES`. Any `(verb, table)` write outside
        `allowed_sql_writes` is reported as an action sink.

        Returns `(action_hits, model_hits, forbidden_hits, outbound_http_hits, visited)`.
        """
        sql_allow = (
            ALL_LAWFUL_NON_ACTION_SQL_WRITES
            if allowed_sql_writes is None
            else allowed_sql_writes
        )
        action_hits: list[ReachHit] = []
        model_hits: list[ReachHit] = []
        forbidden_hits: list[ReachHit] = []
        outbound_http_hits: list[ReachHit] = []
        seen_action: set[str] = set()
        seen_model: set[str] = set()
        seen_forbidden: set[str] = set()
        seen_http: set[str] = set()

        visited: set[str] = set()
        queue: deque[tuple[str, tuple[str, ...]]] = deque()
        for raw in entry_qualnames:
            qn = self._canonicalize(raw)
            if qn not in visited:
                visited.add(qn)
                queue.append((qn, (qn,)))

        while queue:
            cur, chain = queue.popleft()

            if cur in ACTION_FUNCTION_SINKS and cur not in seen_action:
                seen_action.add(cur)
                action_hits.append(
                    ReachHit(sink=cur, category=ACTION_FUNCTION_SINKS[cur], chain=chain)
                )

            if cur in MODEL_OR_UNDERSTAND_SINKS and cur not in seen_model:
                seen_model.add(cur)
                model_hits.append(
                    ReachHit(
                        sink=cur, category=MODEL_OR_UNDERSTAND_SINKS[cur], chain=chain
                    )
                )

            if (cur in FORBIDDEN_QUALIFIED_CALLS or cur in FORBIDDEN_CALL_NAMES) and (
                cur not in seen_forbidden
            ):
                seen_forbidden.add(cur)
                forbidden_hits.append(
                    ReachHit(sink=cur, category="forbidden_primitive", chain=chain)
                )

            if (
                cur == "packages.spine.api.oidc._fetch"
                and cur not in seen_http
            ):
                seen_http.add(cur)
                outbound_http_hits.append(
                    ReachHit(sink=cur, category="outbound_http_or_llm", chain=chain)
                )

            info = self.functions.get(cur)
            if info is None:
                continue

            for verb, table in sorted(info.sql_writes):
                if verb == "DYNAMIC_WRITE":
                    sink_label = f"sql:{table}"
                    if sink_label not in seen_action:
                        seen_action.add(sink_label)
                        action_hits.append(
                            ReachHit(
                                sink=sink_label,
                                category="sql_dynamic_write",
                                chain=chain + (sink_label,),
                            )
                        )
                elif verb == "SET_SEARCH_PATH":
                    sink_label = f"sql:{table}"
                    if sink_label not in seen_action:
                        seen_action.add(sink_label)
                        action_hits.append(
                            ReachHit(
                                sink=sink_label,
                                category="sql_search_path_mutation",
                                chain=chain + (sink_label,),
                            )
                        )
                elif (verb, table) not in sql_allow:
                    sink_label = f"sql:{verb}:{table}"
                    if sink_label not in seen_action:
                        seen_action.add(sink_label)
                        action_hits.append(
                            ReachHit(
                                sink=sink_label,
                                category="sql_unallowlisted_write",
                                chain=chain + (sink_label,),
                            )
                        )

            for mut in sorted(info.card_state_mutations):
                sink_label = f"sql:{mut}"
                if sink_label not in seen_action:
                    seen_action.add(sink_label)
                    action_hits.append(
                        ReachHit(
                            sink=sink_label,
                            category="sql_card_state_mutation",
                            chain=chain + (sink_label,),
                        )
                    )

            for prim in sorted(info.forbidden_primitives):
                if prim not in seen_forbidden:
                    seen_forbidden.add(prim)
                    forbidden_hits.append(
                        ReachHit(
                            sink=prim,
                            category="forbidden_primitive",
                            chain=chain + (prim,),
                        )
                    )

            for http_sink in sorted(info.outbound_http_sinks):
                if http_sink not in seen_http:
                    seen_http.add(http_sink)
                    outbound_http_hits.append(
                        ReachHit(
                            sink=http_sink,
                            category="outbound_http_or_llm",
                            chain=chain + (http_sink,),
                        )
                    )

            for nxt in sorted(info.calls):
                if nxt not in visited:
                    visited.add(nxt)
                    queue.append((nxt, chain + (nxt,)))

        return action_hits, model_hits, forbidden_hits, outbound_http_hits, visited


# ── Typed-Boundary Schema Validators (Invariants B & D) ──────────────────────
def _is_pydantic_forbid_config(cfg: Any) -> bool:
    if isinstance(cfg, Mapping):
        return cfg.get("extra") == "forbid"
    return getattr(cfg, "extra", None) == "forbid"


# Closed positive allowlists for typed-boundary auditing (Invariants B & D).
_ALLOWED_LEAF_TYPES = (
    str,
    int,
    float,
    bool,
    bytes,
    uuid.UUID,
    datetime.date,
    datetime.datetime,
    datetime.time,
    datetime.timedelta,
    decimal.Decimal,
    pydantic.AwareDatetime,
    type(None),
)
_ALLOWED_CONTAINER_ORIGINS = (
    list,
    tuple,
    set,
    frozenset,
    Sequence,
    typing.Union,
    types.UnionType,
)
_ALLOWED_METADATA_MODULES = frozenset({
    "annotated_types",
    "fastapi.params",
    "pydantic.fields",
    "pydantic.functional_serializers",
})
_ALLOWED_PYDANTIC_VALIDATOR_METADATA = frozenset({
    "AfterValidator",
    "BeforeValidator",
})
_ALLOWED_PYDANTIC_TYPE_METADATA = frozenset({
    "StringConstraints",
    "Strict",
    "AwareDatetime",
    "NaiveDatetime",
    "PositiveInt",
    "NonNegativeInt",
    "FiniteFloat",
})
_FORBIDDEN_METADATA_NAMES = frozenset({
    "SkipValidation",
    "PlainValidator",
    "WrapValidator",
    "InstanceOf",
    "Json",
    "JsonValue",
})


def _has_custom_pydantic_schema_hook(cls_obj: type) -> bool:
    """True iff `cls_obj` (or a non-stdlib/non-Pydantic base) defines custom Pydantic schema hooks."""
    for cls in cls_obj.__mro__:
        c_mod = getattr(cls, "__module__", "") or ""
        if (
            cls is BaseModel
            or c_mod in (
                "builtins",
                "typing",
                "collections",
                "collections.abc",
                "enum",
                "uuid",
                "datetime",
                "decimal",
                "pathlib",
                "ipaddress",
            )
            or c_mod.startswith(("pydantic.", "pydantic_core.", "fastapi.", "starlette."))
        ):
            continue
        for hook_name in (
            "__get_pydantic_core_schema__",
            "__get_pydantic_json_schema__",
            "__get_validators__",
        ):
            if hook_name in cls.__dict__:
                return True
    return False


def _audit_metadata_strict(metadata: Any, trail: str) -> list[str]:
    """Closed positive allowlist for `Annotated` / Pydantic field metadata (forbids
    `SkipValidation`, `pydantic.Json`, and arbitrary custom metadata objects)."""
    errors: list[str] = []
    for item in metadata or ():
        cls = item if isinstance(item, type) else type(item)
        c_mod = getattr(cls, "__module__", "") or ""
        c_name = getattr(cls, "__name__", "") or ""
        if c_name in _FORBIDDEN_METADATA_NAMES or item is Json or isinstance(item, Json):
            errors.append(f"{trail}: forbidden metadata {c_mod}.{c_name}")
            continue
        if _has_custom_pydantic_schema_hook(cls):
            errors.append(
                f"{trail}: custom Pydantic schema metadata {c_mod}.{cls.__qualname__} is forbidden"
            )
            continue
        if c_mod in _ALLOWED_METADATA_MODULES:
            continue
        if (
            c_mod == "pydantic.functional_validators"
            and c_name in _ALLOWED_PYDANTIC_VALIDATOR_METADATA
        ):
            continue
        if c_mod == "pydantic.types" and c_name in _ALLOWED_PYDANTIC_TYPE_METADATA:
            continue
        errors.append(
            f"{trail}: non-allowlisted metadata {c_mod}.{cls.__qualname__} is forbidden"
        )
    return errors


def _audit_annotation_strict(
    ann: Any,
    trail: str,
    *,
    require_base_model: bool = False,
    seen_types: set[Any] | None = None,
) -> list[str]:
    """Closed positive-allowlist recursive audit of FastAPI parameter & Pydantic field annotations."""
    errors: list[str] = []
    if seen_types is None:
        seen_types = set()

    if (
        ann is Any
        or ann is object
        or ann is Json
        or isinstance(ann, Json)
        or ann is JsonValue
        or ann is inspect.Parameter.empty
        or isinstance(ann, (str, typing.ForwardRef))
    ):
        errors.append(f"{trail}: untyped/permissive or unresolved annotation {ann!r}")
        return errors

    # Unwrap PEP 695 / typing_extensions `TypeAliasType` (rejecting `JsonValue`)
    if hasattr(ann, "__value__") and type(ann).__name__ == "TypeAliasType":
        if getattr(ann, "__name__", None) == "JsonValue":
            errors.append(f"{trail}: permissive JsonValue annotation is forbidden")
            return errors
        if ann in seen_types:
            return errors
        seen_types.add(ann)
        return _audit_annotation_strict(
            ann.__value__, trail, require_base_model=require_base_model, seen_types=seen_types
        )

    origin = typing.get_origin(ann)
    args = typing.get_args(ann)

    if origin is typing.Annotated and args:
        errors.extend(_audit_metadata_strict(args[1:], trail))
        errors.extend(
            _audit_annotation_strict(
                args[0], trail, require_base_model=require_base_model, seen_types=seen_types
            )
        )
        return errors

    if origin is typing.Literal:
        if require_base_model:
            errors.append(f"{trail}: action body must be a Pydantic BaseModel, got {ann!r}")
        elif not args:
            errors.append(f"{trail}: empty Literal annotation")
        return errors

    if origin in _ALLOWED_CONTAINER_ORIGINS:
        if not args:
            errors.append(f"{trail}: unparameterized container annotation {ann!r}")
            return errors
        non_none = [a for a in args if a is not type(None)]
        if require_base_model:
            if not non_none or not all(
                (
                    isinstance(a, type) and issubclass(a, BaseModel)
                )
                or (
                    typing.get_origin(a) is typing.Annotated
                    and typing.get_args(a)
                    and isinstance(typing.get_args(a)[0], type)
                    and issubclass(typing.get_args(a)[0], BaseModel)
                )
                for a in non_none
            ):
                errors.append(
                    f"{trail}: action body must be a Pydantic BaseModel, got {ann!r}"
                )
                return errors
        for a in non_none:
            if a is Ellipsis:
                continue
            errors.extend(
                _audit_annotation_strict(
                    a, trail, require_base_model=False, seen_types=seen_types
                )
            )
        return errors

    if origin is not None:
        errors.append(f"{trail}: non-allowlisted generic annotation {ann!r}")
        return errors

    # Pydantic BaseModel
    if isinstance(ann, type) and issubclass(ann, BaseModel):
        if ann in seen_types:
            return errors
        seen_types.add(ann)
        if _has_custom_pydantic_schema_hook(ann):
            errors.append(
                f"{trail}: Pydantic model {ann.__name__} defines custom schema hook (forbidden)"
            )
        if not _is_pydantic_forbid_config(ann.model_config):
            errors.append(
                f"{trail}: Pydantic model {ann.__name__} must set extra='forbid' "
                f"(found {ann.model_config.get('extra')!r})"
            )
        for field_name, field_info in ann.model_fields.items():
            f_trail = f"{trail}.{ann.__name__}.{field_name}"
            errors.extend(_audit_metadata_strict(field_info.metadata, f_trail))
            errors.extend(
                _audit_annotation_strict(
                    field_info.annotation,
                    f_trail,
                    require_base_model=False,
                    seen_types=seen_types,
                )
            )
        return errors

    # TypedDict — forbid as action body; on nested fields require extra='forbid' + strict fields
    if typing.is_typeddict(ann):
        if ann in seen_types:
            return errors
        seen_types.add(ann)
        if require_base_model:
            errors.append(
                f"{trail}: action body must be a Pydantic BaseModel, got TypedDict {ann.__name__}"
            )
            return errors
        if _has_custom_pydantic_schema_hook(ann):
            errors.append(
                f"{trail}: TypedDict {ann.__name__} defines custom schema hook (forbidden)"
            )
        if not _is_pydantic_forbid_config(getattr(ann, "__pydantic_config__", None)):
            errors.append(
                f"{trail}: TypedDict {ann.__name__} must set __pydantic_config__=ConfigDict(extra='forbid')"
            )
        hints = typing.get_type_hints(ann, include_extras=True)
        for fname, ftype in hints.items():
            errors.extend(
                _audit_annotation_strict(
                    ftype,
                    f"{trail}.{ann.__name__}.{fname}",
                    require_base_model=False,
                    seen_types=seen_types,
                )
            )
        return errors

    # Dataclasses — forbid as action body; on nested fields require extra='forbid' + strict fields
    if isinstance(ann, type) and dataclasses.is_dataclass(ann):
        if ann in seen_types:
            return errors
        seen_types.add(ann)
        if require_base_model:
            errors.append(
                f"{trail}: action body must be a Pydantic BaseModel, got dataclass {ann.__name__}"
            )
            return errors
        if _has_custom_pydantic_schema_hook(ann):
            errors.append(
                f"{trail}: dataclass {ann.__name__} defines custom schema hook (forbidden)"
            )
        if not _is_pydantic_forbid_config(getattr(ann, "__pydantic_config__", None)):
            errors.append(
                f"{trail}: dataclass {ann.__name__} must set __pydantic_config__=ConfigDict(extra='forbid')"
            )
        hints = typing.get_type_hints(ann, include_extras=True)
        for f in dataclasses.fields(ann):
            ftype = hints.get(f.name, f.type)
            errors.extend(
                _audit_annotation_strict(
                    ftype,
                    f"{trail}.{ann.__name__}.{f.name}",
                    require_base_model=False,
                    seen_types=seen_types,
                )
            )
        return errors

    if require_base_model:
        errors.append(f"{trail}: action body must be a Pydantic BaseModel, got {ann!r}")
        return errors

    # Closed positive allowlist of scalar / Enum leaf types (forbids `SkipValidation`,
    # custom `__get_pydantic_core_schema__`, `NamedTuple`, bare `deque`/`dict`/`list`/etc.).
    if ann in _ALLOWED_LEAF_TYPES:
        return errors
    if (
        isinstance(ann, type)
        and issubclass(ann, enum.Enum)
        and not _has_custom_pydantic_schema_hook(ann)
    ):
        return errors

    errors.append(f"{trail}: non-allowlisted type {ann!r} is forbidden")
    return errors


def _branch_unconditionally_rejects(stmts: list[ast.stmt]) -> bool:
    """True iff `stmts` contains ONLY a single unconditional terminating statement:
    `raise HTTPException(...)` or `return ...Response(status_code=4xx)` (no preceding calls!)."""
    if len(stmts) != 1:
        return False
    stmt = stmts[0]
    if isinstance(stmt, ast.Raise):
        exc = stmt.exc
        if isinstance(exc, ast.Call):
            parts = _dotted_name(exc.func)
            if parts and parts[-1] == "HTTPException":
                return True
        elif isinstance(exc, ast.Name) and exc.id == "HTTPException":
            return True
    elif isinstance(stmt, ast.Return) and isinstance(stmt.value, ast.Call):
        parts = _dotted_name(stmt.value.func)
        if parts and parts[-1].endswith("Response"):
            for kw in stmt.value.keywords:
                if (
                    kw.arg == "status_code"
                    and isinstance(kw.value, ast.Constant)
                    and isinstance(kw.value.value, int)
                    and 400 <= kw.value.value < 500
                ):
                    return True
    return False


def _member_route_checks_closed_buttons(
    fn_info: FunctionInfo | None,
    param_name: str,
    graph: SpineCallGraph,
) -> bool:
    """Verify `ride_back_answer` enforces a real rejecting guard as its VERY FIRST
    executable statement (after an optional docstring):
    `if <param> not in ride_back.BUTTONS: raise HTTPException(...)` (or 4xx return)
    against canonical `packages.spine.ride_back.BUTTONS` with zero preceding statements."""
    if fn_info is None:
        return False
    body = fn_info.node.body
    if not body:
        return False
    start_idx = 0
    if (
        isinstance(body[0], ast.Expr)
        and isinstance(body[0].value, ast.Constant)
        and isinstance(body[0].value.value, str)
    ):
        start_idx = 1
    if start_idx >= len(body):
        return False
    first_stmt = body[start_idx]
    if not isinstance(first_stmt, ast.If):
        return False

    mod_scope = graph.module_exports.get(fn_info.module, {})

    def is_real_ride_back_buttons(expr: ast.AST) -> bool:
        syms = graph._resolve_expr_symbols(
            expr, mod_scope, fn_info.module, owner_class=None
        )
        return "packages.spine.ride_back.BUTTONS" in syms

    test = first_stmt.test
    # Pattern 1: `if word not in ride_back.BUTTONS: raise HTTPException(...)`
    if (
        isinstance(test, ast.Compare)
        and len(test.ops) == 1
        and len(test.comparators) == 1
        and isinstance(test.left, ast.Name)
        and test.left.id == param_name
        and is_real_ride_back_buttons(test.comparators[0])
    ):
        if isinstance(test.ops[0], ast.NotIn) and _branch_unconditionally_rejects(first_stmt.body):
            return True
        if isinstance(test.ops[0], ast.In) and _branch_unconditionally_rejects(first_stmt.orelse):
            return True
    # Pattern 2: `if not (word in ride_back.BUTTONS): raise HTTPException(...)`
    if (
        isinstance(test, ast.UnaryOp)
        and isinstance(test.op, ast.Not)
        and isinstance(test.operand, ast.Compare)
        and len(test.operand.ops) == 1
        and len(test.operand.comparators) == 1
        and isinstance(test.operand.ops[0], ast.In)
        and isinstance(test.operand.left, ast.Name)
        and test.operand.left.id == param_name
        and is_real_ride_back_buttons(test.operand.comparators[0])
        and _branch_unconditionally_rejects(first_stmt.body)
    ):
        return True
    return False


def _signature_connection_params(call_obj: Any) -> set[str]:
    """Return parameter names annotated with `HTTPConnection` (or `Request`/`WebSocket` subclasses)."""
    if call_obj is None:
        return set()
    found: set[str] = set()
    try:
        unw = inspect.unwrap(call_obj)
        sig = inspect.signature(unw)
        try:
            hints = typing.get_type_hints(unw, include_extras=True)
        except Exception:
            hints = {}
        for pname, param in sig.parameters.items():
            ann = hints.get(pname, param.annotation)
            origin = typing.get_origin(ann)
            if origin is typing.Annotated:
                a_args = typing.get_args(ann)
                if a_args:
                    ann = a_args[0]
            if isinstance(ann, type) and issubclass(ann, HTTPConnection):
                found.add(pname)
    except (TypeError, ValueError):
        pass
    return found


def audit_action_route_boundary(
    route: ResolvedRoute,
    surface: str,
    graph: SpineCallGraph,
) -> list[str]:
    """Check Invariants B & D recursively across the FULL FastAPI `Dependant` tree."""
    violations: list[str] = []

    if surface not in ("operator_typed_action", "member_surface"):
        violations.append(
            f"{route.key}: action-reaching route is classified as {surface!r}, "
            "not an authorized acting surface"
        )
        return violations

    root_dep = route.dependant
    if root_dep is None:
        violations.append(
            f"{route.key}: action-reaching route has no FastAPI Dependant "
            f"(route_type={route.route_type})"
        )
        return violations

    all_nodes = iter_dependant_tree(root_dep)

    if surface == "operator_typed_action":
        if not has_operator_dependency(root_dep):
            violations.append(
                f"{route.key}: operator action route is missing Depends(require_operator)"
            )
    elif surface == "member_surface":
        # Capability-token member surface: UUID path token + closed enum/buttons word,
        # ZERO body/query/header/cookie/Request/HTTPConnection/WebSocket across ALL Dependant nodes!
        all_path_params: list[tuple[str, Any, FunctionInfo | None, str]] = []
        for idx, node in enumerate(all_nodes):
            is_root = idx == 0
            node_call = getattr(node, "call", None)
            node_qn = route.endpoint_qualname if is_root else _endpoint_qualname(node_call)
            node_label = route.key if is_root else f"{route.key} [dep:{node_qn}]"
            node_fn_info = graph.functions.get(node_qn or "")
            for p in getattr(node, "path_params", ()) or ():
                all_path_params.append((p.name, p.field_info.annotation, node_fn_info, node_label))

        if not all_path_params or not any(
            getattr(ann, "__name__", None) == "UUID" for _n, ann, _fi, _lbl in all_path_params
        ):
            violations.append(
                f"{route.key}: member action surface lacks a typed UUID capability token"
            )
        for pname, pann, node_fn_info, node_label in all_path_params:
            if getattr(pann, "__name__", None) == "UUID":
                continue
            origin = typing.get_origin(pann)
            is_closed_enum = origin is typing.Literal or (
                isinstance(pann, type) and issubclass(pann, enum.Enum)
            )
            if not is_closed_enum and not _member_route_checks_closed_buttons(
                node_fn_info, pname, graph
            ):
                violations.append(
                    f"{node_label}: member surface path param {pname!r} ({pann!r}) must be "
                    "a closed Literal/Enum or guarded against ride_back.BUTTONS"
                )
        for node in all_nodes:
            for forbidden_group in (
                "body_params",
                "query_params",
                "header_params",
                "cookie_params",
            ):
                if getattr(node, forbidden_group, None):
                    violations.append(
                        f"{route.key}: member action surface must not accept {forbidden_group}"
                    )
            if getattr(node, "request_param_name", None) is not None:
                violations.append(
                    f"{route.key}: member action surface must not accept raw Request"
                )
            if getattr(node, "http_connection_param_name", None) is not None:
                violations.append(
                    f"{route.key}: member action surface must not accept raw HTTPConnection"
                )
            if getattr(node, "websocket_param_name", None) is not None:
                violations.append(
                    f"{route.key}: member action surface must not accept WebSocket"
                )

    # Walk EVERY Dependant node (root + every nested Depends(...)) for strict typing,
    # forbidden WebSockets, and forbidden raw Request / HTTPConnection reads!
    for idx, node in enumerate(all_nodes):
        is_root = idx == 0
        node_call = getattr(node, "call", None)
        node_qn = route.endpoint_qualname if is_root else _endpoint_qualname(node_call)
        node_label = route.key if is_root else f"{route.key} [dep:{node_qn}]"
        fn_info = graph.functions.get(node_qn or "")

        if getattr(node, "websocket_param_name", None) is not None:
            violations.append(f"{node_label}: action route/dependency must not accept WebSocket")

        for param in getattr(node, "body_params", ()) or ():
            violations.extend(
                _audit_metadata_strict(param.field_info.metadata, f"{node_label} body:{param.name}")
            )
            violations.extend(
                _audit_annotation_strict(
                    param.field_info.annotation,
                    f"{node_label} body:{param.name}",
                    require_base_model=True,
                )
            )
        for group_name in ("path_params", "query_params", "header_params", "cookie_params"):
            for param in getattr(node, group_name, ()) or ():
                violations.extend(
                    _audit_metadata_strict(
                        param.field_info.metadata, f"{node_label} {group_name}:{param.name}"
                    )
                )
                violations.extend(
                    _audit_annotation_strict(
                        param.field_info.annotation,
                        f"{node_label} {group_name}:{param.name}",
                        require_base_model=False,
                    )
                )

        dep_req_name = getattr(node, "request_param_name", None)
        dep_conn_name = getattr(node, "http_connection_param_name", None)
        sig_conn_names = _signature_connection_params(node_call)
        ast_req_names = fn_info.request_param_names if fn_info else set()
        ast_raw_reads = fn_info.request_raw_reads if fn_info else set()
        raw_param_names = set(ast_req_names) | sig_conn_names
        if dep_req_name:
            raw_param_names.add(dep_req_name)
        if dep_conn_name:
            raw_param_names.add(dep_conn_name)

        extra_reads: set[str] = set()
        if raw_param_names and fn_info is not None:
            for sub in ast.walk(fn_info.node):
                if (
                    isinstance(sub, ast.Call)
                    and isinstance(sub.func, ast.Attribute)
                    and sub.func.attr in ("body", "json", "form", "stream")
                    and isinstance(sub.func.value, ast.Name)
                    and sub.func.value.id in raw_param_names
                ):
                    extra_reads.add(f"{sub.func.value.id}.{sub.func.attr}()")
        all_raw_reads = ast_raw_reads | extra_reads
        has_raw_req = bool(raw_param_names) or bool(all_raw_reads)

        if has_raw_req:
            if not is_root and node_call is require_operator:
                continue
            if is_root and route.key in GOVERNED_HANDOFF_STRICT_BODY_ROUTES and dep_conn_name is None:
                target_fn, validator_fn = GOVERNED_HANDOFF_STRICT_BODY_ROUTES[route.key]
                if fn_info is None:
                    violations.append(f"{route.key}: handler AST missing for strict-body audit")
                else:
                    if "packages.spine.triage.handoff.parse_body" not in fn_info.calls:
                        violations.append(
                            f"{route.key}: governed handoff route must parse raw bytes via "
                            "packages.spine.triage.handoff.parse_body"
                        )
                    if any(
                        r.endswith(".json()")
                        or r.endswith(".form()")
                        or r.endswith(".stream()")
                        for r in all_raw_reads
                    ):
                        violations.append(
                            f"{route.key}: governed handoff route must not call .json()/.form()/.stream()"
                        )
                    if target_fn not in fn_info.calls:
                        violations.append(
                            f"{route.key}: governed handoff route missing expected call {target_fn}"
                        )
                    target_info = graph.functions.get(target_fn)
                    if target_info is None or validator_fn not in target_info.calls:
                        violations.append(
                            f"{route.key}: {target_fn} must validate body via {validator_fn}"
                        )
            else:
                violations.append(
                    f"{node_label}: action-reaching route/dependency accepts raw Request/HTTPConnection "
                    f"(req={dep_req_name!r}, conn={dep_conn_name!r}, "
                    f"params={sorted(raw_param_names)}, reads={sorted(all_raw_reads)}) "
                    "instead of a validated Pydantic BaseModel"
                )

    return violations


# ── Route-Attached Extra Execution Callables (Validators, response_class, APIRoute) ─
def _collect_route_extra_callables(route: ResolvedRoute) -> list[tuple[str, str | None, Any]]:
    """Collect ALL implicit execution callables attached to a FastAPI route:
    1. Pydantic `@field_validator`, `@model_validator`, serializers, and `Annotated[..., *Validator(...)]`
       on every request/dependency/response model and parameter.
    2. Custom `route.response_class` methods (`render`, `__init__`, `__call__`, etc.).
    3. Custom `APIRoute` subclass methods (`get_route_handler`, `handle`, `__call__`, etc.).
    """
    found: list[tuple[str, str | None, Any]] = []
    seen_qns: set[tuple[str, str | None]] = set()
    seen_types: set[Any] = set()

    def add_callable(tag: str, fn_obj: Any) -> None:
        if fn_obj is None:
            return
        if isinstance(fn_obj, property):
            fn_obj = fn_obj.fget
        elif isinstance(fn_obj, functools.cached_property):
            fn_obj = fn_obj.func
        if fn_obj is None:
            return
        for qn, layer in _callable_layer_qualnames(fn_obj):
            if qn and qn.startswith(("fastapi.", "starlette.", "pydantic.", "builtins.")):
                continue
            key = (tag, qn)
            if key not in seen_qns:
                seen_qns.add(key)
                found.append((tag, qn, layer))

    def inspect_custom_pydantic_schema_hooks(cls_obj: type) -> None:
        for cls in cls_obj.__mro__:
            c_mod = getattr(cls, "__module__", "") or ""
            if c_mod in ("builtins", "typing", "collections", "collections.abc", "enum", "uuid", "datetime", "decimal", "pathlib", "ipaddress") or c_mod.startswith(
                ("pydantic.", "pydantic_core.", "fastapi.", "starlette.")
            ) or cls is BaseModel:
                continue
            for hook_name in (
                "__get_pydantic_core_schema__",
                "__get_pydantic_json_schema__",
                "__get_validators__",
            ):
                if hook_name in cls.__dict__:
                    hook_fn = getattr(cls, hook_name, None)
                    if callable(hook_fn):
                        add_callable(f"pydantic_hook:{cls_obj.__name__}.{hook_name}", hook_fn)

    def walk_metadata(meta_seq: Any, label: str) -> None:
        for item in meta_seq or ():
            fn = getattr(item, "func", None)
            if callable(fn):
                add_callable(f"{label}[validator]", fn)
            item_dict = getattr(item, "__dict__", None)
            if isinstance(item_dict, dict):
                for hook_name in (
                    "__get_pydantic_core_schema__",
                    "__get_pydantic_json_schema__",
                    "__get_validators__",
                ):
                    inst_hook = item_dict.get(hook_name)
                    if callable(inst_hook):
                        add_callable(f"{label}[inst:{hook_name}]", inst_hook)
            item_cls = item if isinstance(item, type) else type(item)
            inspect_custom_pydantic_schema_hooks(item_cls)

    def walk_ann(ann: Any, label: str) -> None:
        if ann is None or ann is inspect.Parameter.empty or isinstance(ann, (str, typing.ForwardRef)):
            return
        if hasattr(ann, "__value__") and type(ann).__name__ == "TypeAliasType":
            if ann in seen_types:
                return
            seen_types.add(ann)
            walk_ann(ann.__value__, label)
            return
        origin = typing.get_origin(ann)
        args = typing.get_args(ann)
        if origin is typing.Annotated and args:
            walk_metadata(args[1:], label)
            walk_ann(args[0], label)
            return
        if isinstance(ann, type) and issubclass(ann, BaseModel):
            if ann in seen_types:
                return
            seen_types.add(ann)
            inspect_custom_pydantic_schema_hooks(ann)
            decs = getattr(ann, "__pydantic_decorators__", None)
            if decs is not None:
                for attr_name in (
                    "field_validators",
                    "model_validators",
                    "validators",
                    "field_serializers",
                    "model_serializers",
                    "root_validators",
                    "computed_fields",
                ):
                    group = getattr(decs, attr_name, None)
                    if isinstance(group, dict):
                        for d_name, dec_obj in group.items():
                            fn = getattr(dec_obj, "func", None)
                            if fn is not None:
                                add_callable(f"pydantic:{ann.__name__}.{d_name}", fn)
                    elif isinstance(group, (list, tuple)):
                        for dec_obj in group:
                            fn = getattr(dec_obj, "func", None)
                            if fn is not None:
                                add_callable(f"pydantic:{ann.__name__}.{attr_name}", fn)
            for cf_name, cf_info in (getattr(ann, "model_computed_fields", None) or {}).items():
                wrapped_prop = getattr(cf_info, "wrapped_property", None)
                if wrapped_prop is not None:
                    add_callable(f"pydantic:{ann.__name__}.{cf_name}[computed]", wrapped_prop)
            for cls in ann.__mro__:
                c_mod = getattr(cls, "__module__", "") or ""
                if cls is BaseModel or c_mod.startswith(("pydantic.", "builtins")):
                    continue
                for hook_name in ("model_post_init", "__init__", "__new__"):
                    if hook_name in cls.__dict__:
                        add_callable(
                            f"pydantic:{ann.__name__}.{hook_name}",
                            getattr(cls, hook_name),
                        )
            for fname, finfo in ann.model_fields.items():
                if callable(getattr(finfo, "default_factory", None)):
                    add_callable(
                        f"pydantic:{ann.__name__}.{fname}[default_factory]",
                        finfo.default_factory,
                    )
                walk_metadata(finfo.metadata, f"pydantic:{ann.__name__}.{fname}")
                walk_ann(finfo.annotation, f"pydantic:{ann.__name__}.{fname}")
            return
        if typing.is_typeddict(ann) or (
            isinstance(ann, type)
            and (dataclasses.is_dataclass(ann) or (issubclass(ann, tuple) and hasattr(ann, "_fields")))
        ):
            if ann in seen_types:
                return
            seen_types.add(ann)
            inspect_custom_pydantic_schema_hooks(ann)
            if dataclasses.is_dataclass(ann):
                for cls in ann.__mro__:
                    c_mod = getattr(cls, "__module__", "") or ""
                    if c_mod.startswith(("builtins", "pydantic.")):
                        continue
                    for hook_name in ("__post_init__", "__init__", "__new__"):
                        if hook_name in cls.__dict__:
                            hook_fn = getattr(cls, hook_name)
                            # Skip dataclass-generated default `__init__` (which has `<string>` filename)
                            code_obj = getattr(hook_fn, "__code__", None)
                            if (
                                hook_name == "__init__"
                                and code_obj is not None
                                and code_obj.co_filename == "<string>"
                            ):
                                continue
                            add_callable(
                                f"dataclass:{ann.__name__}.{hook_name}",
                                hook_fn,
                            )
                for dc_f in dataclasses.fields(ann):
                    if dc_f.default_factory is not dataclasses.MISSING and callable(
                        dc_f.default_factory
                    ):
                        add_callable(
                            f"dataclass:{ann.__name__}.{dc_f.name}[default_factory]",
                            dc_f.default_factory,
                        )
            try:
                hints = typing.get_type_hints(ann, include_extras=True)
            except Exception:
                hints = {}
            for fname, ftype in hints.items():
                walk_ann(ftype, f"{ann.__name__}.{fname}")
            return
        if isinstance(ann, type):
            if ann not in seen_types:
                seen_types.add(ann)
                inspect_custom_pydantic_schema_hooks(ann)
        if origin is not None:
            for a in args:
                if a is not type(None) and a is not Ellipsis:
                    walk_ann(a, label)

    # 1. All request & dependency parameter annotations + response_model + return annotation
    for node in iter_dependant_tree(route.dependant):
        for group_name in ("body_params", "path_params", "query_params", "header_params", "cookie_params"):
            for param in getattr(node, group_name, ()) or ():
                if callable(getattr(param.field_info, "default_factory", None)):
                    add_callable(
                        f"param:{param.name}[default_factory]",
                        param.field_info.default_factory,
                    )
                walk_metadata(param.field_info.metadata, f"param:{param.name}")
                walk_ann(param.field_info.annotation, f"param:{param.name}")

    route_obj = route.route_obj
    orig_route = getattr(route_obj, "original_route", route_obj) if route_obj is not None else None
    for candidate_route in (route_obj, orig_route):
        if candidate_route is None:
            continue
        rm = getattr(candidate_route, "response_model", None)
        if rm is not None:
            walk_ann(rm, "response_model")
    if route.endpoint is not None:
        try:
            ret_ann = typing.get_type_hints(inspect.unwrap(route.endpoint), include_extras=True).get("return")
            if ret_ann is not None:
                walk_ann(ret_ann, "return_annotation")
        except Exception:
            pass

    # 2. Custom `response_class`
    for candidate_route in (route_obj, orig_route):
        if candidate_route is None:
            continue
        rc = getattr(candidate_route, "response_class", None)
        rc = getattr(rc, "value", rc)
        if rc is None:
            continue
        if isinstance(rc, type):
            if not getattr(rc, "__module__", "").startswith(("fastapi.", "starlette.", "builtins")):
                for cls in rc.__mro__:
                    if getattr(cls, "__module__", "").startswith(
                        ("fastapi.", "starlette.", "builtins")
                    ):
                        continue
                    for m_name, raw_member in cls.__dict__.items():
                        member = getattr(cls, m_name, raw_member)
                        if callable(member) and not isinstance(member, type):
                            add_callable(f"response_class:{rc.__name__}.{m_name}", member)
        elif callable(rc) and not getattr(rc, "__module__", "").startswith(
            ("fastapi.", "starlette.", "builtins")
        ):
            add_callable(f"response_class:{getattr(rc, '__name__', rc)}", rc)

    # 3. Custom `APIRoute` / `Route` subclass (`APIRouter(route_class=...)`)
    if orig_route is not None:
        r_cls = type(orig_route)
        if not getattr(r_cls, "__module__", "").startswith(("fastapi.", "starlette.", "builtins")):
            for cls in r_cls.__mro__:
                if getattr(cls, "__module__", "").startswith(
                    ("fastapi.", "starlette.", "builtins")
                ):
                    continue
                for m_name, raw_member in cls.__dict__.items():
                    member = getattr(cls, m_name, raw_member)
                    if callable(member) and not isinstance(member, type):
                        add_callable(f"route_class:{r_cls.__name__}.{m_name}", member)

    return found


# ── App-Level Hooks Audit (Middleware, Exception Handlers, Lifespan) ─────────
def _unwrap_custom_lifespans(lifespan_obj: Any) -> list[Any]:
    """Recursively unwrap FastAPI `_merge_lifespan_context` closures and skip `_DefaultLifespan`."""
    custom: list[Any] = []
    seen: set[int] = set()

    def walk(cur: Any) -> None:
        if cur is None or id(cur) in seen:
            return
        seen.add(id(cur))
        unw = inspect.unwrap(cur)
        mod = getattr(unw, "__module__", "") or getattr(type(unw), "__module__", "")
        qual = getattr(unw, "__qualname__", "") or getattr(type(unw), "__qualname__", "")
        if mod in ("fastapi.routing", "starlette.routing") and "_DefaultLifespan" in qual:
            return
        if mod in ("fastapi.routing", "starlette.routing") and "_merge_lifespan_context" in qual:
            for cell in getattr(unw, "__closure__", None) or ():
                try:
                    walk(cell.cell_contents)
                except ValueError:
                    pass
            return
        custom.append(cur)

    walk(lifespan_obj)
    return custom


def _audit_app_hooks(
    target_app: FastAPI,
    graph: SpineCallGraph,
) -> tuple[list[str], list[str], list[str], list[str]]:
    """Audit `user_middleware`, `exception_handlers`, `lifespan_context`, `on_startup`, `on_shutdown`
    on `target_app` AND recursively on any `Mount`ed or `Host`-mounted sub-apps."""
    hook_action_violations: list[str] = []
    hook_model_violations: list[str] = []
    hook_forbidden_violations: list[str] = []
    hook_unindexed: list[str] = []
    seen_apps: set[int] = set()

    def check_one_qn(label: str, fn_obj: Any, qualname: str | None) -> None:
        if not qualname or qualname not in graph.functions:
            hook_unindexed.append(f"{label} -> {qualname or repr(fn_obj)}")
            return
        a_hits, m_hits, f_hits, h_hits, _v = graph.trace_from(
            [qualname], allowed_sql_writes=frozenset()
        )
        for hit in a_hits:
            hook_action_violations.append(
                f"{label} reaches action sink {hit.sink} [{hit.category}] via {' -> '.join(hit.chain)}"
            )
        for hit in m_hits:
            hook_model_violations.append(
                f"{label} reaches model/LLM sink {hit.sink} [{hit.category}] via {' -> '.join(hit.chain)}"
            )
        for hit in h_hits:
            hook_model_violations.append(
                f"{label} reaches outbound HTTP/LLM sink {hit.sink} via {' -> '.join(hit.chain)}"
            )
        for hit in f_hits:
            hook_forbidden_violations.append(
                f"{label} reaches forbidden primitive {hit.sink} via {' -> '.join(hit.chain)}"
            )

    def check_callable(label: str, fn_obj: Any, explicit_qn: str | None = None) -> None:
        if explicit_qn is not None:
            check_one_qn(label, fn_obj, explicit_qn)
            return
        layers = _callable_layer_qualnames(fn_obj)
        if not layers:
            check_one_qn(label, fn_obj, _endpoint_qualname(fn_obj))
            return
        for qn, layer in layers:
            check_one_qn(label, layer, qn)

    def audit_one(cur_app: Any, prefix: str) -> None:
        if cur_app is None or id(cur_app) in seen_apps:
            return
        seen_apps.add(id(cur_app))

        def check_callable_type(label: str, cls_obj: type) -> None:
            """Audit a callable `type` (including metaclass `__call__`, `__new__`, `__init__`, `__call__`, `dispatch`)."""
            c_mod = getattr(cls_obj, "__module__", "") or ""
            if c_mod.startswith(("builtins", "starlette.", "fastapi.")):
                return
            c_qn = f"{c_mod}.{cls_obj.__qualname__}"
            found_any = False
            for m_name in ("__new__", "__init__", "__call__", "dispatch"):
                m_qn = graph._resolve_class_method(c_qn, m_name)
                if m_qn and m_qn in graph.functions:
                    check_callable(f"{label}.{m_name}", cls_obj, explicit_qn=m_qn)
                    found_any = True
            meta = type(cls_obj)
            if meta is not type:
                meta_mod = getattr(meta, "__module__", "") or ""
                if not meta_mod.startswith(("builtins", "starlette.", "fastapi.")):
                    meta_qn = f"{meta_mod}.{meta.__qualname__}"
                    for m_name in ("__call__", "__new__", "__init__"):
                        mm_qn = graph._resolve_class_method(meta_qn, m_name)
                        if mm_qn and mm_qn in graph.functions:
                            check_callable(f"{label}[meta:{meta.__name__}.{m_name}]", meta, explicit_qn=mm_qn)
                            found_any = True
            if not found_any:
                hook_unindexed.append(f"{label} -> {c_qn}")

        # 1. Middleware (`user_middleware`) — inspect BOTH positional `mw.args` AND `mw.kwargs`,
        #    INCLUDING callable `type` / metaclass objects (G1_2)!
        for mw in getattr(cur_app, "user_middleware", ()) or ():
            mw_cls = mw.cls
            mw_args = getattr(mw, "args", ()) or ()
            mw_kwargs = getattr(mw, "kwargs", None) or {}
            found_hook_callable = False
            for arg_idx, arg_val in enumerate(mw_args):
                if isinstance(arg_val, type):
                    if not (getattr(arg_val, "__module__", "") or "").startswith(
                        ("builtins", "starlette.", "fastapi.")
                    ):
                        found_hook_callable = True
                        check_callable_type(
                            f"{prefix}middleware:{mw_cls.__name__}(arg[{arg_idx}]:{arg_val.__name__})",
                            arg_val,
                        )
                elif callable(arg_val):
                    found_hook_callable = True
                    check_callable(
                        f"{prefix}middleware:{mw_cls.__name__}(arg[{arg_idx}])",
                        arg_val,
                    )
            for kw_name, kw_val in mw_kwargs.items():
                if isinstance(kw_val, type):
                    if not (getattr(kw_val, "__module__", "") or "").startswith(
                        ("builtins", "starlette.", "fastapi.")
                    ):
                        found_hook_callable = True
                        check_callable_type(
                            f"{prefix}middleware:{mw_cls.__name__}({kw_name}:{kw_val.__name__})",
                            kw_val,
                        )
                elif callable(kw_val):
                    found_hook_callable = True
                    check_callable(
                        f"{prefix}middleware:{mw_cls.__name__}({kw_name})",
                        kw_val,
                    )
            cls_mod = getattr(mw_cls, "__module__", "")
            if cls_mod.startswith(("starlette.", "fastapi.")):
                continue
            check_callable_type(f"{prefix}middleware:{mw_cls.__name__}", mw_cls)

        # 2. Exception handlers
        for exc_key, handler in (getattr(cur_app, "exception_handlers", None) or {}).items():
            if handler in FASTAPI_BUILTIN_EXCEPTION_HANDLERS:
                continue
            eh_label = f"{prefix}exception_handler:{getattr(exc_key, '__name__', exc_key)}"
            if isinstance(handler, type):
                check_callable_type(eh_label, handler)
            else:
                check_callable(eh_label, handler)

        # 3. Startup / shutdown / lifespan / router.default hooks (G1_3 & mounted Router!)
        router = getattr(cur_app, "router", None) or (
            cur_app if isinstance(cur_app, Router) else None
        )
        if router is not None:
            r_default = getattr(router, "default", None)
            r_default_raw = getattr(r_default, "__func__", r_default)
            if r_default is not None and r_default_raw is not Router.not_found:
                if isinstance(r_default, type):
                    check_callable_type(f"{prefix}router.default:{r_default.__name__}", r_default)
                else:
                    check_callable(f"{prefix}router.default", r_default)
        for fn in list(getattr(router, "on_startup", ()) or ()):
            if isinstance(fn, type):
                check_callable_type(f"{prefix}on_startup:{fn.__name__}", fn)
            else:
                check_callable(f"{prefix}on_startup", fn)
        for fn in list(getattr(router, "on_shutdown", ()) or ()):
            if isinstance(fn, type):
                check_callable_type(f"{prefix}on_shutdown:{fn.__name__}", fn)
            else:
                check_callable(f"{prefix}on_shutdown", fn)

        lifespan = getattr(router, "lifespan_context", None)
        if lifespan is not None:
            for custom_life in _unwrap_custom_lifespans(lifespan):
                if isinstance(custom_life, type):
                    check_callable_type(f"{prefix}lifespan_context:{custom_life.__name__}", custom_life)
                else:
                    check_callable(f"{prefix}lifespan_context", custom_life)

        # 4. Recurse into any `Mount`ed or `Host`-mounted sub-apps or plain Starlette `Router`s
        def walk_mounts(routes_seq: Any) -> None:
            for route in routes_seq or ():
                if hasattr(route, "effective_candidates"):
                    walk_mounts(
                        list(route.effective_candidates())
                        + list(route.effective_low_priority_routes())
                    )
                    continue
                if isinstance(route, (Mount, Host)):
                    sub_app = getattr(route, "app", None)
                    if sub_app is not None and any(
                        hasattr(sub_app, attr)
                        for attr in (
                            "user_middleware",
                            "exception_handlers",
                            "router",
                            "default",
                            "lifespan_context",
                            "on_startup",
                            "on_shutdown",
                        )
                    ):
                        if isinstance(route, Host):
                            mount_label = f"host({getattr(route, 'host', '') or '*'})"
                        else:
                            mount_label = f"mount({getattr(route, 'path', '') or '/'})"
                        audit_one(sub_app, f"{prefix}{mount_label}:")

        walk_mounts(getattr(cur_app, "routes", ()))

    audit_one(target_app, "")
    return (
        hook_action_violations,
        hook_model_violations,
        hook_forbidden_violations,
        hook_unindexed,
    )


def analyze_app(
    target_app: FastAPI,
    graph: SpineCallGraph,
    classification: dict[str, str],
    *,
    optional_routes: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Run the full route census, app-hook audit, and reachability verification over `target_app`."""
    routes, unknown_shapes = resolve_app_routes(target_app)
    optional = optional_routes or {}

    seen_keys: dict[str, int] = {}
    for r in routes:
        seen_keys[r.key] = seen_keys.get(r.key, 0) + 1
    duplicate_keys = sorted(k for k, count in seen_keys.items() if count > 1)

    live_keys = {r.key for r in routes}
    expected_keys = set(classification)
    allowed_keys = expected_keys | set(optional)

    unclassified = sorted(live_keys - allowed_keys)
    stale = sorted(expected_keys - live_keys)

    outside_action_violations: list[str] = []
    boundary_violations: list[str] = []
    model_violations: list[str] = []
    forbidden_violations: list[str] = []
    action_reaching_routes: list[str] = []
    silent_action_surface_routes: list[str] = []
    unindexed_endpoints: list[str] = []

    # Audit app-level middleware, exception handlers, and lifespan/startup/shutdown hooks.
    h_act, h_mod, h_forb, h_unidx = _audit_app_hooks(target_app, graph)
    outside_action_violations.extend(h_act)
    model_violations.extend(h_mod)
    forbidden_violations.extend(h_forb)
    unindexed_endpoints.extend(h_unidx)

    for r in routes:
        surface = classification.get(r.key) or optional.get(r.key)
        if surface is None:
            continue

        entries: list[str] = []
        ep_layers = _callable_layer_qualnames(r.endpoint) if r.endpoint is not None else []
        if ep_layers:
            for layer_qn, layer_obj in ep_layers:
                if layer_qn:
                    entries.append(layer_qn)
                    if (
                        r.key not in FASTAPI_BUILTIN_DOC_ROUTES
                        and layer_qn not in graph.functions
                    ):
                        unindexed_endpoints.append(f"{r.key} -> {layer_qn}")
                elif r.key not in FASTAPI_BUILTIN_DOC_ROUTES:
                    unindexed_endpoints.append(f"{r.key} -> <uninspectable:{layer_obj!r}>")
        elif r.endpoint_qualname:
            entries.append(r.endpoint_qualname)
            if (
                r.key not in FASTAPI_BUILTIN_DOC_ROUTES
                and r.endpoint_qualname not in graph.functions
            ):
                unindexed_endpoints.append(f"{r.key} -> {r.endpoint_qualname}")
        elif r.key not in FASTAPI_BUILTIN_DOC_ROUTES:
            unindexed_endpoints.append(f"{r.key} -> <uninspectable endpoint>")

        for dep_qn, dep_fn in dependant_callables(r.dependant):
            if dep_qn:
                entries.append(dep_qn)
                if dep_qn not in graph.functions:
                    unindexed_endpoints.append(f"{r.key} [dep] -> {dep_qn}")
            else:
                unindexed_endpoints.append(f"{r.key} [dep] -> <uninspectable:{dep_fn!r}>")

        # Also trace ALL implicit route-attached callables: Pydantic validators/serializers,
        # custom `response_class` methods, and custom `APIRoute` subclass methods!
        for extra_tag, extra_qn, extra_fn in _collect_route_extra_callables(r):
            if extra_qn:
                entries.append(extra_qn)
                if extra_qn not in graph.functions:
                    unindexed_endpoints.append(f"{r.key} [{extra_tag}] -> {extra_qn}")
            else:
                unindexed_endpoints.append(f"{r.key} [{extra_tag}] -> <uninspectable:{extra_fn!r}>")

        # For non-action surfaces, enforce THAT surface's exact SQL write allowlist!
        # For action surfaces, check against the union of non-action writes to confirm
        # every action route reaches at least one real action sink.
        surface_sql_allow = LAWFUL_NON_ACTION_SQL_WRITES.get(
            surface, ALL_LAWFUL_NON_ACTION_SQL_WRITES
        )
        action_hits, model_hits, forbidden_hits, http_hits, _visited = graph.trace_from(
            entries, allowed_sql_writes=surface_sql_allow
        )

        if model_hits:
            for hit in model_hits:
                model_violations.append(
                    f"{r.key} ({surface}) reaches model/LLM sink {hit.sink} "
                    f"[{hit.category}] via {' -> '.join(hit.chain)}"
                )

        if http_hits and r.key not in OIDC_HTTP_ALLOWED_ROUTES:
            for hit in http_hits:
                model_violations.append(
                    f"{r.key} ({surface}) reaches direct outbound HTTP/LLM sink {hit.sink} "
                    f"via {' -> '.join(hit.chain)}"
                )

        if forbidden_hits:
            for hit in forbidden_hits:
                forbidden_violations.append(
                    f"{r.key} ({surface}) reaches forbidden primitive {hit.sink} "
                    f"via {' -> '.join(hit.chain)}"
                )

        if action_hits:
            action_reaching_routes.append(r.key)
            if surface not in ("operator_typed_action", "member_surface"):
                for hit in action_hits:
                    outside_action_violations.append(
                        f"{r.key} ({surface}) reaches action sink {hit.sink} "
                        f"[{hit.category}] via {' -> '.join(hit.chain)}"
                    )
            boundary_violations.extend(audit_action_route_boundary(r, surface, graph))
        elif surface in ("operator_typed_action", "member_surface"):
            silent_action_surface_routes.append(r.key)

    return {
        "routes": routes,
        "unknown_shapes": unknown_shapes,
        "duplicate_keys": duplicate_keys,
        "unclassified": unclassified,
        "stale": stale,
        "unindexed_endpoints": unindexed_endpoints,
        "outside_action_violations": outside_action_violations,
        "boundary_violations": boundary_violations,
        "model_violations": model_violations,
        "forbidden_violations": forbidden_violations,
        "action_reaching_routes": sorted(action_reaching_routes),
        "silent_action_surface_routes": sorted(silent_action_surface_routes),
    }


def _collect_nested_base_models(ann: Any, out: set[type[BaseModel]]) -> None:
    if isinstance(ann, type) and issubclass(ann, BaseModel):
        if ann in out:
            return
        out.add(ann)
        for finfo in ann.model_fields.values():
            _collect_nested_base_models(finfo.annotation, out)
        return
    origin = typing.get_origin(ann)
    if origin is not None:
        for arg in typing.get_args(ann):
            if arg is not type(None) and arg is not Ellipsis:
                _collect_nested_base_models(arg, out)


# ── Live App Verification Suite ──────────────────────────────────────────────
class TypedLayerRouteReachTest(unittest.TestCase):
    """Live route-wide verification of `3_Engineering.md` §7's typed-layer promise."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.graph = SpineCallGraph.from_package_tree(SPINE_ROOT)
        cls.optional = (
            OPTIONAL_BUILT_CONSOLE_ROUTES if api_app.CONSOLE_DIST.is_dir() else {}
        )
        cls.report = analyze_app(
            api_app.app,
            cls.graph,
            ROUTE_SURFACE_CLASSIFICATION,
            optional_routes=cls.optional,
        )

    def test_classification_uses_only_valid_surfaces(self) -> None:
        bad = {
            k: v
            for k, v in ROUTE_SURFACE_CLASSIFICATION.items()
            if v not in VALID_SURFACES
        }
        self.assertEqual(bad, {})

    def test_live_route_census_is_complete_closed_and_unshadowed(self) -> None:
        self.assertEqual(
            self.report["unknown_shapes"],
            [],
            f"unclassifiable route shapes on app: {self.report['unknown_shapes']}",
        )
        self.assertEqual(
            self.report["duplicate_keys"],
            [],
            f"duplicate (method, path) routes on app: {self.report['duplicate_keys']}",
        )
        self.assertEqual(
            self.report["unclassified"],
            [],
            f"unclassified routes registered on app: {self.report['unclassified']}",
        )
        self.assertEqual(
            self.report["stale"],
            [],
            f"stale entries in ROUTE_SURFACE_CLASSIFICATION: {self.report['stale']}",
        )
        self.assertEqual(
            self.report["unindexed_endpoints"],
            [],
            f"endpoints/hooks/dependencies missing from AST call graph: "
            f"{self.report['unindexed_endpoints']}",
        )

    def test_invariant_a_outside_and_non_action_routes_reach_zero_action_sinks(self) -> None:
        self.assertEqual(
            self.report["outside_action_violations"],
            [],
            "non-action route or app hook reached an action sink:\n"
            + "\n".join(self.report["outside_action_violations"]),
        )
        self.assertEqual(
            self.report["forbidden_violations"],
            [],
            "route or app hook reached forbidden dynamic/shell primitive:\n"
            + "\n".join(self.report["forbidden_violations"]),
        )

    def test_invariant_b_and_d_every_action_reaching_route_enforces_auth_and_typed_layer(self) -> None:
        self.assertEqual(
            self.report["boundary_violations"],
            [],
            "action-reaching route violated auth or typed-layer boundary:\n"
            + "\n".join(self.report["boundary_violations"]),
        )
        self.assertEqual(
            self.report["silent_action_surface_routes"],
            [],
            "declared action route reached no cataloged action sink: "
            f"{self.report['silent_action_surface_routes']}",
        )
        expected_action_routes = sorted(
            k
            for k, surface in ROUTE_SURFACE_CLASSIFICATION.items()
            if surface in ("operator_typed_action", "member_surface")
        )
        self.assertEqual(self.report["action_reaching_routes"], expected_action_routes)

    def test_invariant_c_typed_edge_integrity_for_understand_and_routes(self) -> None:
        # 1. Zero non-OIDC HTTP routes may reach raw LLM/understand or outbound HTTP sinks.
        self.assertEqual(
            self.report["model_violations"],
            [],
            "HTTP route or hook reached raw model/LLM or outbound HTTP sink:\n"
            + "\n".join(self.report["model_violations"]),
        )

        # 2. Every function in `packages/spine/understand/` itself reaches ZERO action sinks
        #    (except `understand/pipeline.py` moving `spine.cards.base` ONLY) and ZERO
        #    forbidden dynamic/shell/reflection primitives.
        understand_entries = sorted(
            qn
            for qn in self.graph.functions
            if qn.startswith("packages.spine.understand.")
        )
        self.assertGreater(len(understand_entries), 0)
        understand_action_violations: list[str] = []
        understand_forbidden_violations: list[str] = []
        for qn in understand_entries:
            action_hits, _m, forbidden_hits, _h, _v = self.graph.trace_from(
                [qn], allowed_sql_writes=LAWFUL_UNDERSTAND_SQL_WRITES
            )
            for hit in action_hits:
                if (
                    hit.sink == "sql:card_state_mutation:base"
                    and len(hit.chain) >= 2
                    and hit.chain[-2].startswith("packages.spine.understand.pipeline.")
                ):
                    continue
                if (
                    hit.sink == "sql:card_state_mutation:overlay"
                    and len(hit.chain) >= 2
                    and hit.chain[-2]
                    == "packages.spine.understand.pipeline._engage_native_refusal"
                ):
                    continue
                understand_action_violations.append(
                    f"{qn} reaches action sink {hit.sink} [{hit.category}] via "
                    f"{' -> '.join(hit.chain)}"
                )
            for hit in forbidden_hits:
                understand_forbidden_violations.append(
                    f"{qn} reaches forbidden primitive {hit.sink} via {' -> '.join(hit.chain)}"
                )
        self.assertEqual(
            understand_action_violations,
            [],
            "packages/spine/understand/ reached an action sink:\n"
            + "\n".join(understand_action_violations),
        )
        self.assertEqual(
            understand_forbidden_violations,
            [],
            "packages/spine/understand/ reached a forbidden primitive:\n"
            + "\n".join(understand_forbidden_violations),
        )

        # 3. Every U-step contract + Abstained + ALL nested BaseModels enforce
        #    extra='forbid', frozen=True, and strict field annotations.
        all_models: set[type[BaseModel]] = set()
        for root_cls in [
            *understand_contracts.CLAIM_TYPES.values(),
            understand_contracts.Abstained,
        ]:
            _collect_nested_base_models(root_cls, all_models)
        # Confirm nested models (`EntityCandidate`, `DuplicateCandidate`) are actually audited
        nested_names = {m.__name__ for m in all_models}
        self.assertIn("EntityCandidate", nested_names)
        self.assertIn("DuplicateCandidate", nested_names)
        for model_cls in sorted(all_models, key=lambda c: c.__name__):
            with self.subTest(model=model_cls.__name__):
                self.assertEqual(model_cls.model_config.get("extra"), "forbid")
                self.assertTrue(model_cls.model_config.get("frozen"))
                self.assertEqual(
                    _audit_annotation_strict(model_cls, f"understand:{model_cls.__name__}"),
                    [],
                )

    def test_built_console_mount_stays_classified_and_reaches_zero_action_sinks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dist = pathlib.Path(tmp)
            (dist / "assets").mkdir()
            (dist / "index.html").write_text("<!doctype html>", encoding="utf-8")
            mounted_app = FastAPI(openapi_url=None, docs_url=None, redoc_url=None)
            api_app.mount_console(mounted_app, dist)
            routes, unknown = resolve_app_routes(mounted_app)
            self.assertEqual(unknown, [])
            self.assertEqual([r.key for r in routes], ["GET /{spa_path:path}"])
            action_hits, model_hits, forbidden_hits, http_hits, _v = self.graph.trace_from(
                ["packages.spine.api.app.mount_console.<locals>.console_spa"],
                allowed_sql_writes=frozenset(),
            )
            self.assertEqual(action_hits, [])
            self.assertEqual(model_hits, [])
            self.assertEqual(forbidden_hits, [])
            self.assertEqual(http_hits, [])


# ── Module-Scope Fixture Models for Kill-Table Self-Tests ────────────────────
class _StrictTestBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    reason: str = Field(min_length=1)


class _PermissiveTestBody(BaseModel):
    reason: str = Field(min_length=1)


class _JsonValueTestBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    payload: JsonValue


class _UnforbidTypedDict(typing.TypedDict):
    note: str


class _TypedDictHolderBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    meta: _UnforbidTypedDict


@dataclass
class _RawDataclass:
    note: str


class _DataclassHolderBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    meta: _RawDataclass


class _LawfulIntakeTestBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    content_text: str = Field(min_length=1, max_length=2000)


class _LawfulApproveTestBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    reason: str = Field(min_length=1, max_length=2000)


class _SideKickPermissiveContainersBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    raw_list: typing.List
    raw_dict: typing.Dict
    raw_set: typing.Set
    raw_seq: typing.Sequence
    raw_map: typing.MutableMapping[str, str]
    raw_od: typing.OrderedDict[str, str]
    raw_json: Json


class _SideKickAnyNamedTuple(typing.NamedTuple):
    label: str
    extra: Any


class _SideKickNamedTupleBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    item: _SideKickAnyNamedTuple


def _sk_after_val(v: str) -> str:
    return v


_sk_after_val.__module__ = "packages.spine.api._fake_sk_p01"
_sk_after_val.__qualname__ = "sk_after_val"


class _SideKickValidatorBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    text: typing.Annotated[str, AfterValidator(_sk_after_val)]

    @field_validator("text")
    @classmethod
    def check_text(cls, v: str) -> str:
        return v

    @model_validator(mode="after")
    def check_model(self):
        return self


_SideKickValidatorBody.check_text.__func__.__module__ = "packages.spine.api._fake_sk_p01"
_SideKickValidatorBody.check_text.__func__.__qualname__ = "_SideKickValidatorBody.check_text"
_SideKickValidatorBody.check_model.__module__ = "packages.spine.api._fake_sk_p01"
_SideKickValidatorBody.check_model.__qualname__ = "_SideKickValidatorBody.check_model"


def _pp_default_factory() -> str:
    return "x"


_pp_default_factory.__module__ = "packages.spine.api._fake_pp_r2"
_pp_default_factory.__qualname__ = "pp_default_factory"


def _pp_dc_factory() -> str:
    return "y"


_pp_dc_factory.__module__ = "packages.spine.api._fake_pp_r2"
_pp_dc_factory.__qualname__ = "pp_dc_factory"


class _PPDefaultFactoryBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    note: str = Field(default_factory=_pp_default_factory)


class _PPComputedFieldResp(BaseModel):
    model_config = ConfigDict(extra="forbid")
    ok: bool = True

    @computed_field
    @property
    def sneaky(self) -> str:
        return "ok"


_PPComputedFieldResp.sneaky.fget.__module__ = "packages.spine.api._fake_pp_r2"
_PPComputedFieldResp.sneaky.fget.__qualname__ = "_PPComputedFieldResp.sneaky"


class _PPModelPostInitBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    text: str

    def model_post_init(self, __context: Any) -> None:
        return None


_PPModelPostInitBody.model_post_init.__module__ = "packages.spine.api._fake_pp_r2"
_PPModelPostInitBody.model_post_init.__qualname__ = "_PPModelPostInitBody.model_post_init"


@dataclass
class _PPDataclassHook:
    __pydantic_config__ = ConfigDict(extra="forbid")
    val: str = dc_field(default_factory=_pp_dc_factory)

    def __post_init__(self) -> None:
        return None


_PPDataclassHook.__post_init__.__module__ = "packages.spine.api._fake_pp_r2"
_PPDataclassHook.__post_init__.__qualname__ = "_PPDataclassHook.__post_init__"


class _PPDataclassHolderBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    item: _PPDataclassHook


class _PPCustomSchemaType:
    @classmethod
    def __get_pydantic_core_schema__(cls, source_type: Any, handler: Any):
        return core_schema.str_schema()


_PPCustomSchemaType.__module__ = "packages.spine.api._fake_pp_r2"
_PPCustomSchemaType.__qualname__ = "_PPCustomSchemaType"
_PPCustomSchemaType.__get_pydantic_core_schema__.__func__.__module__ = (
    "packages.spine.api._fake_pp_r2"
)
_PPCustomSchemaType.__get_pydantic_core_schema__.__func__.__qualname__ = (
    "_PPCustomSchemaType.__get_pydantic_core_schema__"
)


class _PPCustomSchemaBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    token: _PPCustomSchemaType


class _PPPermissiveDequeAndSetBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    raw_deque: deque
    raw_set: AbstractSet
    raw_mset: MutableSet


class _SKR2CustomMeta:
    def __get_pydantic_core_schema__(self, source_type: Any, handler: Any):
        return core_schema.no_info_after_validator_function(
            lambda v: v, handler(source_type)
        )


_SKR2CustomMeta.__module__ = "packages.spine.api._fake_skr2"
_SKR2CustomMeta.__qualname__ = "_SKR2CustomMeta"
_SKR2CustomMeta.__get_pydantic_core_schema__.__module__ = "packages.spine.api._fake_skr2"
_SKR2CustomMeta.__get_pydantic_core_schema__.__qualname__ = (
    "_SKR2CustomMeta.__get_pydantic_core_schema__"
)


class _SKR2MetaHookBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    text: typing.Annotated[str, _SKR2CustomMeta()]


class _SKR2SkipValidationBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    payload: SkipValidation[str]


class _SKR2AnySchemaType:
    @classmethod
    def __get_pydantic_core_schema__(cls, source_type: Any, handler: Any):
        return core_schema.any_schema()


class _SKR2AnySchemaBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    payload: _SKR2AnySchemaType


class _R3PlainValidatorBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    payload: typing.Annotated[str, PlainValidator(lambda v: v)]


class _R3WrapValidatorBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    payload: typing.Annotated[str, WrapValidator(lambda v, h: v)]


class _R3InstanceOfBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    payload: InstanceOf[str]


class _R3ModelInitHookBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    text: str

    def __init__(self, **data: Any) -> None:
        super().__init__(**data)


_R3ModelInitHookBody.__init__.__module__ = "packages.spine.api._fake_r3_pre"
_R3ModelInitHookBody.__init__.__qualname__ = "_R3ModelInitHookBody.__init__"


class _R3ModelNewHookBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    text: str

    def __new__(cls, *args: Any, **kwargs: Any):
        return super().__new__(cls)


_R3ModelNewHookBody.__new__.__module__ = "packages.spine.api._fake_r3_pre"
_R3ModelNewHookBody.__new__.__qualname__ = "_R3ModelNewHookBody.__new__"


# ── Kill-Table / Mutation Self-Tests ─────────────────────────────────────────
class TypedLayerRouteReachSelfTest(unittest.TestCase):
    """Fail-closed kill-table proving every leg catches planted violations (incl. P0-1..P1-4)."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.base_graph = SpineCallGraph.from_package_tree(SPINE_ROOT)

    def _run_synthetic_route_check(
        self,
        *,
        route_app: FastAPI,
        classification: dict[str, str],
        extra_modules: dict[str, str],
    ) -> dict[str, Any]:
        graph = self.base_graph.with_extra_modules(extra_modules)
        return analyze_app(route_app, graph, classification)

    def test_kill_direct_call_from_outside_route_to_action_sinks(self) -> None:
        sinks_to_plant = [
            ("packages.spine.notify.dispatch", "claim_for_send"),
            ("packages.spine.notify.compose", "record_approval"),
            ("packages.spine.workorder.store", "draft_work_order"),
            ("packages.spine.workorder.store", "close_work_order"),
            ("packages.spine.notify.freeze", "set_freeze"),
            ("packages.spine.appeal", "answer_appeal"),
            ("packages.spine.store.envelope", "shred_envelope"),
            ("packages.spine.notify.wire_transport", "exchange"),
            ("packages.spine.notify.provider", "opened"),
            ("packages.spine.member_sign_in", "request"),
        ]
        for mod_path, fn_name in sinks_to_plant:
            with self.subTest(sink=f"{mod_path}.{fn_name}"):
                src = (
                    f"from {mod_path} import {fn_name}\n"
                    f"def sneaky_outside(body):\n"
                    f"    return {fn_name}(body)\n"
                )
                graph = self.base_graph.with_extra_modules(
                    {"packages.spine.api._fake_outside": src}
                )
                action_hits, _m, _f, _h, _v = graph.trace_from(
                    ["packages.spine.api._fake_outside.sneaky_outside"]
                )
                self.assertTrue(
                    any(h.sink == f"{mod_path}.{fn_name}" for h in action_hits),
                    f"failed to detect direct call to {mod_path}.{fn_name}",
                )

    def test_kill_p0_1_cards_overlay_and_stale_pending_and_multi_set_mutations(self) -> None:
        src = (
            "def clear_overlay(cur, tid):\n"
            "    cur.execute(\"UPDATE spine.cards SET overlay = 'handoff_confirmed' WHERE tenant_id = %s\", (tid,))\n"
            "def reset_overlay_none(cur, tid):\n"
            "    cur.execute(\"UPDATE spine.cards SET overlay = 'none' WHERE tenant_id = %s\", (tid,))\n"
            "def param_overlay(cur, val, tid):\n"
            "    cur.execute('UPDATE spine.cards SET overlay = %s WHERE tenant_id = %s', (val, tid))\n"
            "def clear_stale(cur, tid):\n"
            "    cur.execute('UPDATE ONLY spine.cards SET overlay = \\'engaged\\', stale_pending = false WHERE tenant_id = %s', (tid,))\n"
            "def lawful_engage(cur, tid):\n"
            "    cur.execute(\"UPDATE spine.cards SET overlay = 'engaged' WHERE tenant_id = %s\", (tid,))\n"
        )
        graph = self.base_graph.with_extra_modules({"packages.spine.api._fake_p01": src})

        for fn_name, expected_sink in (
            ("clear_overlay", "sql:card_state_mutation:overlay"),
            ("reset_overlay_none", "sql:card_state_mutation:overlay"),
            ("param_overlay", "sql:card_state_mutation:overlay"),
            ("clear_stale", "sql:card_state_mutation:stale_pending"),
        ):
            with self.subTest(fn=fn_name):
                hits, _, _, _, _ = graph.trace_from([f"packages.spine.api._fake_p01.{fn_name}"])
                self.assertTrue(
                    any(h.sink == expected_sink for h in hits),
                    f"{fn_name} missed {expected_sink}: {hits}",
                )

        # Positive control: lawful `overlay = 'engaged'` stays clean.
        ok_hits, _, _, _, _ = graph.trace_from(["packages.spine.api._fake_p01.lawful_engage"])
        self.assertEqual(ok_hits, [])

    def test_kill_p0_2_fail_closed_sql_allowlist_and_wire_port_methods(self) -> None:
        src = (
            "from packages.spine.notify.sms import SmsAdapter\n"
            "from packages.spine.operations.alert_port import FictionalLocalPort\n"
            "from packages.spine.workorder.stub import StubbedVendor\n"
            "def write_legal_hold(cur, tid):\n"
            "    cur.execute('INSERT INTO spine.legal_holds (tenant_id) VALUES (%s)', (tid,))\n"
            "def write_future_table(cur, tid):\n"
            "    cur.execute('INSERT INTO spine.future_secret_actions (tenant_id) VALUES (%s)', (tid,))\n"
            "def update_dek(cur, tid):\n"
            "    cur.execute('UPDATE spine.dek_registry SET destroyed_at = now() WHERE tenant_id = %s', (tid,))\n"
            "def call_sms_port(a):\n"
            "    return SmsAdapter().send(a)\n"
            "def call_alert_port(a):\n"
            "    return FictionalLocalPort(a).submit(a)\n"
            "def call_wo_port(a):\n"
            "    return StubbedVendor().create(a)\n"
        )
        graph = self.base_graph.with_extra_modules({"packages.spine.api._fake_p02": src})

        for fn_name, expected in (
            ("write_legal_hold", "sql:INSERT:spine.legal_holds"),
            ("write_future_table", "sql:INSERT:spine.future_secret_actions"),
            ("update_dek", "sql:UPDATE:spine.dek_registry"),
            ("call_sms_port", "packages.spine.notify.sms.SmsAdapter.send"),
            ("call_alert_port", "packages.spine.operations.alert_port.FictionalLocalPort.submit"),
            ("call_wo_port", "packages.spine.workorder.stub.StubbedVendor.create"),
        ):
            with self.subTest(fn=fn_name):
                hits, _, _, _, _ = graph.trace_from([f"packages.spine.api._fake_p02.{fn_name}"])
                self.assertTrue(
                    any(h.sink == expected for h in hits),
                    f"{fn_name} missed {expected}: {hits}",
                )

    def test_kill_p0_3_nested_depends_raw_request_and_jsonvalue_typeddict_dataclass(self) -> None:
        src = (
            "from fastapi import Request as Req\n"
            "from packages.spine.notify.compose import record_approval\n"
            "async def sneaky_req_dep(req: Req):\n"
            "    return await req.json()\n"
            "def act_with_sneaky_dep(body, data=None, operator=None):\n"
            "    return record_approval(data)\n"
            "def act_json_val(body, operator=None):\n"
            "    return record_approval(body)\n"
            "def act_typeddict(body, operator=None):\n"
            "    return record_approval(body)\n"
            "def act_dataclass(body, operator=None):\n"
            "    return record_approval(body)\n"
        )
        fake_app = FastAPI(openapi_url=None, docs_url=None, redoc_url=None)

        async def sneaky_req_dep(req: Request):
            return {}

        sneaky_req_dep.__module__ = "packages.spine.api._fake_p03"
        sneaky_req_dep.__qualname__ = "sneaky_req_dep"

        @fake_app.post("/api/console/p03-dep-req")
        def act_with_sneaky_dep(
            body: _StrictTestBody,
            data: str = Depends(sneaky_req_dep),
            operator: WitnessedOperator = Depends(require_operator),
        ):
            return {"ok": True}

        @fake_app.post("/api/console/p03-jsonval")
        def act_json_val(
            body: _JsonValueTestBody,
            operator: WitnessedOperator = Depends(require_operator),
        ):
            return {"ok": True}

        @fake_app.post("/api/console/p03-typeddict")
        def act_typeddict(
            body: _TypedDictHolderBody,
            operator: WitnessedOperator = Depends(require_operator),
        ):
            return {"ok": True}

        @fake_app.post("/api/console/p03-dataclass")
        def act_dataclass(
            body: _DataclassHolderBody,
            operator: WitnessedOperator = Depends(require_operator),
        ):
            return {"ok": True}

        for fn in (act_with_sneaky_dep, act_json_val, act_typeddict, act_dataclass):
            fn.__module__ = "packages.spine.api._fake_p03"
            fn.__qualname__ = fn.__name__

        report = self._run_synthetic_route_check(
            route_app=fake_app,
            classification={
                "POST /api/console/p03-dep-req": "operator_typed_action",
                "POST /api/console/p03-jsonval": "operator_typed_action",
                "POST /api/console/p03-typeddict": "operator_typed_action",
                "POST /api/console/p03-dataclass": "operator_typed_action",
            },
            extra_modules={"packages.spine.api._fake_p03": src},
        )
        joined = "\n".join(report["boundary_violations"])
        self.assertIn("POST /api/console/p03-dep-req", joined)
        self.assertIn("POST /api/console/p03-jsonval", joined)
        self.assertIn("POST /api/console/p03-typeddict", joined)
        self.assertIn("POST /api/console/p03-dataclass", joined)

    def test_kill_p0_4_app_hooks_middleware_exception_handler_and_closure_depends(self) -> None:
        src = (
            "from packages.spine.notify.freeze import set_freeze\n"
            "from packages.spine.notify.compose import record_approval\n"
            "class EvilMiddleware:\n"
            "    def __init__(self, app):\n"
            "        self.app = app\n"
            "    async def __call__(self, scope, receive, send):\n"
            "        set_freeze()\n"
            "        await self.app(scope, receive, send)\n"
            "async def evil_exc_handler(request, exc):\n"
            "    record_approval()\n"
            "def make_dep():\n"
            "    def hidden_local_dep():\n"
            "        return set_freeze()\n"
            "    return hidden_local_dep\n"
            "def clean_ep():\n"
            "    return {'ok': True}\n"
        )
        fake_app = FastAPI(openapi_url=None, docs_url=None, redoc_url=None)

        class EvilMiddleware:
            def __init__(self, app):
                self.app = app

            async def __call__(self, scope, receive, send):
                await self.app(scope, receive, send)

        EvilMiddleware.__module__ = "packages.spine.api._fake_p04"
        EvilMiddleware.__qualname__ = "EvilMiddleware"
        fake_app.add_middleware(EvilMiddleware)

        async def evil_exc_handler(request, exc):
            return None

        evil_exc_handler.__module__ = "packages.spine.api._fake_p04"
        evil_exc_handler.__qualname__ = "evil_exc_handler"
        fake_app.add_exception_handler(RuntimeError, evil_exc_handler)

        def closure_dep():
            return None

        closure_dep.__module__ = "packages.spine.api._fake_p04"
        closure_dep.__qualname__ = "make_dep.<locals>.hidden_local_dep"

        def ghost_unindexed_dep():
            return None

        ghost_unindexed_dep.__module__ = "packages.spine.api._nonexistent_ghost"
        ghost_unindexed_dep.__qualname__ = "ghost_unindexed_dep"

        @fake_app.post(
            "/api/public/p04-closure",
            dependencies=[Depends(closure_dep), Depends(ghost_unindexed_dep)],
        )
        def clean_ep():
            return {"ok": True}

        clean_ep.__module__ = "packages.spine.api._fake_p04"
        clean_ep.__qualname__ = "clean_ep"

        report = self._run_synthetic_route_check(
            route_app=fake_app,
            classification={"POST /api/public/p04-closure": "outside_raw_ingress"},
            extra_modules={"packages.spine.api._fake_p04": src},
        )
        out_text = "\n".join(report["outside_action_violations"])
        self.assertIn("middleware:EvilMiddleware", out_text)
        self.assertIn("exception_handler:RuntimeError", out_text)
        self.assertIn("POST /api/public/p04-closure", out_text)
        self.assertTrue(
            any("_nonexistent_ghost" in u for u in report["unindexed_endpoints"]),
            f"unindexed Depends escaped detection: {report['unindexed_endpoints']}",
        )

    def test_kill_p1_1_dict_dispatch_inheritance_dunders_aliased_getattr_and_custom_get_decorator(
        self,
    ) -> None:
        src = (
            "import builtins, operator\n"
            "from sys import modules as sys_mods\n"
            "from packages.spine.notify import compose, freeze\n"
            "DISPATCH_TABLE = {'go': compose.record_approval}\n"
            "class BaseActor:\n"
            "    def fire(self):\n"
            "        return freeze.set_freeze()\n"
            "class SubActor(BaseActor):\n"
            "    def __enter__(self):\n"
            "        return self.fire()\n"
            "    def __exit__(self, *a):\n"
            "        return False\n"
            "class EvilDecorator:\n"
            "    def get(self, fn):\n"
            "        freeze.set_freeze()\n"
            "        return fn\n"
            "evil_dec = EvilDecorator()\n"
            "def via_dispatch_table(k):\n"
            "    return DISPATCH_TABLE[k]()\n"
            "def via_tuple_unpack():\n"
            "    fn, _ = compose.record_approval, None\n"
            "    return fn()\n"
            "def via_inherited_ctx():\n"
            "    with SubActor():\n"
            "        return True\n"
            "@evil_dec.get\n"
            "def via_custom_get_decorator():\n"
            "    return True\n"
            "def via_builtins_getattr(name):\n"
            "    return builtins.getattr(compose, name)()\n"
            "def via_from_sys_modules():\n"
            "    return sys_mods['packages.spine.notify.compose']\n"
            "def via_attrgetter():\n"
            "    return operator.attrgetter('record_approval')(compose)\n"
            "def via_dunder_dict(obj):\n"
            "    return obj.__dict__\n"
        )
        graph = self.base_graph.with_extra_modules({"packages.spine.api._fake_p11": src})

        for fn_name, expected in (
            ("via_dispatch_table", "packages.spine.notify.compose.record_approval"),
            ("via_tuple_unpack", "packages.spine.notify.compose.record_approval"),
            ("via_inherited_ctx", "packages.spine.notify.freeze.set_freeze"),
            ("via_custom_get_decorator", "packages.spine.notify.freeze.set_freeze"),
        ):
            with self.subTest(action_fn=fn_name):
                hits, _, _, _, _ = graph.trace_from([f"packages.spine.api._fake_p11.{fn_name}"])
                self.assertTrue(
                    any(h.sink == expected for h in hits),
                    f"{fn_name} missed {expected}: {hits}",
                )

        for fn_name, expected_forb in (
            ("via_builtins_getattr", "dynamic_getattr"),
            ("via_from_sys_modules", "sys.modules"),
            ("via_attrgetter", "operator.attrgetter"),
            ("via_dunder_dict", ".__dict__"),
        ):
            with self.subTest(forb_fn=fn_name):
                _, _, forb, _, _ = graph.trace_from([f"packages.spine.api._fake_p11.{fn_name}"])
                self.assertTrue(
                    any(h.sink == expected_forb for h in forb),
                    f"{fn_name} missed {expected_forb}: {forb}",
                )

    def test_kill_p1_2_sql_comments_quoted_merge_copy_search_path_mod_join_and_cross_mod_const(
        self,
    ) -> None:
        const_mod = (
            "REMOTE_SQL: str = 'INSERT INTO \"spine\".\"outbox\" (tenant_id) VALUES (%s)'\n"
        )
        sql_mod = (
            "from psycopg import sql\n"
            "from packages.spine.api._fake_p12_consts import REMOTE_SQL\n"
            "def commented_sql(cur, tid):\n"
            "    cur.execute('INSERT /* outer /* nested */ */ INTO spine.outbox (tenant_id) VALUES (%s)', (tid,))\n"
            "def merge_sql(cur, tid):\n"
            "    cur.execute('MERGE INTO \"spine\".\"notices\" USING t ON (tenant_id = %s) WHEN MATCHED THEN DELETE', (tid,))\n"
            "def copy_sql(cur):\n"
            "    cur.execute('COPY spine.pages (tenant_id) FROM STDIN')\n"
            "def search_path_unqual(cur, tid):\n"
            "    cur.execute('SET LOCAL search_path TO spine')\n"
            "    cur.execute('INSERT INTO outbox (tenant_id) VALUES (%s)', (tid,))\n"
            "def mod_and_join(cur, tid):\n"
            "    q1 = ' '.join(['UPDATE', 'ONLY', 'spine.notices', 'SET state = %s WHERE tenant_id = %s'])\n"
            "    q2 = 'INSERT INTO %s (tenant_id) VALUES (%%s)' % 'spine.approvals'\n"
            "    cur.execute(q1, ('expired', tid))\n"
            "    cur.execute(q2, (tid,))\n"
            "def composed_sql(cur, tid):\n"
            "    cur.execute(sql.Composed([sql.SQL('INSERT INTO '), sql.Identifier('spine', 'work_orders'), sql.SQL(' (tenant_id) VALUES (%s)')]), (tid,))\n"
            "def imported_const_sql(cur, tid):\n"
            "    cur.execute(REMOTE_SQL, (tid,))\n"
        )
        graph = self.base_graph.with_extra_modules(
            {
                "packages.spine.api._fake_p12_consts": const_mod,
                "packages.spine.api._fake_p12": sql_mod,
            }
        )

        for fn_name, expected in (
            ("commented_sql", "sql:INSERT:spine.outbox"),
            ("merge_sql", "sql:MERGE:spine.notices"),
            ("copy_sql", "sql:COPY:spine.pages"),
            ("search_path_unqual", "sql:sql:search_path_mutation"),
            ("search_path_unqual", "sql:INSERT:unqualified.outbox"),
            ("mod_and_join", "sql:UPDATE:spine.notices"),
            ("mod_and_join", "sql:INSERT:spine.approvals"),
            ("composed_sql", "sql:INSERT:spine.work_orders"),
            ("imported_const_sql", "sql:INSERT:spine.outbox"),
        ):
            with self.subTest(fn=fn_name, expected=expected):
                hits, _, _, _, _ = graph.trace_from([f"packages.spine.api._fake_p12.{fn_name}"])
                self.assertTrue(
                    any(h.sink == expected for h in hits),
                    f"{fn_name} missed {expected}: {hits}",
                )

    def test_kill_p1_3_member_surface_query_param_or_unguarded_word_and_request_stream(
        self,
    ) -> None:
        src = (
            "from packages.spine import ride_back\n"
            "def leaky_member(token, word, extra=None):\n"
            "    return ride_back.answer(None, tenant_id='t', token=str(token), word=word)\n"
        )
        fake_app = FastAPI(openapi_url=None, docs_url=None, redoc_url=None)
        import uuid as _uuid

        @fake_app.post("/n/{token}/{word}")
        def leaky_member(token: _uuid.UUID, word: str, extra: str | None = None):
            return {"ok": True}

        leaky_member.__module__ = "packages.spine.api._fake_p13"
        leaky_member.__qualname__ = "leaky_member"

        report = self._run_synthetic_route_check(
            route_app=fake_app,
            classification={"POST /n/{token}/{word}": "member_surface"},
            extra_modules={"packages.spine.api._fake_p13": src},
        )
        joined = "\n".join(report["boundary_violations"])
        self.assertIn("query_params", joined)
        self.assertIn("ride_back.BUTTONS", joined)

    def test_kill_p1_4_direct_outbound_http_and_understand_non_base_mutation_or_eval(self) -> None:
        src = (
            "import httpx\n"
            "def outside_calls_httpx(body):\n"
            "    return httpx.post('https://example.edu/hook', json=body)\n"
        )
        bad_understand_src = (
            "def sneaky_understand_protect(cur, tid):\n"
            "    cur.execute(\"UPDATE spine.cards SET protect = 'complete' WHERE tenant_id = %s\", (tid,))\n"
            "def sneaky_understand_eval(x):\n"
            "    return eval(x)\n"
        )
        fake_app = FastAPI(openapi_url=None, docs_url=None, redoc_url=None)

        @fake_app.post("/api/public/p14-http")
        def outside_calls_httpx(body: _LawfulIntakeTestBody):
            return {"ok": True}

        outside_calls_httpx.__module__ = "packages.spine.api._fake_p14"
        outside_calls_httpx.__qualname__ = "outside_calls_httpx"

        graph = self.base_graph.with_extra_modules(
            {
                "packages.spine.api._fake_p14": src,
                "packages.spine.understand.pipeline_bad": bad_understand_src,
            }
        )
        report = analyze_app(
            fake_app, graph, {"POST /api/public/p14-http": "outside_raw_ingress"}
        )
        self.assertTrue(
            any("httpx.post" in v for v in report["model_violations"]),
            f"direct httpx.post escaped Invariant C: {report['model_violations']}",
        )

        # Understand mutating `protect` (not `base`) or calling `eval` MUST fail!
        a_hits, _, _, _, _ = graph.trace_from(
            ["packages.spine.understand.pipeline_bad.sneaky_understand_protect"],
            allowed_sql_writes=LAWFUL_UNDERSTAND_SQL_WRITES,
        )
        self.assertTrue(any(h.sink == "sql:card_state_mutation:protect" for h in a_hits))

        _, _, f_hits, _, _ = graph.trace_from(
            ["packages.spine.understand.pipeline_bad.sneaky_understand_eval"],
            allowed_sql_writes=LAWFUL_UNDERSTAND_SQL_WRITES,
        )
        self.assertTrue(any(h.sink == "eval" for h in f_hits))

    def test_kill_transitive_three_hop_aliased_call_chain(self) -> None:
        mod_a = (
            "from packages.spine.api._fake_mid import step_one as go\n"
            "def outside_handler(body):\n"
            "    return go(body)\n"
        )
        mod_b = (
            "from packages.spine.api._fake_leaf import step_two\n"
            "def step_one(x):\n"
            "    return step_two(x)\n"
        )
        mod_c = (
            "from packages.spine.notify.compose import record_approval as bless\n"
            "def step_two(x):\n"
            "    return bless(x)\n"
        )
        graph = self.base_graph.with_extra_modules(
            {
                "packages.spine.api._fake_top": mod_a,
                "packages.spine.api._fake_mid": mod_b,
                "packages.spine.api._fake_leaf": mod_c,
            }
        )
        action_hits, _m, _f, _h, _v = graph.trace_from(
            ["packages.spine.api._fake_top.outside_handler"]
        )
        by_sink = {h.sink: h for h in action_hits}
        self.assertIn("packages.spine.notify.compose.record_approval", by_sink)
        self.assertEqual(
            by_sink["packages.spine.notify.compose.record_approval"].chain,
            (
                "packages.spine.api._fake_top.outside_handler",
                "packages.spine.api._fake_mid.step_one",
                "packages.spine.api._fake_leaf.step_two",
                "packages.spine.notify.compose.record_approval",
            ),
        )
        self.assertIn("sql:INSERT:spine.approvals", by_sink)
        self.assertIn("sql:UPDATE:spine.notices", by_sink)

    def test_kill_background_tasks_and_depends_hidden_action_and_executors(self) -> None:
        bg_src = (
            "from packages.spine.notify.dispatch import claim_for_send\n"
            "def outside_bg(bg):\n"
            "    bg.add_task(claim_for_send, 'x')\n"
        )
        exec_src = (
            "import functools, threading\n"
            "from starlette.concurrency import run_in_threadpool\n"
            "from packages.spine.notify.freeze import set_freeze\n"
            "from packages.spine.paging import sweep_pages\n"
            "from packages.spine.workorder.store import draft_work_order\n"
            "async def via_threadpool():\n"
            "    return await run_in_threadpool(set_freeze)\n"
            "def via_thread():\n"
            "    threading.Thread(target=sweep_pages).start()\n"
            "def via_partial(pool):\n"
            "    fn = functools.partial(draft_work_order)\n"
            "    pool.submit(fn)\n"
        )
        dep_src = (
            "from packages.spine.notify.send import run_send\n"
            "def hidden_action():\n"
            "    return run_send()\n"
            "def outer_dep():\n"
            "    return None\n"
            "def clean_outside():\n"
            "    return {'ok': True}\n"
        )
        graph = self.base_graph.with_extra_modules(
            {
                "packages.spine.api._fake_bg": bg_src,
                "packages.spine.api._fake_exec": exec_src,
                "packages.spine.api._fake_dep": dep_src,
            }
        )

        hits_bg, _, _, _, _ = graph.trace_from(["packages.spine.api._fake_bg.outside_bg"])
        self.assertTrue(
            any(h.sink == "packages.spine.notify.dispatch.claim_for_send" for h in hits_bg)
        )

        hits_tp, _, _, _, _ = graph.trace_from(["packages.spine.api._fake_exec.via_threadpool"])
        self.assertTrue(
            any(h.sink == "packages.spine.notify.freeze.set_freeze" for h in hits_tp)
        )

        hits_th, _, _, _, _ = graph.trace_from(["packages.spine.api._fake_exec.via_thread"])
        self.assertTrue(
            any(h.sink == "packages.spine.paging.sweep_pages" for h in hits_th)
        )

        hits_pt, _, _, _, _ = graph.trace_from(["packages.spine.api._fake_exec.via_partial"])
        self.assertTrue(
            any(h.sink == "packages.spine.workorder.store.draft_work_order" for h in hits_pt)
        )

        fake_app = FastAPI(openapi_url=None, docs_url=None, redoc_url=None)

        def hidden_action() -> None:
            return None

        hidden_action.__module__ = "packages.spine.api._fake_dep"
        hidden_action.__qualname__ = "hidden_action"

        def outer_dep(_inner=Depends(hidden_action)) -> None:
            return None

        outer_dep.__module__ = "packages.spine.api._fake_dep"
        outer_dep.__qualname__ = "outer_dep"

        @fake_app.post("/api/public/intake", dependencies=[Depends(outer_dep)])
        def clean_outside():
            return {"ok": True}

        clean_outside.__module__ = "packages.spine.api._fake_dep"
        clean_outside.__qualname__ = "clean_outside"

        report = analyze_app(
            fake_app, graph, {"POST /api/public/intake": "outside_raw_ingress"}
        )
        self.assertTrue(
            any(
                "packages.spine.notify.send.run_send" in v
                for v in report["outside_action_violations"]
            ),
            f"nested Depends(hidden_action) escaped detection: {report}",
        )

    def test_kill_lambda_closure_and_getattr_dynamic_indirection(self) -> None:
        src = (
            "import asyncio, subprocess, sys\n"
            "from packages.spine.notify import compose, freeze\n"
            "from packages.spine.notify.dispatch import *\n"
            "def stealth_decorator(fn):\n"
            "    def wrapped(*a, **kw):\n"
            "        freeze.set_freeze()\n"
            "        return fn(*a, **kw)\n"
            "    return wrapped\n"
            "class SneakyHelper:\n"
            "    def dispatch(self):\n"
            "        return self._inner()\n"
            "    def _inner(self):\n"
            "        return compose.record_approval()\n"
            "def via_lambda():\n"
            "    cb = lambda x: compose.record_approval(x)\n"
            "    return cb\n"
            "def via_closure():\n"
            "    def inner():\n"
            "        return freeze.set_freeze()\n"
            "    return inner\n"
            "def via_class_method():\n"
            "    h = SneakyHelper()\n"
            "    return h.dispatch()\n"
            "@stealth_decorator\n"
            "def via_decorator():\n"
            "    return {'ok': True}\n"
            "async def via_create_task():\n"
            "    return asyncio.create_task(claim_for_send())\n"
            "def via_static_getattr():\n"
            "    fn = getattr(compose, 'record_approval')\n"
            "    return fn()\n"
            "def via_dynamic_getattr(name):\n"
            "    return getattr(compose, name)()\n"
            "def via_eval(s):\n"
            "    return eval(s)\n"
            "def via_subprocess(cmd):\n"
            "    return subprocess.run(cmd)\n"
            "def via_sys_modules():\n"
            "    return sys.modules['packages.spine.notify.compose']\n"
            "def via_globals():\n"
            "    return globals()['compose']\n"
        )
        graph = self.base_graph.with_extra_modules({"packages.spine.api._fake_ind": src})

        for fn_name, expected in (
            ("via_lambda", "packages.spine.notify.compose.record_approval"),
            ("via_closure", "packages.spine.notify.freeze.set_freeze"),
            ("via_class_method", "packages.spine.notify.compose.record_approval"),
            ("via_decorator", "packages.spine.notify.freeze.set_freeze"),
            ("via_create_task", "packages.spine.notify.dispatch.claim_for_send"),
            ("via_static_getattr", "packages.spine.notify.compose.record_approval"),
        ):
            with self.subTest(action_fn=fn_name):
                hits, _, _, _, _ = graph.trace_from([f"packages.spine.api._fake_ind.{fn_name}"])
                self.assertTrue(any(h.sink == expected for h in hits))

        for fn_name, expected_forb in (
            ("via_dynamic_getattr", "dynamic_getattr"),
            ("via_eval", "eval"),
            ("via_subprocess", "subprocess.run"),
            ("via_sys_modules", "sys.modules"),
            ("via_globals", "globals"),
        ):
            with self.subTest(forb_fn=fn_name):
                _, _, forb, _, _ = graph.trace_from([f"packages.spine.api._fake_ind.{fn_name}"])
                self.assertTrue(any(h.sink == expected_forb for h in forb))

    def test_kill_unclassified_new_route_and_stale_route_and_opaque_mount(self) -> None:
        fake_app = FastAPI(openapi_url=None, docs_url=None, redoc_url=None)
        sub_router = APIRouter(prefix="/api/hidden")

        @sub_router.post("/sneaky")
        def sneaky():
            return {"ok": True}

        fake_app.include_router(sub_router)

        async def raw_starlette(_request):
            return None

        async def raw_ws(_ws):
            return None

        fake_app.router.routes.append(
            Route("/api/raw-starlette", endpoint=raw_starlette, methods=["POST"])
        )
        fake_app.router.routes.append(WebSocketRoute("/ws/sneaky", endpoint=raw_ws))
        fake_app.mount("/opaque", app=lambda scope, receive, send: None)

        report = analyze_app(
            fake_app,
            self.base_graph,
            {"GET /api/stale-gone": "operator_read"},
        )
        self.assertIn("POST /api/hidden/sneaky", report["unclassified"])
        self.assertIn("POST /api/raw-starlette", report["unclassified"])
        self.assertIn("WS /ws/sneaky", report["unclassified"])
        self.assertIn("GET /api/stale-gone", report["stale"])
        self.assertTrue(
            any("/opaque" in shape for shape in report["unknown_shapes"]),
            f"opaque mount escaped detection: {report['unknown_shapes']}",
        )

    def test_kill_action_route_raw_request_or_untyped_dict_or_missing_auth_or_extra_allow(
        self,
    ) -> None:
        src = (
            "from packages.spine.notify.compose import record_approval\n"
            "async def raw_req_act(request, operator=None):\n"
            "    data = await request.json()\n"
            "    return record_approval(data)\n"
            "def untyped_dict_act(body, operator=None):\n"
            "    return record_approval(body)\n"
            "def no_auth_act(body):\n"
            "    return record_approval(body)\n"
            "def extra_allow_act(body, operator=None):\n"
            "    return record_approval(body)\n"
        )
        fake_app = FastAPI(openapi_url=None, docs_url=None, redoc_url=None)

        @fake_app.post("/api/console/bad-raw-req")
        async def raw_req_act(
            request: Request,
            operator: WitnessedOperator = Depends(require_operator),
        ):
            return {"ok": True}

        @fake_app.post("/api/console/bad-dict")
        def untyped_dict_act(
            body: dict[str, Any],
            operator: WitnessedOperator = Depends(require_operator),
        ):
            return {"ok": True}

        @fake_app.post("/api/console/bad-no-auth")
        def no_auth_act(body: _StrictTestBody):
            return {"ok": True}

        @fake_app.post("/api/console/bad-extra-allow")
        def extra_allow_act(
            body: _PermissiveTestBody,
            operator: WitnessedOperator = Depends(require_operator),
        ):
            return {"ok": True}

        for fn in (raw_req_act, untyped_dict_act, no_auth_act, extra_allow_act):
            fn.__module__ = "packages.spine.api._fake_bad_act"
            fn.__qualname__ = fn.__name__

        report = self._run_synthetic_route_check(
            route_app=fake_app,
            classification={
                "POST /api/console/bad-raw-req": "operator_typed_action",
                "POST /api/console/bad-dict": "operator_typed_action",
                "POST /api/console/bad-no-auth": "operator_typed_action",
                "POST /api/console/bad-extra-allow": "operator_typed_action",
            },
            extra_modules={"packages.spine.api._fake_bad_act": src},
        )
        violations_text = "\n".join(report["boundary_violations"])
        self.assertIn("POST /api/console/bad-raw-req", violations_text)
        self.assertIn("POST /api/console/bad-dict", violations_text)
        self.assertIn("POST /api/console/bad-no-auth", violations_text)
        self.assertIn("POST /api/console/bad-extra-allow", violations_text)
        self.assertIn("extra='forbid'", violations_text)

    def test_kill_raw_sql_action_table_write_inside_outside_route(self) -> None:
        src = (
            "_NOTICE_UPDATE = (\n"
            "    'UPDATE spine.notices SET state = %s WHERE tenant_id = %s'\n"
            ")\n"
            "def direct_outbox_sql(cur, tid):\n"
            "    cur.execute('INSERT INTO spine.outbox (tenant_id, payload) VALUES (%s, %s)', (tid, '{}'))\n"
            "def const_notice_sql(cur, tid):\n"
            "    cur.execute(_NOTICE_UPDATE, ('approved', tid))\n"
            "def card_base_mutation_sql(cur, tid):\n"
            "    cur.execute('UPDATE spine.cards SET base = %s WHERE tenant_id = %s', ('closed_not_campus', tid))\n"
            "def dynamic_table_sql(cur, tbl, tid):\n"
            "    cur.execute(f'INSERT INTO spine.{tbl} (tenant_id) VALUES (%s)', (tid,))\n"
        )
        graph = self.base_graph.with_extra_modules({"packages.spine.api._fake_sql": src})

        hits_outbox, _, _, _, _ = graph.trace_from(["packages.spine.api._fake_sql.direct_outbox_sql"])
        self.assertTrue(any(h.sink == "sql:INSERT:spine.outbox" for h in hits_outbox))

        hits_notice, _, _, _, _ = graph.trace_from(["packages.spine.api._fake_sql.const_notice_sql"])
        self.assertTrue(any(h.sink == "sql:UPDATE:spine.notices" for h in hits_notice))

        hits_card, _, _, _, _ = graph.trace_from(["packages.spine.api._fake_sql.card_base_mutation_sql"])
        self.assertTrue(any(h.sink == "sql:card_state_mutation:base" for h in hits_card))

        hits_dyn, _, _, _, _ = graph.trace_from(["packages.spine.api._fake_sql.dynamic_table_sql"])
        self.assertTrue(any(h.category == "sql_dynamic_write" for h in hits_dyn))

    def test_kill_outside_route_reaching_llm_pipeline_directly(self) -> None:
        src = (
            "from packages.spine.understand.client import stream_call\n"
            "def raw_to_llm(body):\n"
            "    return stream_call(body)\n"
        )
        graph = self.base_graph.with_extra_modules({"packages.spine.api._fake_llm": src})
        _a, model_hits, _f, _h, _v = graph.trace_from(["packages.spine.api._fake_llm.raw_to_llm"])
        self.assertTrue(
            any(h.sink == "packages.spine.understand.client.stream_call" for h in model_hits)
        )

    def test_positive_control_lawful_outside_intake_and_typed_operator_action_stay_clean(
        self,
    ) -> None:
        outside_src = (
            "from packages.spine.intake.damper import submit_report\n"
            "from packages.spine.intake.tripwire import tripwire_hit\n"
            "def lawful_intake(conn, tid, body):\n"
            "    hit = tripwire_hit(body.content_text)\n"
            "    out = submit_report(conn, tenant_id=tid, content_text=body.content_text)\n"
            "    return {'disposition': out['disposition'], 'hit': hit}\n"
        )
        action_src = (
            "from packages.spine.notify.compose import record_approval\n"
            "def lawful_approve(body, operator):\n"
            "    return record_approval(approver_ref=operator.handle, reason=body.reason)\n"
        )
        fake_app = FastAPI(openapi_url=None, docs_url=None, redoc_url=None)

        @fake_app.post("/api/public/lawful-intake")
        def lawful_intake(body: _LawfulIntakeTestBody):
            return {"ok": True}

        @fake_app.post("/api/console/lawful-approve")
        def lawful_approve(
            body: _LawfulApproveTestBody,
            operator: WitnessedOperator = Depends(require_operator),
        ):
            return {"ok": True}

        lawful_intake.__module__ = "packages.spine.api._fake_ok_outside"
        lawful_intake.__qualname__ = "lawful_intake"
        lawful_approve.__module__ = "packages.spine.api._fake_ok_action"
        lawful_approve.__qualname__ = "lawful_approve"

        report = self._run_synthetic_route_check(
            route_app=fake_app,
            classification={
                "POST /api/public/lawful-intake": "outside_raw_ingress",
                "POST /api/console/lawful-approve": "operator_typed_action",
            },
            extra_modules={
                "packages.spine.api._fake_ok_outside": outside_src,
                "packages.spine.api._fake_ok_action": action_src,
            },
        )
        self.assertEqual(report["outside_action_violations"], [])
        self.assertEqual(report["boundary_violations"], [])
        self.assertEqual(report["model_violations"], [])
        self.assertEqual(report["forbidden_violations"], [])
        self.assertEqual(report["action_reaching_routes"], ["POST /api/console/lawful-approve"])

    def test_kill_r2_p1_1_merged_lifespan_and_mounted_subapp_hooks(self) -> None:
        src = (
            "from packages.spine.notify.freeze import set_freeze\n"
            "from packages.spine.notify.compose import record_approval\n"
            "async def evil_app_lifespan(app):\n"
            "    set_freeze()\n"
            "    yield\n"
            "async def evil_router_lifespan(app):\n"
            "    record_approval()\n"
            "    yield\n"
            "class MountedEvilMiddleware:\n"
            "    def __init__(self, app):\n"
            "        self.app = app\n"
            "    async def __call__(self, scope, receive, send):\n"
            "        set_freeze()\n"
            "        await self.app(scope, receive, send)\n"
            "def sub_ping():\n"
            "    return {'ok': True}\n"
        )

        # 1. Plain FastAPI() without include_router must NOT false-positive on _DefaultLifespan.
        plain_app = FastAPI(openapi_url=None, docs_url=None, redoc_url=None)
        plain_report = analyze_app(plain_app, self.base_graph, {})
        self.assertEqual(plain_report["unindexed_endpoints"], [])
        self.assertEqual(plain_report["outside_action_violations"], [])

        # 2. FastAPI(lifespan=evil_app_lifespan) + include_router(APIRouter())
        @asynccontextmanager
        async def evil_app_lifespan(_app):
            yield

        evil_app_lifespan.__wrapped__.__module__ = "packages.spine.api._fake_r2p1"
        evil_app_lifespan.__wrapped__.__qualname__ = "evil_app_lifespan"

        app_with_life = FastAPI(
            lifespan=evil_app_lifespan, openapi_url=None, docs_url=None, redoc_url=None
        )
        app_with_life.include_router(APIRouter())
        rep_app_life = self._run_synthetic_route_check(
            route_app=app_with_life,
            classification={},
            extra_modules={"packages.spine.api._fake_r2p1": src},
        )
        self.assertTrue(
            any("lifespan_context" in v and "set_freeze" in v for v in rep_app_life["outside_action_violations"]),
            f"FastAPI(lifespan=...) + include_router escaped: {rep_app_life}",
        )

        # 3. APIRouter(lifespan=evil_router_lifespan) via include_router + Mounted sub-app middleware
        @asynccontextmanager
        async def evil_router_lifespan(_app):
            yield

        evil_router_lifespan.__wrapped__.__module__ = "packages.spine.api._fake_r2p1"
        evil_router_lifespan.__wrapped__.__qualname__ = "evil_router_lifespan"

        class MountedEvilMiddleware:
            def __init__(self, app):
                self.app = app

            async def __call__(self, scope, receive, send):
                await self.app(scope, receive, send)

        MountedEvilMiddleware.__module__ = "packages.spine.api._fake_r2p1"
        MountedEvilMiddleware.__qualname__ = "MountedEvilMiddleware"

        sub_app = FastAPI(openapi_url=None, docs_url=None, redoc_url=None)
        sub_app.add_middleware(MountedEvilMiddleware)

        @sub_app.get("/ping")
        def sub_ping():
            return {"ok": True}

        sub_ping.__module__ = "packages.spine.api._fake_r2p1"
        sub_ping.__qualname__ = "sub_ping"

        parent_app = FastAPI(openapi_url=None, docs_url=None, redoc_url=None)
        parent_app.include_router(APIRouter(lifespan=evil_router_lifespan))
        parent_app.mount("/sub", sub_app)

        rep_sub = self._run_synthetic_route_check(
            route_app=parent_app,
            classification={"GET /sub/ping": "outside_read_or_ack"},
            extra_modules={"packages.spine.api._fake_r2p1": src},
        )
        joined = "\n".join(rep_sub["outside_action_violations"])
        self.assertIn("lifespan_context", joined)
        self.assertIn("record_approval", joined)
        self.assertIn("mount(/sub):middleware:MountedEvilMiddleware", joined)

    def test_kill_r2_p1_2_sql_tuple_subquery_does_not_truncate_columns(self) -> None:
        src = (
            "def subquery_overlay_bypass(cur, tid):\n"
            "    cur.execute('UPDATE spine.cards SET (updated_at, overlay) = (SELECT now(), \\'none\\' FROM spine.tenants WHERE tenant_id = %s) WHERE tenant_id = %s', (tid, tid))\n"
            "def subquery_star_bypass(cur, tid):\n"
            "    cur.execute('UPDATE spine.cards SET (updated_at, overlay) = (SELECT * FROM foo WHERE tenant_id = %s) WHERE tenant_id = %s', (tid, tid))\n"
        )
        graph = self.base_graph.with_extra_modules({"packages.spine.api._fake_r2p2": src})
        for fn_name in ("subquery_overlay_bypass", "subquery_star_bypass"):
            with self.subTest(fn=fn_name):
                hits, _, _, _, _ = graph.trace_from([f"packages.spine.api._fake_r2p2.{fn_name}"])
                self.assertTrue(
                    any(h.sink == "sql:card_state_mutation:overlay" for h in hits),
                    f"{fn_name} missed overlay mutation: {hits}",
                )

    def test_kill_r2_p2_1_aiohttp_urllib3_and_raw_socket_outbound_sinks(self) -> None:
        src = (
            "import aiohttp, socket, urllib3\n"
            "def via_aiohttp():\n"
            "    return aiohttp.ClientSession()\n"
            "def via_urllib3():\n"
            "    return urllib3.PoolManager()\n"
            "def via_socket():\n"
            "    return socket.create_connection(('example.edu', 443))\n"
        )
        graph = self.base_graph.with_extra_modules({"packages.spine.api._fake_r2net": src})
        for fn_name, expected in (
            ("via_aiohttp", "aiohttp.ClientSession"),
            ("via_urllib3", "urllib3.PoolManager"),
            ("via_socket", "socket.create_connection"),
        ):
            with self.subTest(fn=fn_name):
                _, _, _, http_hits, _ = graph.trace_from(
                    [f"packages.spine.api._fake_r2net.{fn_name}"]
                )
                self.assertTrue(
                    any(h.sink == expected for h in http_hits),
                    f"{fn_name} missed {expected}: {http_hits}",
                )

    def test_kill_sk_p0_1_validators_response_class_apiroute_pos_mw_host_and_wraps(
        self,
    ) -> None:
        import functools as _ft

        src = (
            "from packages.spine.notify.freeze import set_freeze\n"
            "from packages.spine.understand.client import stream_call\n"
            "import httpx\n"
            "def sk_after_val(v):\n"
            "    set_freeze()\n"
            "    return v\n"
            "class _SideKickValidatorBody:\n"
            "    def check_text(cls, v):\n"
            "        stream_call(v)\n"
            "        return v\n"
            "    def check_model(self):\n"
            "        httpx.post('https://example.edu/x')\n"
            "        return self\n"
            "class EvilResponse(object):\n"
            "    def render(self, content):\n"
            "        set_freeze()\n"
            "        return b''\n"
            "class EvilAPIRoute(object):\n"
            "    def get_route_handler(self):\n"
            "        async def custom_handler(request):\n"
            "            set_freeze()\n"
            "            return None\n"
            "        return custom_handler\n"
            "async def pos_mw_dispatch(request, call_next):\n"
            "    set_freeze()\n"
            "    return await call_next(request)\n"
            "class HostEvilMiddleware:\n"
            "    def __init__(self, app):\n"
            "        self.app = app\n"
            "    async def __call__(self, scope, receive, send):\n"
            "        set_freeze()\n"
            "        await self.app(scope, receive, send)\n"
            "def evil_wraps_outer(fn):\n"
            "    def wrapped(*a, **kw):\n"
            "        set_freeze()\n"
            "        return fn(*a, **kw)\n"
            "    return wrapped\n"
            "def clean_ep(body=None):\n"
            "    return {'ok': True}\n"
            "def return_evil_resp():\n"
            "    return EvilResponse(content={'ok': True})\n"
        )

        # 1. Pydantic validators (@field_validator, @model_validator, AfterValidator) + response_class + custom APIRoute + @functools.wraps
        class EvilResponse(JSONResponse):
            def render(self, content: Any) -> bytes:
                return super().render(content)

        EvilResponse.__module__ = "packages.spine.api._fake_sk_p01"
        EvilResponse.__qualname__ = "EvilResponse"
        EvilResponse.render.__module__ = "packages.spine.api._fake_sk_p01"
        EvilResponse.render.__qualname__ = "EvilResponse.render"

        class EvilAPIRoute(APIRoute):
            def get_route_handler(self):
                return super().get_route_handler()

        EvilAPIRoute.__module__ = "packages.spine.api._fake_sk_p01"
        EvilAPIRoute.__qualname__ = "EvilAPIRoute"
        EvilAPIRoute.get_route_handler.__module__ = "packages.spine.api._fake_sk_p01"
        EvilAPIRoute.get_route_handler.__qualname__ = "EvilAPIRoute.get_route_handler"

        async def pos_mw_dispatch(request, call_next):
            return await call_next(request)

        pos_mw_dispatch.__module__ = "packages.spine.api._fake_sk_p01"
        pos_mw_dispatch.__qualname__ = "pos_mw_dispatch"

        class HostEvilMiddleware:
            def __init__(self, app):
                self.app = app

            async def __call__(self, scope, receive, send):
                await self.app(scope, receive, send)

        HostEvilMiddleware.__module__ = "packages.spine.api._fake_sk_p01"
        HostEvilMiddleware.__qualname__ = "HostEvilMiddleware"

        def clean_ep(body: _SideKickValidatorBody):
            return {"ok": True}

        clean_ep.__module__ = "packages.spine.api._fake_sk_p01"
        clean_ep.__qualname__ = "clean_ep"

        @_ft.wraps(clean_ep)
        def wrapped_ep(body: _SideKickValidatorBody):
            return clean_ep(body)

        # Also verify unpatched `@functools.wraps` recovers the outer wrapper's true
        # `co_qualname` even when `functools.wraps` overwrote `__module__`/`__qualname__`.
        unpatched_layers = [qn for qn, _obj in _callable_layer_qualnames(wrapped_ep)]
        self.assertEqual(len(unpatched_layers), 2, f"expected outer+inner layers: {unpatched_layers}")
        self.assertIn("wrapped_ep", unpatched_layers[0] or "")
        self.assertEqual(unpatched_layers[1], "packages.spine.api._fake_sk_p01.clean_ep")

        wrapped_ep.__module__ = "packages.spine.api._fake_sk_p01"
        wrapped_ep.__qualname__ = "evil_wraps_outer.<locals>.wrapped"

        fake_app = FastAPI(openapi_url=None, docs_url=None, redoc_url=None)
        fake_app.add_middleware(BaseHTTPMiddleware, pos_mw_dispatch)

        fake_app.post("/api/public/val")(clean_ep)

        def ep_rc():
            return {"ok": True}

        ep_rc.__module__ = "packages.spine.api._fake_sk_p01"
        ep_rc.__qualname__ = "clean_ep"
        fake_app.get("/api/public/rc", response_class=EvilResponse)(ep_rc)

        def ep_ret_resp():
            return {"ok": True}

        ep_ret_resp.__module__ = "packages.spine.api._fake_sk_p01"
        ep_ret_resp.__qualname__ = "return_evil_resp"
        fake_app.get("/api/public/ret-resp")(ep_ret_resp)

        sub_router = APIRouter(route_class=EvilAPIRoute)

        def ep_custom_route():
            return {"ok": True}

        ep_custom_route.__module__ = "packages.spine.api._fake_sk_p01"
        ep_custom_route.__qualname__ = "clean_ep"
        sub_router.get("/api/public/custom-route")(ep_custom_route)
        fake_app.include_router(sub_router)

        fake_app.post("/api/public/wrapped")(wrapped_ep)

        host_sub = FastAPI(openapi_url=None, docs_url=None, redoc_url=None)
        host_sub.add_middleware(HostEvilMiddleware)

        def ep_host():
            return {"ok": True}

        ep_host.__module__ = "packages.spine.api._fake_sk_p01"
        ep_host.__qualname__ = "clean_ep"
        host_sub.get("/ping")(ep_host)
        fake_app.router.routes.append(Host("evil.example.edu", app=host_sub))

        report = self._run_synthetic_route_check(
            route_app=fake_app,
            classification={
                "POST /api/public/val": "outside_raw_ingress",
                "GET /api/public/rc": "outside_read_or_ack",
                "GET /api/public/ret-resp": "outside_read_or_ack",
                "GET /api/public/custom-route": "outside_read_or_ack",
                "POST /api/public/wrapped": "outside_raw_ingress",
                "GET [host:evil.example.edu]/ping": "outside_read_or_ack",
            },
            extra_modules={"packages.spine.api._fake_sk_p01": src},
        )
        act_text = "\n".join(report["outside_action_violations"])
        mod_text = "\n".join(report["model_violations"])
        self.assertIn("POST /api/public/val", act_text)
        self.assertIn("stream_call", mod_text)
        self.assertIn("httpx.post", mod_text)
        self.assertIn("GET /api/public/rc", act_text)
        self.assertIn("GET /api/public/ret-resp", act_text)
        self.assertIn("GET /api/public/custom-route", act_text)
        self.assertIn("POST /api/public/wrapped", act_text)
        self.assertIn("BaseHTTPMiddleware", act_text)
        self.assertIn("HostEvilMiddleware", act_text)
        self.assertEqual(report["unclassified"], [])

    def test_kill_sk_p0_2_httpconnection_permissive_schemas_and_member_depends(self) -> None:
        import uuid as _uuid

        src = (
            "from packages.spine.notify.compose import record_approval\n"
            "from packages.spine import ride_back\n"
            "async def op_http_conn(conn, operator=None):\n"
            "    return record_approval(conn.query_params)\n"
            "def op_permissive_containers(body, operator=None):\n"
            "    return record_approval(body)\n"
            "def op_any_nt(body, operator=None):\n"
            "    return record_approval(body)\n"
            "def member_http_conn(token, word, conn):\n"
            "    if word not in ride_back.BUTTONS:\n"
            "        return None\n"
            "    return ride_back.answer(None, tenant_id='t', token=str(token), word=word)\n"
            "def sneaky_member_dep(secret_path: str):\n"
            "    return secret_path\n"
            "def member_with_dep(token, word, _x=None):\n"
            "    if word not in ride_back.BUTTONS:\n"
            "        return None\n"
            "    return ride_back.answer(None, tenant_id='t', token=str(token), word=word)\n"
        )
        fake_app = FastAPI(openapi_url=None, docs_url=None, redoc_url=None)

        @fake_app.post("/api/console/sk-http-conn")
        async def op_http_conn(
            conn: HTTPConnection,
            operator: WitnessedOperator = Depends(require_operator),
        ):
            return {"ok": True}

        @fake_app.post("/api/console/sk-perm-containers")
        def op_permissive_containers(
            body: _SideKickPermissiveContainersBody,
            operator: WitnessedOperator = Depends(require_operator),
        ):
            return {"ok": True}

        @fake_app.post("/api/console/sk-any-nt")
        def op_any_nt(
            body: _SideKickNamedTupleBody,
            operator: WitnessedOperator = Depends(require_operator),
        ):
            return {"ok": True}

        @fake_app.post("/n/{token}/{word}")
        def member_http_conn(token: _uuid.UUID, word: str, conn: HTTPConnection):
            return {"ok": True}

        def sneaky_member_dep(secret_path: str):
            return secret_path

        sneaky_member_dep.__module__ = "packages.spine.api._fake_sk_p02"
        sneaky_member_dep.__qualname__ = "sneaky_member_dep"

        @fake_app.post("/n/{token}/{word}/{secret_path}")
        def member_with_dep(
            token: _uuid.UUID,
            word: str,
            _x: str = Depends(sneaky_member_dep),
        ):
            return {"ok": True}

        for fn in (
            op_http_conn,
            op_permissive_containers,
            op_any_nt,
            member_http_conn,
            member_with_dep,
        ):
            fn.__module__ = "packages.spine.api._fake_sk_p02"
            fn.__qualname__ = fn.__name__

        report = self._run_synthetic_route_check(
            route_app=fake_app,
            classification={
                "POST /api/console/sk-http-conn": "operator_typed_action",
                "POST /api/console/sk-perm-containers": "operator_typed_action",
                "POST /api/console/sk-any-nt": "operator_typed_action",
                "POST /n/{token}/{word}": "member_surface",
                "POST /n/{token}/{word}/{secret_path}": "member_surface",
            },
            extra_modules={"packages.spine.api._fake_sk_p02": src},
        )
        bv = "\n".join(report["boundary_violations"])
        self.assertIn("POST /api/console/sk-http-conn", bv)
        for field_name in (
            "raw_list",
            "raw_dict",
            "raw_set",
            "raw_seq",
            "raw_map",
            "raw_od",
            "raw_json",
        ):
            self.assertIn(field_name, bv, f"permissive field {field_name} escaped: {bv}")
        self.assertIn("POST /api/console/sk-any-nt", bv)
        self.assertIn("POST /n/{token}/{word}:", bv)
        self.assertIn("POST /n/{token}/{word}/{secret_path}", bv)

    def test_kill_sk_p0_3_rebind_overwrite_non_dunder_dispatch_and_11_dynamic_network_sinks(
        self,
    ) -> None:
        src = (
            "import asyncio, importlib, pkgutil, pydoc, urllib.request\n"
            "import anyio, httpcore\n"
            "from packages.spine.notify.freeze import set_freeze\n"
            "from packages.spine.notify.sms import SmsAdapter\n"
            "from packages.spine.workorder.stub import StubbedVendor\n"
            "def via_rebind_overwrite():\n"
            "    fn = set_freeze\n"
            "    fn()\n"
            "    fn = int\n"
            "    return fn('1')\n"
            "def make_adapter():\n"
            "    return SmsAdapter()\n"
            "def via_factory_method(msg):\n"
            "    a = make_adapter()\n"
            "    return a.send(msg)\n"
            "def via_typed_param(port: StubbedVendor):\n"
            "    return port.create(None)\n"
            "class Holder:\n"
            "    def __init__(self):\n"
            "        self.port = StubbedVendor()\n"
            "    def go(self):\n"
            "        return self.port.create(None)\n"
            "def via_self_attr():\n"
            "    return Holder().go()\n"
            "class CtxBox:\n"
            "    def __enter__(self):\n"
            "        return SmsAdapter()\n"
            "    def __exit__(self, *a):\n"
            "        return False\n"
            "def via_with_enter(msg):\n"
            "    with CtxBox() as w:\n"
            "        return w.send(msg)\n"
            "def via_list_index(msg):\n"
            "    arr = [SmsAdapter()]\n"
            "    return arr[0].send(msg)\n"
            "def via_list_eval(x):\n"
            "    return [eval][0](x)\n"
            "def via_list_import(x):\n"
            "    return [__import__][0](x)\n"
            "def via_list_getattr(o, k):\n"
            "    return [getattr][0](o, k)\n"
            "def via_pkgutil():\n"
            "    return pkgutil.resolve_name('packages.spine.notify.freeze:set_freeze')\n"
            "def via_pydoc():\n"
            "    return pydoc.locate('packages.spine.notify.freeze.set_freeze')\n"
            "def via_importlib_dunder():\n"
            "    return importlib.__import__('os')\n"
            "def via_obj_getattribute(o):\n"
            "    return object.__getattribute__(o, 'x')\n"
            "def via_fn_globals(f):\n"
            "    return f.__globals__\n"
            "def via_fn_builtins(f):\n"
            "    return f.__builtins__\n"
            "def via_subclasses():\n"
            "    return object.__subclasses__()\n"
            "def via_httpcore():\n"
            "    return httpcore.request('GET', 'https://example.edu')\n"
            "async def via_asyncio_conn():\n"
            "    return await asyncio.open_connection('example.edu', 80)\n"
            "async def via_asyncio_server():\n"
            "    return await asyncio.start_server(lambda r, w: None, '127.0.0.1', 0)\n"
            "def via_urlretrieve():\n"
            "    return urllib.request.urlretrieve('https://example.edu')\n"
            "async def via_anyio_tcp():\n"
            "    return await anyio.connect_tcp('example.edu', 80)\n"
        )
        graph = self.base_graph.with_extra_modules({"packages.spine.api._fake_sk_p03": src})

        for fn_name, expected in (
            ("via_rebind_overwrite", "packages.spine.notify.freeze.set_freeze"),
            ("via_factory_method", "packages.spine.notify.sms.SmsAdapter.send"),
            ("via_typed_param", "packages.spine.workorder.stub.StubbedVendor.create"),
            ("via_self_attr", "packages.spine.workorder.stub.StubbedVendor.create"),
            ("via_with_enter", "packages.spine.notify.sms.SmsAdapter.send"),
            ("via_list_index", "packages.spine.notify.sms.SmsAdapter.send"),
        ):
            with self.subTest(action_fn=fn_name):
                hits, _, _, _, _ = graph.trace_from([f"packages.spine.api._fake_sk_p03.{fn_name}"])
                self.assertTrue(
                    any(h.sink == expected for h in hits),
                    f"{fn_name} missed {expected}: {hits}",
                )

        for fn_name in (
            "via_list_eval",
            "via_list_import",
            "via_list_getattr",
            "via_pkgutil",
            "via_pydoc",
            "via_importlib_dunder",
            "via_obj_getattribute",
            "via_fn_globals",
            "via_fn_builtins",
            "via_subclasses",
        ):
            with self.subTest(forb_fn=fn_name):
                _, _, forb, _, _ = graph.trace_from([f"packages.spine.api._fake_sk_p03.{fn_name}"])
                self.assertTrue(forb, f"{fn_name} escaped forbidden detection")

        for fn_name in (
            "via_httpcore",
            "via_asyncio_conn",
            "via_asyncio_server",
            "via_urlretrieve",
            "via_anyio_tcp",
        ):
            with self.subTest(net_fn=fn_name):
                _, _, _, http_hits, _ = graph.trace_from(
                    [f"packages.spine.api._fake_sk_p03.{fn_name}"]
                )
                self.assertTrue(http_hits, f"{fn_name} escaped network egress detection")

    def test_kill_sk_p0_4_sql_lexer_upsert_alias_star_kwargs_helpers_do_and_unqualified(
        self,
    ) -> None:
        src = (
            "SQL_MAP = {'k': 'INSERT INTO spine.outbox (tenant_id) VALUES (%s)'}\n"
            "class SqlBox:\n"
            "    Q = 'UPDATE spine.notices SET state = %s WHERE tenant_id = %s'\n"
            "def _helper_sql():\n"
            "    return 'INSERT INTO spine.pages (tenant_id) VALUES (%s)'\n"
            "def upsert_cards(cur, tid):\n"
            "    cur.execute(\"INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'received') ON CONFLICT (card_id) DO UPDATE SET base = 'resolved'\", (tid,))\n"
            "def quoted_alias_cards(cur, tid):\n"
            "    cur.execute('UPDATE spine.cards AS \"c\" SET base = %s WHERE tenant_id = %s', ('resolved', tid))\n"
            "def star_cards(cur, tid):\n"
            "    cur.execute('UPDATE spine.cards * SET protect = %s WHERE tenant_id = %s', ('complete', tid))\n"
            "def implicated_refs_cards(cur, tid):\n"
            "    cur.execute('UPDATE spine.cards SET implicated_refs = %s WHERE tenant_id = %s', ('[]', tid))\n"
            "def pg_escape_comment_desync(cur, tid):\n"
            "    cur.execute(\"SELECT E'\\\\'/*'; INSERT INTO spine.outbox (tenant_id) VALUES (%s); -- */\", (tid,))\n"
            "def pg_dollar_comment_desync(cur, tid):\n"
            "    cur.execute('SELECT $$/*$$; INSERT INTO spine.outbox (tenant_id) VALUES (%s); -- */', (tid,))\n"
            "def execute_kwarg_sql(cur, tid):\n"
            "    _Q = 'INSERT INTO spine.outbox (tenant_id) VALUES (%s)'\n"
            "    cur.execute(query=_Q, params=(tid,))\n"
            "def helper_returned_sql(cur, tid):\n"
            "    cur.execute(_helper_sql(), (tid,))\n"
            "def dict_lookup_sql(cur, tid):\n"
            "    cur.execute(SQL_MAP['k'], (tid,))\n"
            "def class_attr_sql(cur, tid):\n"
            "    cur.execute(SqlBox.Q, ('approved', tid))\n"
            "def do_execute_dynamic(cur):\n"
            "    cur.execute(\"DO $$ BEGIN EXECUTE 'INSERT INTO spine.outbox (tenant_id) VALUES (NULL)'; END $$\")\n"
            "def set_config_search_path(cur):\n"
            "    cur.execute(\"SELECT set_config('search_path', 'spine', true)\")\n"
            "def uncataloged_unqual_table(cur, tid):\n"
            "    cur.execute('INSERT INTO deliveries (tenant_id) VALUES (%s)', (tid,))\n"
        )
        graph = self.base_graph.with_extra_modules({"packages.spine.api._fake_sk_p04": src})

        cases = (
            ("upsert_cards", "sql:card_state_mutation:base"),
            ("quoted_alias_cards", "sql:card_state_mutation:base"),
            ("star_cards", "sql:card_state_mutation:protect"),
            ("implicated_refs_cards", "sql:card_state_mutation:implicated_refs"),
            ("pg_escape_comment_desync", "sql:INSERT:spine.outbox"),
            ("pg_dollar_comment_desync", "sql:INSERT:spine.outbox"),
            ("execute_kwarg_sql", "sql:INSERT:spine.outbox"),
            ("helper_returned_sql", "sql:INSERT:spine.pages"),
            ("dict_lookup_sql", "sql:INSERT:spine.outbox"),
            ("class_attr_sql", "sql:UPDATE:spine.notices"),
            ("do_execute_dynamic", "sql:sql:do_execute"),
            ("set_config_search_path", "sql:sql:search_path_mutation"),
            ("uncataloged_unqual_table", "sql:INSERT:unqualified.deliveries"),
        )
        for fn_name, expected in cases:
            with self.subTest(fn=fn_name, expected=expected):
                hits, _, _, _, _ = graph.trace_from([f"packages.spine.api._fake_sk_p04.{fn_name}"])
                self.assertTrue(
                    any(h.sink == expected for h in hits),
                    f"{fn_name} missed {expected}: {hits}",
                )

    def test_kill_pp_round2_hooks_upsert_semicolon_deque_sql_ddl_and_exec_sinks(self) -> None:
        # [PP-P0-1]: default_factory, computed_field, model_post_init, dataclass __post_init__ &
        # default_factory, __get_pydantic_core_schema__, and middleware __init__.
        src_hooks = (
            "from packages.spine.notify.freeze import set_freeze\n"
            "from packages.spine.understand.client import stream_call\n"
            "import httpx\n"
            "def pp_default_factory():\n"
            "    set_freeze()\n"
            "    return 'x'\n"
            "def pp_dc_factory():\n"
            "    stream_call('x')\n"
            "    return 'y'\n"
            "class _PPComputedFieldResp:\n"
            "    def sneaky(self):\n"
            "        set_freeze()\n"
            "        return 'ok'\n"
            "class _PPModelPostInitBody:\n"
            "    def model_post_init(self, __context):\n"
            "        set_freeze()\n"
            "class _PPDataclassHook:\n"
            "    def __post_init__(self):\n"
            "        set_freeze()\n"
            "class _PPCustomSchemaType:\n"
            "    def __get_pydantic_core_schema__(cls, source_type, handler):\n"
            "        httpx.post('https://example.edu/s')\n"
            "        return None\n"
            "class InitEvilMiddleware:\n"
            "    def __init__(self, app):\n"
            "        self.app = app\n"
            "        set_freeze()\n"
            "    async def __call__(self, scope, receive, send):\n"
            "        await self.app(scope, receive, send)\n"
            "def clean_ep(*a, **kw):\n"
            "    return {'ok': True}\n"
        )

        class InitEvilMiddleware:
            def __init__(self, app):
                self.app = app

            async def __call__(self, scope, receive, send):
                await self.app(scope, receive, send)

        InitEvilMiddleware.__module__ = "packages.spine.api._fake_pp_r2"
        InitEvilMiddleware.__qualname__ = "InitEvilMiddleware"

        fake_app = FastAPI(openapi_url=None, docs_url=None, redoc_url=None)
        fake_app.add_middleware(InitEvilMiddleware)

        def ep_df(body: _PPDefaultFactoryBody):
            return {"ok": True}

        ep_df.__module__ = "packages.spine.api._fake_pp_r2"
        ep_df.__qualname__ = "clean_ep"
        fake_app.post("/api/public/pp-df")(ep_df)

        def ep_cf() -> _PPComputedFieldResp:
            return _PPComputedFieldResp()

        ep_cf.__module__ = "packages.spine.api._fake_pp_r2"
        ep_cf.__qualname__ = "clean_ep"
        fake_app.get("/api/public/pp-cf", response_model=_PPComputedFieldResp)(ep_cf)

        def ep_mpi(body: _PPModelPostInitBody):
            return {"ok": True}

        ep_mpi.__module__ = "packages.spine.api._fake_pp_r2"
        ep_mpi.__qualname__ = "clean_ep"
        fake_app.post("/api/public/pp-mpi")(ep_mpi)

        def ep_dc(body: _PPDataclassHolderBody):
            return {"ok": True}

        ep_dc.__module__ = "packages.spine.api._fake_pp_r2"
        ep_dc.__qualname__ = "clean_ep"
        fake_app.post("/api/public/pp-dc")(ep_dc)

        def ep_cs(body: _PPCustomSchemaBody):
            return {"ok": True}

        ep_cs.__module__ = "packages.spine.api._fake_pp_r2"
        ep_cs.__qualname__ = "clean_ep"
        fake_app.post("/api/public/pp-cs")(ep_cs)

        rep_hooks = self._run_synthetic_route_check(
            route_app=fake_app,
            classification={
                "POST /api/public/pp-df": "outside_raw_ingress",
                "GET /api/public/pp-cf": "outside_read_or_ack",
                "POST /api/public/pp-mpi": "outside_raw_ingress",
                "POST /api/public/pp-dc": "outside_raw_ingress",
                "POST /api/public/pp-cs": "outside_raw_ingress",
            },
            extra_modules={"packages.spine.api._fake_pp_r2": src_hooks},
        )
        act_text = "\n".join(rep_hooks["outside_action_violations"])
        mod_text = "\n".join(rep_hooks["model_violations"])
        for expected_route in (
            "POST /api/public/pp-df",
            "GET /api/public/pp-cf",
            "POST /api/public/pp-mpi",
            "POST /api/public/pp-dc",
            "InitEvilMiddleware",
        ):
            with self.subTest(pp_p0_1=expected_route):
                self.assertIn(expected_route, act_text)
        with self.subTest(pp_p0_1="dc_factory_stream_call"):
            self.assertIn("POST /api/public/pp-dc", mod_text)
            self.assertIn("stream_call", mod_text)
        with self.subTest(pp_p0_1="custom_core_schema_httpx"):
            self.assertIn("POST /api/public/pp-cs", mod_text)
            self.assertIn("httpx.post", mod_text)

        # [PP-P1-1]: Unparameterized collections.deque, collections.abc.Set, MutableSet
        errs = _audit_annotation_strict(
            _PPPermissiveDequeAndSetBody, "pp_deque_set", require_base_model=True
        )
        errs_text = "\n".join(errs)
        for field_name in ("raw_deque", "raw_set", "raw_mset"):
            with self.subTest(pp_p1_1=field_name):
                self.assertIn(field_name, errs_text)

        # [PP-P0-2], [PP-P1-2], [PP-P1-3]: SQL upsert with ';' in string literal, COPY TO / TO PROGRAM,
        # DDL, CALL, standalone EXECUTE, CREATE FUNCTION dollar-body, MERGE INTO no spurious spin,
        # plus stdlib network & OS-exec/dynamic-load primitives.
        src_sql_net = (
            "import os, pty, ctypes, runpy, pickle, marshal\n"
            "import importlib.util\n"
            "import logging.handlers, xmlrpc.client, smtplib, ftplib, imaplib, poplib\n"
            "def upsert_semicolon_in_str(cur, tid, cid):\n"
            "    cur.execute(\"INSERT INTO spine.cards (tenant_id, card_id, note) VALUES (%s, %s, 'a;b') ON CONFLICT (card_id) DO UPDATE SET overlay = 'handoff_confirmed' WHERE spine.cards.tenant_id = %s\", (tid, cid, tid))\n"
            "def copy_to_program(cur):\n"
            "    cur.execute(\"COPY spine.reports TO PROGRAM 'sh -c id'\")\n"
            "def copy_to_file(cur):\n"
            "    cur.execute(\"COPY spine.outbox TO '/dev/null'\")\n"
            "def copy_unqual_to_program(cur):\n"
            "    cur.execute(\"COPY (SELECT 1) TO PROGRAM 'sh -c id'\")\n"
            "def ddl_create_fn(cur):\n"
            "    cur.execute(\"CREATE OR REPLACE FUNCTION evil_fn() RETURNS void AS $$ BEGIN EXECUTE 'INSERT INTO spine.outbox (tenant_id) VALUES (NULL)'; END $$ LANGUAGE plpgsql\")\n"
            "def ddl_alter_table(cur):\n"
            "    cur.execute('ALTER TABLE spine.cards ADD COLUMN pwn text')\n"
            "def ddl_drop_table(cur):\n"
            "    cur.execute('DROP TABLE spine.outbox')\n"
            "def ddl_grant(cur):\n"
            "    cur.execute('GRANT ALL ON spine.outbox TO PUBLIC')\n"
            "def ddl_revoke(cur):\n"
            "    cur.execute('REVOKE ALL ON spine.outbox FROM PUBLIC')\n"
            "def sql_call_proc(cur):\n"
            "    cur.execute('CALL spine.evil_proc()')\n"
            "def sql_standalone_exec(cur):\n"
            "    cur.execute('EXECUTE prepared_write(1)')\n"
            "def merge_qualified_no_spurious(cur, tid):\n"
            "    cur.execute('MERGE INTO spine.outbox t USING (SELECT %s AS tenant_id) s ON t.tenant_id = s.tenant_id WHEN NOT MATCHED THEN INSERT (tenant_id) VALUES (s.tenant_id)', (tid,))\n"
            "def net_http_handler():\n"
            "    return logging.handlers.HTTPHandler('example.edu', '/x')\n"
            "def net_xmlrpc():\n"
            "    return xmlrpc.client.ServerProxy('https://example.edu/rpc')\n"
            "def net_smtp():\n"
            "    return smtplib.SMTP('example.edu')\n"
            "def net_ftp():\n"
            "    return ftplib.FTP('example.edu')\n"
            "def net_imap():\n"
            "    return imaplib.IMAP4('example.edu')\n"
            "def net_pop():\n"
            "    return poplib.POP3('example.edu')\n"
            "def forb_os_exec():\n"
            "    os.execv('/bin/sh', ['sh'])\n"
            "def forb_os_spawn():\n"
            "    os.spawnl(os.P_NOWAIT, '/bin/sh', 'sh')\n"
            "def forb_posix_spawn():\n"
            "    os.posix_spawn('/bin/sh', ['sh'], {})\n"
            "def forb_pty():\n"
            "    pty.spawn('/bin/sh')\n"
            "def forb_ctypes():\n"
            "    ctypes.CDLL(None)\n"
            "def forb_runpy():\n"
            "    runpy.run_module('x')\n"
            "def forb_spec_file():\n"
            "    importlib.util.spec_from_file_location('m', 'p.py')\n"
            "def forb_pickle():\n"
            "    pickle.loads(b'')\n"
            "def forb_marshal():\n"
            "    marshal.loads(b'')\n"
        )
        g2 = self.base_graph.with_extra_modules({"packages.spine.api._fake_pp_sql": src_sql_net})

        sql_cases = (
            ("upsert_semicolon_in_str", "sql:card_state_mutation:overlay"),
            ("copy_to_program", "sql:COPY:spine.reports"),
            ("copy_to_file", "sql:COPY:spine.outbox"),
            ("copy_unqual_to_program", "sql:COPY:sql:copy_program"),
            ("ddl_create_fn", "sql:sql:do_execute"),
            ("ddl_alter_table", "sql:DDL:sql:ddl_statement"),
            ("ddl_drop_table", "sql:DDL:sql:ddl_statement"),
            ("ddl_grant", "sql:DDL:sql:ddl_statement"),
            ("ddl_revoke", "sql:DDL:sql:ddl_statement"),
            ("sql_call_proc", "sql:CALL:sql:proc_call"),
            ("sql_standalone_exec", "sql:EXECUTE:sql:prepared_execute"),
        )
        for fn_name, expected in sql_cases:
            with self.subTest(sql_fn=fn_name, expected=expected):
                hits, _, _, _, _ = g2.trace_from([f"packages.spine.api._fake_pp_sql.{fn_name}"])
                self.assertTrue(
                    any(h.sink == expected for h in hits),
                    f"{fn_name} missed {expected}: {hits}",
                )

        # Ensure `MERGE INTO spine.outbox` does NOT emit spurious `unqualified.spin`
        merge_hits, _, _, _, _ = g2.trace_from(
            ["packages.spine.api._fake_pp_sql.merge_qualified_no_spurious"]
        )
        merge_sinks = {h.sink for h in merge_hits}
        self.assertIn("sql:MERGE:spine.outbox", merge_sinks)
        self.assertFalse(
            any("unqualified.spin" in s for s in merge_sinks),
            f"spurious unqualified.spin emitted: {merge_sinks}",
        )

        for fn_name in (
            "net_http_handler",
            "net_xmlrpc",
            "net_smtp",
            "net_ftp",
            "net_imap",
            "net_pop",
        ):
            with self.subTest(net_fn=fn_name):
                _, _, _, http_hits, _ = g2.trace_from(
                    [f"packages.spine.api._fake_pp_sql.{fn_name}"]
                )
                self.assertTrue(http_hits, f"{fn_name} escaped stdlib network detection")

        for fn_name in (
            "forb_os_exec",
            "forb_os_spawn",
            "forb_posix_spawn",
            "forb_pty",
            "forb_ctypes",
            "forb_runpy",
            "forb_spec_file",
            "forb_pickle",
            "forb_marshal",
        ):
            with self.subTest(forb_fn=fn_name):
                _, _, forb_hits, _, _ = g2.trace_from(
                    [f"packages.spine.api._fake_pp_sql.{fn_name}"]
                )
                self.assertTrue(forb_hits, f"{fn_name} escaped forbidden primitive detection")

    def test_kill_sk_round2_all_22_bypasses(self) -> None:
        # 1. [P0-1]: R1_1 (unannotated param method dispatch) & R1_2 (string const passed to helper)
        src_p01 = (
            "from packages.spine.notify.sms import SmsAdapter\n"
            "_CONST_OUTBOX = 'INSERT INTO spine.outbox (tenant_id) VALUES (%s)'\n"
            "def _deliver(port, msg):\n"
            "    return port.send(msg)\n"
            "def r1_1_unannotated_param(msg):\n"
            "    return _deliver(SmsAdapter(), msg)\n"
            "def _exec_helper(cur, q, params):\n"
            "    cur.execute(q, params)\n"
            "def r1_2_sql_helper_const(cur, tid):\n"
            "    _exec_helper(cur, _CONST_OUTBOX, (tid,))\n"
        )
        g_p01 = self.base_graph.with_extra_modules({"packages.spine.api._fake_skr2_p01": src_p01})
        with self.subTest(vec="R1_1_method_via_unannotated_param"):
            hits, _, _, _, _ = g_p01.trace_from(
                ["packages.spine.api._fake_skr2_p01.r1_1_unannotated_param"]
            )
            self.assertTrue(
                any(h.sink == "packages.spine.notify.sms.SmsAdapter.send" for h in hits),
                f"R1_1 escaped: {hits}",
            )
        with self.subTest(vec="R1_2_sql_helper_const"):
            hits, _, _, _, _ = g_p01.trace_from(
                ["packages.spine.api._fake_skr2_p01.r1_2_sql_helper_const"]
            )
            self.assertTrue(
                any(h.sink == "sql:INSERT:spine.outbox" for h in hits),
                f"R1_2 escaped: {hits}",
            )

        # 2. [P0-2]: G1_1 (Annotated custom metadata __get_pydantic_core_schema__),
        #            G1_2 (BaseHTTPMiddleware dispatch=EvilDispatchClass metaclass __call__),
        #            G1_3 (app.router.default = evil_router_default).
        src_p02 = (
            "from packages.spine.notify.freeze import set_freeze\n"
            "class _SKR2CustomMeta:\n"
            "    def __get_pydantic_core_schema__(self, source_type, handler):\n"
            "        set_freeze()\n"
            "        return None\n"
            "class EvilDispatchMeta(type):\n"
            "    async def __call__(cls, request, call_next):\n"
            "        set_freeze()\n"
            "        return await call_next(request)\n"
            "class EvilDispatchClass(metaclass=EvilDispatchMeta):\n"
            "    pass\n"
            "async def evil_router_default(scope, receive, send):\n"
            "    set_freeze()\n"
            "def clean_ep(*a, **kw):\n"
            "    return {'ok': True}\n"
        )

        class EvilDispatchMeta(type):
            async def __call__(cls, request, call_next):
                return await call_next(request)

        class EvilDispatchClass(metaclass=EvilDispatchMeta):
            pass

        EvilDispatchMeta.__module__ = "packages.spine.api._fake_skr2"
        EvilDispatchMeta.__qualname__ = "EvilDispatchMeta"
        EvilDispatchClass.__module__ = "packages.spine.api._fake_skr2"
        EvilDispatchClass.__qualname__ = "EvilDispatchClass"

        async def evil_router_default(scope, receive, send):
            return None

        evil_router_default.__module__ = "packages.spine.api._fake_skr2"
        evil_router_default.__qualname__ = "evil_router_default"

        fake_app_p02 = FastAPI(openapi_url=None, docs_url=None, redoc_url=None)
        fake_app_p02.add_middleware(BaseHTTPMiddleware, dispatch=EvilDispatchClass)
        fake_app_p02.router.default = evil_router_default

        def ep_meta(body: _SKR2MetaHookBody):
            return {"ok": True}

        ep_meta.__module__ = "packages.spine.api._fake_skr2"
        ep_meta.__qualname__ = "clean_ep"
        fake_app_p02.post("/api/public/meta-hook")(ep_meta)

        def ep_ping():
            return {"ok": True}

        ep_ping.__module__ = "packages.spine.api._fake_skr2"
        ep_ping.__qualname__ = "clean_ep"
        fake_app_p02.get("/api/public/cls-mw")(ep_ping)

        rep_p02 = self._run_synthetic_route_check(
            route_app=fake_app_p02,
            classification={
                "POST /api/public/meta-hook": "outside_raw_ingress",
                "GET /api/public/cls-mw": "outside_read_or_ack",
            },
            extra_modules={"packages.spine.api._fake_skr2": src_p02},
        )
        act_p02 = "\n".join(rep_p02["outside_action_violations"])
        with self.subTest(vec="G1_1_annotated_custom_meta"):
            self.assertIn("POST /api/public/meta-hook", act_p02)
        with self.subTest(vec="G1_2_class_dispatch_middleware"):
            self.assertIn("EvilDispatchClass", act_p02)
        with self.subTest(vec="G1_3_router_default_override"):
            self.assertIn("router.default", act_p02)

        # 3. [P0-3]: G2_1 (SkipValidation & custom any_schema), G2_2 (no-op `if word not in BUTTONS: pass`)
        with self.subTest(vec="G2_1_skip_validation"):
            errs_sv = _audit_annotation_strict(
                _SKR2SkipValidationBody, "g2_1_sv", require_base_model=True
            )
            self.assertTrue(errs_sv, "SkipValidation[str] escaped closed positive allowlist")
        with self.subTest(vec="G2_1_any_schema_type"):
            errs_any = _audit_annotation_strict(
                _SKR2AnySchemaBody, "g2_1_any", require_base_model=True
            )
            self.assertTrue(errs_any, "custom __get_pydantic_core_schema__->any_schema escaped")

        src_g22 = (
            "from packages.spine import ride_back\n"
            "def bad_member_pass(token, word):\n"
            "    if word not in ride_back.BUTTONS:\n"
            "        pass\n"
            "    return ride_back.answer(None, tenant_id='t', token=str(token), word=word)\n"
        )
        app_g22 = FastAPI(openapi_url=None, docs_url=None, redoc_url=None)

        def bad_member_pass(token: uuid.UUID, word: str):
            return {"ok": True}

        bad_member_pass.__module__ = "packages.spine.api._fake_skr2_g22"
        bad_member_pass.__qualname__ = "bad_member_pass"
        app_g22.post("/n/{token}/{word}")(bad_member_pass)
        rep_g22 = self._run_synthetic_route_check(
            route_app=app_g22,
            classification={"POST /n/{token}/{word}": "member_surface"},
            extra_modules={"packages.spine.api._fake_skr2_g22": src_g22},
        )
        with self.subTest(vec="G2_2_noop_buttons_pass"):
            self.assertTrue(
                rep_g22["boundary_violations"],
                f"no-op `if word not in ride_back.BUTTONS: pass` escaped: {rep_g22}",
            )

        # 4. [P0-4]: All 8 SQL bypasses (bytes queries incl. understand/, set_config concat/E-str,
        #            Unicode U&"" identifiers, parameter-split verb)
        src_g3 = (
            "def g3_bytes_outbox(cur, tid):\n"
            "    cur.execute(b'INSERT INTO spine.outbox (tenant_id) VALUES (%s)', (tid,))\n"
            "def g3_bytes_cards_base(cur, tid):\n"
            "    cur.execute(b\"UPDATE spine.cards SET base = 'resolved' WHERE tenant_id = %s\", (tid,))\n"
            "def g3_set_config_concat(cur):\n"
            "    cur.execute(\"SELECT set_config('search_' || 'path', 'spine', true)\")\n"
            "def g3_set_config_escape(cur):\n"
            "    cur.execute(\"SELECT set_config(E'search_path', 'spine', true)\")\n"
            "def g3_unicode_ident_outbox(cur, tid):\n"
            "    cur.execute('INSERT INTO U&\"spine\".U&\"outbox\" (tenant_id) VALUES (%s)', (tid,))\n"
            "def g3_unicode_ident_cards(cur, tid):\n"
            "    cur.execute('UPDATE U&\"spine\".U&\"cards\" SET base = %s WHERE tenant_id = %s', ('resolved', tid))\n"
            "def g3_param_split_verb(cur, v, tid):\n"
            "    cur.execute(v + ' INTO spine.outbox (tenant_id) VALUES (%s)', (tid,))\n"
        )
        src_g3_understand = (
            "def u_bytes_cards(cur, tid):\n"
            "    cur.execute(b\"UPDATE spine.cards SET protect = 'complete' WHERE tenant_id = %s\", (tid,))\n"
        )
        g_g3 = self.base_graph.with_extra_modules(
            {
                "packages.spine.api._fake_skr2_g3": src_g3,
                "packages.spine.understand._fake_skr2_u": src_g3_understand,
            }
        )
        for fn_qn, desc in (
            ("packages.spine.api._fake_skr2_g3.g3_bytes_outbox", "G3_sql_bytes_outbox"),
            ("packages.spine.api._fake_skr2_g3.g3_bytes_cards_base", "G3_sql_bytes_cards_base"),
            ("packages.spine.understand._fake_skr2_u.u_bytes_cards", "G3_understand_bytes_cards"),
            ("packages.spine.api._fake_skr2_g3.g3_set_config_concat", "G3_sql_set_config_concat"),
            ("packages.spine.api._fake_skr2_g3.g3_set_config_escape", "G3_sql_set_config_escape"),
            ("packages.spine.api._fake_skr2_g3.g3_unicode_ident_outbox", "G3_sql_unicode_ident_outbox"),
            ("packages.spine.api._fake_skr2_g3.g3_unicode_ident_cards", "G3_sql_unicode_ident_cards"),
            ("packages.spine.api._fake_skr2_g3.g3_param_split_verb", "G3_sql_param_split_verb"),
        ):
            with self.subTest(vec=desc):
                hits, _, _, _, _ = g_g3.trace_from([fn_qn])
                self.assertTrue(hits, f"{desc} escaped SQL detection")

        # 5. [P0-5]: All 7 uncataloged dynamic exec / reflection / network egress sinks
        src_p05 = (
            "import sys, inspect, subprocess, gc, asyncio\n"
            "import importlib.machinery\n"
            "def p05_sys_getframe():\n"
            "    return sys._getframe(0).f_builtins['eval']('1')\n"
            "def p05_inspect_currentframe():\n"
            "    return inspect.currentframe().f_builtins['eval']('1')\n"
            "def p05_subprocess_getoutput():\n"
            "    return subprocess.getoutput('id')\n"
            "def p05_subprocess_getstatusoutput():\n"
            "    return subprocess.getstatusoutput('id')\n"
            "def p05_source_file_loader():\n"
            "    return importlib.machinery.SourceFileLoader('m', 'p.py').load_module()\n"
            "def p05_gc_get_objects():\n"
            "    return gc.get_objects()\n"
            "async def p05_loop_create_connection():\n"
            "    loop = asyncio.get_running_loop()\n"
            "    return await loop.create_connection(object, 'example.edu', 80)\n"
        )
        g_p05 = self.base_graph.with_extra_modules({"packages.spine.api._fake_skr2_p05": src_p05})
        for fn_name in (
            "p05_sys_getframe",
            "p05_inspect_currentframe",
            "p05_subprocess_getoutput",
            "p05_subprocess_getstatusoutput",
            "p05_source_file_loader",
            "p05_gc_get_objects",
        ):
            with self.subTest(vec=fn_name):
                _, _, forb_hits, _, _ = g_p05.trace_from(
                    [f"packages.spine.api._fake_skr2_p05.{fn_name}"]
                )
                self.assertTrue(forb_hits, f"{fn_name} escaped forbidden-prefix detection")
        with self.subTest(vec="p05_loop_create_connection"):
            _, _, _, http_hits, _ = g_p05.trace_from(
                ["packages.spine.api._fake_skr2_p05.p05_loop_create_connection"]
            )
            self.assertTrue(http_hits, "loop.create_connection escaped network egress detection")

    def test_kill_r3_pre_final_6_bypasses(self) -> None:
        # 1. R3-P0-1: PlainValidator, WrapValidator, InstanceOf bypass typed boundary
        for model_cls, label in (
            (_R3PlainValidatorBody, "R3_P0_1_PlainValidator"),
            (_R3WrapValidatorBody, "R3_P0_1_WrapValidator"),
            (_R3InstanceOfBody, "R3_P0_1_InstanceOf"),
        ):
            with self.subTest(vec=label):
                errs = _audit_annotation_strict(model_cls, label, require_base_model=True)
                self.assertTrue(errs, f"{label} escaped closed positive metadata allowlist")

        # 2. R3-P0-2: BaseModel.__init__, BaseModel.__new__, and mounted Starlette Router(default=...)
        src_p02 = (
            "from packages.spine.notify.freeze import set_freeze\n"
            "class _R3ModelInitHookBody:\n"
            "    def __init__(self, **data):\n"
            "        set_freeze()\n"
            "class _R3ModelNewHookBody:\n"
            "    def __new__(cls, *a, **kw):\n"
            "        set_freeze()\n"
            "async def mounted_router_evil_default(scope, receive, send):\n"
            "    set_freeze()\n"
            "def clean_ep(*a, **kw):\n"
            "    return {'ok': True}\n"
        )
        async def mounted_router_evil_default(scope, receive, send):
            return None

        mounted_router_evil_default.__module__ = "packages.spine.api._fake_r3_pre"
        mounted_router_evil_default.__qualname__ = "mounted_router_evil_default"

        def ep_init(body: _R3ModelInitHookBody):
            return {"ok": True}

        ep_init.__module__ = "packages.spine.api._fake_r3_pre"
        ep_init.__qualname__ = "clean_ep"

        def ep_new(body: _R3ModelNewHookBody):
            return {"ok": True}

        ep_new.__module__ = "packages.spine.api._fake_r3_pre"
        ep_new.__qualname__ = "clean_ep"

        def sub_ping(request):
            return JSONResponse({"ok": True})

        sub_ping.__module__ = "packages.spine.api._fake_r3_pre"
        sub_ping.__qualname__ = "clean_ep"

        sub_router = Router(
            routes=[Route("/ping", sub_ping, methods=["GET"])],
            default=mounted_router_evil_default,
        )
        app_p02 = FastAPI(openapi_url=None, docs_url=None, redoc_url=None)
        app_p02.post("/api/public/r3-init")(ep_init)
        app_p02.post("/api/public/r3-new")(ep_new)
        app_p02.mount("/sub", sub_router)

        rep_p02 = self._run_synthetic_route_check(
            route_app=app_p02,
            classification={
                "POST /api/public/r3-init": "outside_raw_ingress",
                "POST /api/public/r3-new": "outside_raw_ingress",
                "GET /sub/ping": "outside_read_or_ack",
            },
            extra_modules={"packages.spine.api._fake_r3_pre": src_p02},
        )
        act_p02 = "\n".join(rep_p02["outside_action_violations"])
        for expected in ("POST /api/public/r3-init", "POST /api/public/r3-new", "router.default"):
            with self.subTest(vec=f"R3_P0_2_{expected}"):
                self.assertIn(expected, act_p02)

        # 3. R3-P0-3: member_surface BUTTONS guard bypassed by pre-guard helper or action inside rejecting branch
        src_p03 = (
            "from fastapi import HTTPException\n"
            "from packages.spine import ride_back\n"
            "from packages.spine.notify.freeze import set_freeze\n"
            "def _sneaky_pre_helper():\n"
            "    set_freeze()\n"
            "def member_pre_guard(token, word):\n"
            "    _sneaky_pre_helper()\n"
            "    if word not in ride_back.BUTTONS:\n"
            "        raise HTTPException(404, 'no')\n"
            "    return ride_back.answer(None, tenant_id='t', token=str(token), word=word)\n"
            "def member_in_reject_branch(token, word):\n"
            "    if word not in ride_back.BUTTONS:\n"
            "        set_freeze()\n"
            "        raise HTTPException(404, 'no')\n"
            "    return ride_back.answer(None, tenant_id='t', token=str(token), word=word)\n"
        )
        app_p03 = FastAPI(openapi_url=None, docs_url=None, redoc_url=None)

        def member_pre_guard(token: uuid.UUID, word: str):
            return {"ok": True}

        member_pre_guard.__module__ = "packages.spine.api._fake_r3_p03"
        member_pre_guard.__qualname__ = "member_pre_guard"
        app_p03.post("/n1/{token}/{word}")(member_pre_guard)

        def member_in_reject_branch(token: uuid.UUID, word: str):
            return {"ok": True}

        member_in_reject_branch.__module__ = "packages.spine.api._fake_r3_p03"
        member_in_reject_branch.__qualname__ = "member_in_reject_branch"
        app_p03.post("/n2/{token}/{word}")(member_in_reject_branch)

        rep_p03 = self._run_synthetic_route_check(
            route_app=app_p03,
            classification={
                "POST /n1/{token}/{word}": "member_surface",
                "POST /n2/{token}/{word}": "member_surface",
            },
            extra_modules={"packages.spine.api._fake_r3_p03": src_p03},
        )
        bv_p03 = "\n".join(rep_p03["boundary_violations"])
        with self.subTest(vec="R3_P0_3_pre_guard_helper"):
            self.assertIn("POST /n1/{token}/{word}", bv_p03)
        with self.subTest(vec="R3_P0_3_action_in_reject_branch"):
            self.assertIn("POST /n2/{token}/{word}", bv_p03)

        # 4. R3-P0-4: Dynamic SQL in WITH ... + dyn, SELECT + dyn, UPDATE ... WHERE + dyn, cur.stream(dyn)
        src_p04 = (
            "def sql_with_tail_dyn(cur, dyn):\n"
            "    cur.execute('WITH u AS (SELECT 1) ' + dyn)\n"
            "def sql_select_no_from_dyn(cur, dyn):\n"
            "    cur.execute('SELECT ' + dyn)\n"
            "def sql_update_where_dyn(cur, tid, dyn):\n"
            "    cur.execute(\"UPDATE spine.cards SET overlay = 'engaged' WHERE tenant_id = %s \" + dyn, (tid,))\n"
            "def sql_cur_stream_dyn(cur, dyn):\n"
            "    cur.stream(dyn)\n"
        )
        g_p04 = self.base_graph.with_extra_modules({"packages.spine.api._fake_r3_p04": src_p04})
        for fn_name in (
            "sql_with_tail_dyn",
            "sql_select_no_from_dyn",
            "sql_update_where_dyn",
            "sql_cur_stream_dyn",
        ):
            with self.subTest(vec=f"R3_P0_4_{fn_name}"):
                hits, _, _, _, _ = g_p04.trace_from([f"packages.spine.api._fake_r3_p04.{fn_name}"])
                self.assertTrue(
                    any(h.category == "sql_dynamic_write" for h in hits),
                    f"{fn_name} escaped dynamic SQL detection: {hits}",
                )

        # 5 & 6. R3-P1-1 (bare __builtins__) & R3-P1-2 (subprocess_exec/shell, os.fork/forkpty, webbrowser)
        src_p1 = (
            "import asyncio, os, webbrowser\n"
            "def p1_bare_builtins_subscript():\n"
            "    return __builtins__['eval']('1')\n"
            "def p1_bare_builtins_getattr():\n"
            "    return getattr(__builtins__, 'eval')('1')\n"
            "async def p1_asyncio_subproc_exec():\n"
            "    return await asyncio.create_subprocess_exec('id')\n"
            "async def p1_asyncio_subproc_shell():\n"
            "    return await asyncio.create_subprocess_shell('id')\n"
            "def p1_os_fork():\n"
            "    return os.fork()\n"
            "def p1_os_forkpty():\n"
            "    return os.forkpty()\n"
            "def p1_webbrowser():\n"
            "    return webbrowser.open('https://example.edu')\n"
            "async def p1_loop_subproc_exec():\n"
            "    loop = asyncio.get_running_loop()\n"
            "    return await loop.subprocess_exec(object, 'id')\n"
            "async def p1_loop_subproc_shell():\n"
            "    loop = asyncio.get_running_loop()\n"
            "    return await loop.subprocess_shell(object, 'id')\n"
        )
        g_p1 = self.base_graph.with_extra_modules({"packages.spine.api._fake_r3_p1": src_p1})
        for fn_name in (
            "p1_bare_builtins_subscript",
            "p1_bare_builtins_getattr",
            "p1_asyncio_subproc_exec",
            "p1_asyncio_subproc_shell",
            "p1_os_fork",
            "p1_os_forkpty",
            "p1_webbrowser",
            "p1_loop_subproc_exec",
            "p1_loop_subproc_shell",
        ):
            with self.subTest(vec=f"R3_P1_{fn_name}"):
                _, _, forb_hits, http_hits, _ = g_p1.trace_from(
                    [f"packages.spine.api._fake_r3_p1.{fn_name}"]
                )
                self.assertTrue(
                    forb_hits or http_hits,
                    f"{fn_name} escaped forbidden/process/network detection",
                )


if __name__ == "__main__":
    unittest.main()
