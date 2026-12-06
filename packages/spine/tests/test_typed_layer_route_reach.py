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
import dataclasses
import enum
import inspect
import itertools
import pathlib
import re
import sys
import tempfile
import typing
import unittest
from collections import deque
from collections.abc import Mapping
from contextlib import asynccontextmanager
from dataclasses import dataclass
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
from fastapi.staticfiles import StaticFiles  # noqa: E402
from pydantic import BaseModel, ConfigDict, Field, JsonValue  # noqa: E402
from starlette.routing import Mount, Route, WebSocketRoute  # noqa: E402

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

# Known unqualified table names (caught when combined with `SET search_path` or bare SQL).
KNOWN_SPINE_UNQUALIFIED_TABLES = frozenset({
    "outbox", "pages", "page_deliveries", "page_delivery_attempts",
    "page_manual_fallbacks", "work_orders", "notices", "approvals",
    "approval_tokens", "audiences", "emergency_handoffs",
    "emergency_handoff_artifacts", "emergency_handoff_attempts",
    "emergency_handoff_permits", "emergency_handoff_revocations",
    "emergency_handoff_outbox", "tenant_send_freeze", "send_policy",
    "releases", "graph_releases", "assignment_states", "escalation_tasks",
    "restore_reach_tasks", "impact_snapshots", "impact_deltas",
    "oncall_roster", "oncall_contacts", "ride_back_asks", "last_inch_holders",
    "appeals", "record_requests", "events", "chain_state", "staging_quarantine",
    "cards", "reports", "dek_registry", "legal_holds", "retention_clocks",
    "endpoint_suppressions", "operator_roles", "operators", "member_sign_ins",
    "ai_runs", "ai_prose", "tenants", "delivery_projections",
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

# Direct outbound HTTP / LLM SDK / raw socket prefixes & symbols forbidden on non-OIDC routes (Invariant C).
OUTBOUND_HTTP_OR_LLM_PREFIXES = (
    "httpx.",
    "requests.",
    "aiohttp.",
    "urllib3.",
    "anthropic.",
    "openai.",
    "http.client.",
)
OUTBOUND_HTTP_OR_LLM_EXACT = frozenset({
    "httpx",
    "requests",
    "aiohttp",
    "urllib3",
    "anthropic",
    "openai",
    "socket.create_connection",
    "socket.socket",
    "urllib.request.urlopen",
    "urllib.request.build_opener",
    "urllib.request.OpenerDirector.open",
    "packages.spine.api.oidc._fetch",
})

# Dynamic code execution / shell / reflection primitives (Invariant B(iii)).
FORBIDDEN_CALL_NAMES = frozenset({
    "eval",
    "exec",
    "compile",
    "__import__",
    "globals",
    "locals",
    "vars",
})
FORBIDDEN_QUALIFIED_CALLS = frozenset({
    "builtins.eval",
    "builtins.exec",
    "builtins.compile",
    "builtins.__import__",
    "builtins.globals",
    "builtins.locals",
    "builtins.vars",
    "importlib.import_module",
    "os.system",
    "os.popen",
    "subprocess.run",
    "subprocess.Popen",
    "subprocess.call",
    "subprocess.check_call",
    "subprocess.check_output",
    "operator.attrgetter",
    "operator.methodcaller",
    "functools.singledispatch",
    "object.__getattribute__",
})

# ── SQL Parsing Regexes (applied after comment stripping) ────────────────────
_IDENT_PART = r'(?:"[a-zA-Z_][a-zA-Z0-9_]*"|[a-zA-Z_][a-zA-Z0-9_]*)'
_QUAL_TABLE = rf"({_IDENT_PART})\s*\.\s*({_IDENT_PART})"

_SQL_WRITE_QUAL_RE = re.compile(
    rf"\b(INSERT\s+INTO|UPDATE(?:\s+ONLY)?|DELETE\s+FROM(?:\s+ONLY)?|"
    rf"TRUNCATE(?:\s+TABLE)?(?:\s+ONLY)?|MERGE\s+INTO(?:\s+ONLY)?)\s+{_QUAL_TABLE}",
    re.IGNORECASE,
)
_SQL_COPY_QUAL_RE = re.compile(
    rf"\bCOPY\s+{_QUAL_TABLE}\b[^;]*?\bFROM\b",
    re.IGNORECASE | re.DOTALL,
)
_SQL_WRITE_UNQUAL_RE = re.compile(
    rf"\b(INSERT\s+INTO|UPDATE(?:\s+ONLY)?|DELETE\s+FROM(?:\s+ONLY)?|"
    rf"TRUNCATE(?:\s+TABLE)?(?:\s+ONLY)?|MERGE\s+INTO(?:\s+ONLY)?)\s+({_IDENT_PART})(?!\s*\.)",
    re.IGNORECASE,
)
_SQL_COPY_UNQUAL_RE = re.compile(
    rf"\bCOPY\s+({_IDENT_PART})(?!\s*\.)\b[^;]*?\bFROM\b",
    re.IGNORECASE | re.DOTALL,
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
_SQL_CARDS_UPDATE_RE = re.compile(
    r'\bUPDATE(?:\s+ONLY)?\s+(?:"?spine"?\s*\.\s*)?"?cards"?(?:\s+(?:AS\s+)?(?!SET\b)[a-zA-Z_][a-zA-Z0-9_]*)?\s+SET\b',
    re.IGNORECASE,
)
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


def _endpoint_qualname(endpoint: Any) -> str | None:
    if endpoint is None:
        return None
    unwrapped = inspect.unwrap(endpoint)
    mod = getattr(unwrapped, "__module__", None)
    qual = getattr(unwrapped, "__qualname__", None)
    if mod and qual:
        return f"{mod}.{qual}"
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
    """Return every dependency callable `(qualname, fn)` in FastAPI's resolved `Dependant` tree."""
    if dependant is None:
        return []
    out: list[tuple[str | None, Any]] = []
    for node in iter_dependant_tree(dependant)[1:]:
        call = getattr(node, "call", None)
        if call is not None:
            out.append((_endpoint_qualname(call), call))
    return out


def has_operator_dependency(dependant: Any) -> bool:
    """True iff `require_operator` is wired anywhere in the route's resolved `Dependant` tree."""
    return any(fn is require_operator for _qn, fn in dependant_callables(dependant))


# ── SQL Comment Stripping & Statement Parser ─────────────────────────────────
def _strip_sql_comments(text: str) -> str:
    """Strip `-- ...` and nested `/* ... */` SQL comments while preserving string literals."""
    out: list[str] = []
    i = 0
    n = len(text)
    in_single = False
    in_double = False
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
    """Split `text` on `sep` outside parentheses and single/double quotes."""
    parts: list[str] = []
    cur: list[str] = []
    depth = 0
    in_single = False
    in_double = False
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if in_single:
            cur.append(ch)
            if ch == "'" and i + 1 < n and text[i + 1] == "'":
                cur.append("'")
                i += 2
                continue
            if ch == "'":
                in_single = False
            i += 1
            continue
        if in_double:
            cur.append(ch)
            if ch == '"':
                in_double = False
            i += 1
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
    in_double = False
    i = 0
    n = len(sql_tail)
    stop_re = re.compile(r"\b(?:WHERE|FROM|RETURNING)\b", re.IGNORECASE)
    while i < n:
        ch = sql_tail[i]
        if in_single:
            if ch == "'" and i + 1 < n and sql_tail[i + 1] == "'":
                i += 2
                continue
            if ch == "'":
                in_single = False
            i += 1
            continue
        if in_double:
            if ch == '"':
                in_double = False
            i += 1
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


def _extract_sql_from_string(
    text: str,
    sql_writes: set[tuple[str, str]],
    card_state_mutations: set[str],
) -> None:
    cleaned = _strip_sql_comments(text)

    if _SQL_SEARCH_PATH_RE.search(cleaned):
        sql_writes.add(("SET_SEARCH_PATH", "sql:search_path_mutation"))

    for m in _SQL_WRITE_QUAL_RE.finditer(cleaned):
        verb = m.group(1).upper().split()[0]
        schema = m.group(2).strip('"').lower()
        table = m.group(3).strip('"').lower()
        sql_writes.add((verb, f"{schema}.{table}"))

    for m in _SQL_COPY_QUAL_RE.finditer(cleaned):
        schema = m.group(1).strip('"').lower()
        table = m.group(2).strip('"').lower()
        sql_writes.add(("COPY", f"{schema}.{table}"))

    for m in _SQL_WRITE_UNQUAL_RE.finditer(cleaned):
        verb = m.group(1).upper().split()[0]
        table = m.group(2).strip('"').lower()
        if table in KNOWN_SPINE_UNQUALIFIED_TABLES:
            sql_writes.add((verb, f"unqualified.{table}"))

    for m in _SQL_COPY_UNQUAL_RE.finditer(cleaned):
        table = m.group(1).strip('"').lower()
        if table in KNOWN_SPINE_UNQUALIFIED_TABLES:
            sql_writes.add(("COPY", f"unqualified.{table}"))

    if _SQL_DYNAMIC_TABLE_RE.search(cleaned):
        sql_writes.add(("DYNAMIC_WRITE", "sql:dynamic_table"))

    # Inspect EVERY assignment inside every `UPDATE [ONLY] spine.cards SET ...` clause.
    for m_upd in _SQL_CARDS_UPDATE_RE.finditer(cleaned):
        set_clause = _extract_set_clause(cleaned[m_upd.end() :])
        for assign_item in _split_top_level(set_clause, ","):
            if "=" not in assign_item:
                continue
            lhs, rhs = assign_item.split("=", 1)
            lhs_clean = lhs.strip()
            rhs_clean = rhs.strip()
            # Handle tuple assignment `SET (col1, col2) = (...)` (including subqueries)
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
                if col in ("base", "resolve", "protect", "stale_pending"):
                    card_state_mutations.add(f"card_state_mutation:{col}")
                elif col == "overlay":
                    val_norm = val.strip().lower()
                    if val_norm not in _LAWFUL_OUTSIDE_OVERLAY_VALUES:
                        card_state_mutations.add("card_state_mutation:overlay")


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


def _eval_str_expr(
    node: ast.AST,
    const_map: dict[str, str],
    doc_ids: set[int],
    cross_const_lookup: Any = None,
) -> str | None:
    """Static string reconstruction supporting literals, +, %, f-strings, join, sql.SQL/Composed."""
    if id(node) in doc_ids:
        return None
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.Name):
        if node.id in const_map:
            return const_map[node.id]
        if cross_const_lookup is not None:
            return cross_const_lookup(node)
        return None
    if isinstance(node, ast.Attribute) and cross_const_lookup is not None:
        return cross_const_lookup(node)
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        left = _eval_str_expr(node.left, const_map, doc_ids, cross_const_lookup)
        right = _eval_str_expr(node.right, const_map, doc_ids, cross_const_lookup)
        if left is None and right is None:
            return None
        return (left if left is not None else "{expr}") + (
            right if right is not None else "{expr}"
        )
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mod):
        tmpl = _eval_str_expr(node.left, const_map, doc_ids, cross_const_lookup)
        if tmpl is None:
            return None
        if isinstance(node.right, (ast.Tuple, ast.List)):
            vals = [
                _eval_str_expr(el, const_map, doc_ids, cross_const_lookup) or "{expr}"
                for el in node.right.elts
            ]
            try:
                return tmpl % tuple(vals)
            except (TypeError, ValueError):
                return re.sub(r"%(?:\([^)]+\))?[srdf]", "{expr}", tmpl)
        rhs_val = _eval_str_expr(node.right, const_map, doc_ids, cross_const_lookup)
        if rhs_val is not None:
            try:
                return tmpl % rhs_val
            except (TypeError, ValueError):
                pass
        return re.sub(r"%(?:\([^)]+\))?[srdf]", "{expr}", tmpl)
    if isinstance(node, ast.JoinedStr):
        parts: list[str] = []
        for val in node.values:
            if isinstance(val, ast.Constant) and isinstance(val.value, str):
                parts.append(val.value)
            elif isinstance(val, ast.FormattedValue):
                sub = _eval_str_expr(val.value, const_map, doc_ids, cross_const_lookup)
                parts.append(sub if sub is not None else "{expr}")
        return "".join(parts)
    if isinstance(node, ast.Call):
        if isinstance(node.func, ast.Attribute):
            if node.func.attr == "join" and len(node.args) == 1:
                sep = _eval_str_expr(node.func.value, const_map, doc_ids, cross_const_lookup)
                arg = node.args[0]
                if sep is not None and isinstance(arg, (ast.List, ast.Tuple)):
                    pieces = [
                        _eval_str_expr(el, const_map, doc_ids, cross_const_lookup) or "{expr}"
                        for el in arg.elts
                    ]
                    return sep.join(pieces)
            if node.func.attr in ("replace", "format"):
                base_str = _eval_str_expr(
                    node.func.value, const_map, doc_ids, cross_const_lookup
                )
                if base_str is not None and node.func.attr == "format":
                    fmt_args = [
                        _eval_str_expr(a, const_map, doc_ids, cross_const_lookup) or "{expr}"
                        for a in node.args
                    ]
                    fmt_kw = {
                        kw.arg: (
                            _eval_str_expr(kw.value, const_map, doc_ids, cross_const_lookup)
                            or "{expr}"
                        )
                        for kw in node.keywords
                        if kw.arg
                    }
                    try:
                        return base_str.format(*fmt_args, **fmt_kw)
                    except (KeyError, IndexError, ValueError):
                        return base_str
                return base_str
            if node.func.attr in ("SQL", "Identifier") and node.args:
                parts_id = [
                    _eval_str_expr(a, const_map, doc_ids, cross_const_lookup) or "{expr}"
                    for a in node.args
                ]
                return ".".join(parts_id) if node.func.attr == "Identifier" else parts_id[0]
            if node.func.attr == "Composed" and node.args:
                arg = node.args[0]
                if isinstance(arg, (ast.List, ast.Tuple)):
                    pieces = [
                        _eval_str_expr(el, const_map, doc_ids, cross_const_lookup) or "{expr}"
                        for el in arg.elts
                    ]
                    return "".join(pieces)
        elif isinstance(node.func, ast.Name) and node.func.id in ("SQL", "Identifier", "Composed"):
            if node.func.id == "Composed" and node.args and isinstance(node.args[0], (ast.List, ast.Tuple)):
                return "".join(
                    _eval_str_expr(el, const_map, doc_ids, cross_const_lookup) or "{expr}"
                    for el in node.args[0].elts
                )
            if node.args:
                parts_id = [
                    _eval_str_expr(a, const_map, doc_ids, cross_const_lookup) or "{expr}"
                    for a in node.args
                ]
                return ".".join(parts_id) if node.func.id == "Identifier" else parts_id[0]
    return None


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
    if sym in OUTBOUND_HTTP_OR_LLM_EXACT:
        return True
    return any(sym.startswith(prefix) for prefix in OUTBOUND_HTTP_OR_LLM_PREFIXES)


class SpineCallGraph:
    """Whole-package AST call-graph & fail-closed SQL-sink analyzer for `packages/spine/`."""

    def __init__(self, module_sources: dict[str, tuple[str, bool]]) -> None:
        self.module_sources = module_sources
        self.functions: dict[str, FunctionInfo] = {}
        self.module_exports: dict[str, dict[str, str]] = {}
        self.module_consts: dict[str, dict[str, str]] = {}
        self.module_containers: dict[str, dict[str, set[str]]] = {}
        self.module_routers: dict[str, set[str]] = {}
        self.class_bases: dict[str, list[str]] = {}
        self.class_methods: dict[str, dict[str, str]] = {}
        self.class_properties: dict[str, set[str]] = {}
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
        clone.module_exports = {k: dict(v) for k, v in self.module_exports.items()}
        clone.module_consts = {k: dict(v) for k, v in self.module_consts.items()}
        clone.module_containers = {
            k: {ck: set(cv) for ck, cv in v.items()}
            for k, v in self.module_containers.items()
        }
        clone.module_routers = {k: set(v) for k, v in self.module_routers.items()}
        clone.class_bases = {k: list(v) for k, v in self.class_bases.items()}
        clone.class_methods = {k: dict(v) for k, v in self.class_methods.items()}
        clone.class_properties = {k: set(v) for k, v in self.class_properties.items()}
        clone._trees = dict(self._trees)

        for mod_name, src in extra_modules.items():
            clone.module_sources[mod_name] = (src, False)
            prefix = f"{mod_name}."
            for existing in [q for q in clone.functions if q.startswith(prefix)]:
                del clone.functions[existing]
            for existing in [q for q in clone.class_bases if q.startswith(prefix)]:
                del clone.class_bases[existing]
                clone.class_methods.pop(existing, None)
                clone.class_properties.pop(existing, None)
            tree = ast.parse(src, filename=mod_name)
            clone._trees[mod_name] = tree
            doc_ids = _docstring_nodes(tree)
            exports, consts, containers, routers = clone._collect_module_symbols(
                mod_name, False, tree, doc_ids
            )
            clone.module_exports[mod_name] = exports
            clone.module_consts[mod_name] = consts
            clone.module_containers[mod_name] = containers
            clone.module_routers[mod_name] = routers

        for mod_name in extra_modules:
            clone._expand_star_imports({mod_name: clone.module_exports[mod_name]})
            clone._register_class_metadata(mod_name, clone._trees[mod_name])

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
                parent_scope=dict(clone.module_exports.get(mod_name, {})),
                parent_consts=dict(clone.module_consts.get(mod_name, {})),
                parent_routers=set(clone.module_routers.get(mod_name, set())),
            )
        return clone

    def _expand_star_imports(self, target_maps: dict[str, dict[str, str]]) -> None:
        for exports in target_maps.values():
            star_bases = [
                base for k, base in list(exports.items()) if k.startswith("__star__:")
            ]
            for base in star_bases:
                src_exports = self.module_exports.get(base, {})
                for sym_name, sym_target in src_exports.items():
                    if not sym_name.startswith("_"):
                        exports.setdefault(sym_name, sym_target)

    def _collect_container_symbols(
        self,
        expr: ast.AST,
        scope: dict[str, str],
        mod_name: str,
        *,
        owner_class: str | None,
    ) -> set[str]:
        found: set[str] = set()
        if isinstance(expr, (ast.List, ast.Tuple, ast.Set)):
            for el in expr.elts:
                found |= self._collect_container_symbols(
                    el, scope, mod_name, owner_class=owner_class
                )
        elif isinstance(expr, ast.Dict):
            for v in expr.values:
                if v is not None:
                    found |= self._collect_container_symbols(
                        v, scope, mod_name, owner_class=owner_class
                    )
        else:
            sym = self._resolve_expr_symbol(expr, scope, mod_name, owner_class=owner_class)
            if sym:
                found.add(sym)
        return found

    def _collect_module_symbols(
        self,
        mod_name: str,
        is_pkg: bool,
        tree: ast.Module,
        doc_ids: set[int],
    ) -> tuple[dict[str, str], dict[str, str], dict[str, set[str]], set[str]]:
        exports: dict[str, str] = {}
        consts: dict[str, str] = {}
        containers: dict[str, set[str]] = {}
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
            # Detect FastAPI / APIRouter instances so only genuine router decorators are skipped.
            if isinstance(value, ast.Call):
                callee = self._resolve_expr_symbol(value.func, exports, mod_name, owner_class=None)
                if callee in ("fastapi.FastAPI", "fastapi.APIRouter", "FastAPI", "APIRouter"):
                    routers.add(target.id)
            val_str = _eval_str_expr(value, consts, doc_ids)
            if val_str is not None:
                consts[target.id] = val_str
            elif isinstance(value, (ast.Dict, ast.List, ast.Tuple, ast.Set)):
                syms = self._collect_container_symbols(
                    value, exports, mod_name, owner_class=None
                )
                if syms:
                    containers[target.id] = syms
            elif isinstance(value, ast.Call):
                fn_sym = self._resolve_expr_symbol(
                    value.func, exports, mod_name, owner_class=None
                )
                if fn_sym in ("getattr", "builtins.getattr"):
                    ga = self._resolve_expr_symbol(
                        value, exports, mod_name, owner_class=None
                    )
                    if ga:
                        exports[target.id] = ga
                elif fn_sym:
                    exports[target.id] = fn_sym
            else:
                resolved_rhs = self._resolve_expr_symbol(
                    value, exports, mod_name, owner_class=None
                )
                if resolved_rhs:
                    exports[target.id] = resolved_rhs

        for stmt in tree.body:
            if isinstance(stmt, ast.Import):
                for alias in stmt.names:
                    asname = alias.asname or alias.name.split(".")[0]
                    target = alias.name if alias.asname else alias.name.split(".")[0]
                    exports[asname] = target
            elif isinstance(stmt, ast.ImportFrom):
                base = _resolve_import_from(mod_name, is_pkg, stmt.module, stmt.level)
                for alias in stmt.names:
                    if alias.name == "*":
                        exports[f"__star__:{base}"] = base
                        continue
                    asname = alias.asname or alias.name
                    exports[asname] = f"{base}.{alias.name}" if base else alias.name
            elif isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)):
                exports[stmt.name] = f"{mod_name}.{stmt.name}"
            elif isinstance(stmt, ast.ClassDef):
                exports[stmt.name] = f"{mod_name}.{stmt.name}"
            elif isinstance(stmt, ast.Assign):
                for tgt in stmt.targets:
                    handle_binding(tgt, stmt.value)
            elif isinstance(stmt, ast.AnnAssign) and stmt.value is not None:
                handle_binding(stmt.target, stmt.value)

        return exports, consts, containers, routers

    def _register_class_metadata(self, mod_name: str, tree: ast.Module) -> None:
        exports = self.module_exports.get(mod_name, {})

        def walk_classes(body: list[ast.stmt], prefix: str) -> None:
            for stmt in body:
                if isinstance(stmt, ast.ClassDef):
                    cls_qn = f"{prefix}.{stmt.name}"
                    bases: list[str] = []
                    for b in stmt.bases:
                        bsym = self._resolve_expr_symbol(b, exports, mod_name, owner_class=None)
                        if bsym:
                            bases.append(bsym)
                    methods: dict[str, str] = {}
                    props: set[str] = set()
                    for member in stmt.body:
                        if isinstance(member, (ast.FunctionDef, ast.AsyncFunctionDef)):
                            m_qn = f"{cls_qn}.{member.name}"
                            methods[member.name] = m_qn
                            for dec in member.decorator_list:
                                if isinstance(dec, ast.Name) and dec.id == "property":
                                    props.add(m_qn)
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

    def _class_lifecycle_targets(self, cls_qn: str) -> set[str]:
        """Return lifecycle dunders & @property methods reachable on `cls_qn` and its bases."""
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
            targets |= self.class_properties.get(cur, set())
            for b in self.class_bases.get(cur, []):
                queue.append(b)
        return targets

    def _build(self) -> None:
        for mod_name, (src, is_pkg) in self.module_sources.items():
            tree = ast.parse(src, filename=mod_name)
            self._trees[mod_name] = tree
            doc_ids = _docstring_nodes(tree)
            exports, consts, containers, routers = self._collect_module_symbols(
                mod_name, is_pkg, tree, doc_ids
            )
            self.module_exports[mod_name] = exports
            self.module_consts[mod_name] = consts
            self.module_containers[mod_name] = containers
            self.module_routers[mod_name] = routers

        self._expand_star_imports(self.module_exports)
        for mod_name, tree in self._trees.items():
            self._register_class_metadata(mod_name, tree)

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
                parent_scope=dict(self.module_exports.get(mod_name, {})),
                parent_consts=dict(self.module_consts.get(mod_name, {})),
                parent_routers=set(self.module_routers.get(mod_name, set())),
            )

    def _index_body(
        self,
        body: list[ast.stmt],
        *,
        mod_name: str,
        is_pkg: bool,
        prefix: str,
        owner_class: str | None,
        doc_ids: set[int],
        parent_scope: dict[str, str],
        parent_consts: dict[str, str],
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
                # Also index nested `<locals>` functions so closure-factory dependencies
                # (`Depends(make_dep())`) and mounted local handlers resolve cleanly!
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

    def _index_nested_locals(
        self,
        body: list[ast.stmt],
        *,
        mod_name: str,
        is_pkg: bool,
        parent_qn: str,
        owner_class: str | None,
        doc_ids: set[int],
        parent_scope: dict[str, str],
        parent_consts: dict[str, str],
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

    def _canonicalize(self, symbol: str) -> str:
        cur = symbol
        seen: set[str] = set()
        while cur not in seen:
            seen.add(cur)
            if (
                cur in self.functions
                or cur in ACTION_FUNCTION_SINKS
                or cur in MODEL_OR_UNDERSTAND_SINKS
                or cur in self.class_bases
            ):
                return cur
            if "." not in cur:
                return cur
            mod_part, attr = cur.rsplit(".", 1)
            # Check inherited class method resolution
            if mod_part in self.class_bases:
                m_resolved = self._resolve_class_method(mod_part, attr)
                if m_resolved:
                    return m_resolved
            exports = self.module_exports.get(mod_part)
            if exports and attr in exports:
                nxt = exports[attr]
                if nxt != cur:
                    cur = nxt
                    continue
            parts = cur.split(".")
            moved = False
            for split_idx in range(len(parts) - 1, 0, -1):
                m_prefix = ".".join(parts[:split_idx])
                m_exports = self.module_exports.get(m_prefix)
                if m_exports and parts[split_idx] in m_exports:
                    base = m_exports[parts[split_idx]]
                    rest = ".".join(parts[split_idx + 1 :])
                    nxt = f"{base}.{rest}" if rest else base
                    if nxt != cur:
                        cur = nxt
                        moved = True
                        break
            if not moved:
                break
        return cur

    def _lookup_cross_module_const(
        self, expr: ast.AST, scope: dict[str, str], mod_name: str
    ) -> str | None:
        sym = self._resolve_expr_symbol(expr, scope, mod_name, owner_class=None)
        if not sym or "." not in sym:
            return None
        m_part, name_part = sym.rsplit(".", 1)
        return self.module_consts.get(m_part, {}).get(name_part)

    def _resolve_expr_symbol(
        self,
        expr: ast.AST,
        scope: dict[str, str],
        mod_name: str,
        *,
        owner_class: str | None,
    ) -> str | None:
        # Static `getattr(obj, "literal")` or aliased `builtins.getattr(obj, "literal")`
        if isinstance(expr, ast.Call) and len(expr.args) >= 2:
            fn_sym = self._resolve_expr_symbol(
                expr.func, scope, mod_name, owner_class=owner_class
            )
            if fn_sym in ("getattr", "builtins.getattr") and isinstance(
                expr.args[1], ast.Constant
            ) and isinstance(expr.args[1].value, str):
                base = self._resolve_expr_symbol(
                    expr.args[0], scope, mod_name, owner_class=owner_class
                )
                if base:
                    return self._canonicalize(f"{base}.{expr.args[1].value}")
                return None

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
                return resolved

        # `ClassName().method`
        if isinstance(expr, ast.Attribute) and isinstance(expr.value, ast.Call):
            cls_sym = self._resolve_expr_symbol(
                expr.value.func, scope, mod_name, owner_class=owner_class
            )
            if cls_sym:
                return self._canonicalize(f"{cls_sym}.{expr.attr}")

        parts = _dotted_name(expr)
        if not parts:
            return None
        head = parts[0]
        tail = parts[1:]
        if head in ("self", "cls") and owner_class and tail:
            resolved = self._resolve_class_method(owner_class, tail[0])
            if resolved and len(tail) == 1:
                return resolved
            return self._canonicalize(f"{owner_class}.{'.'.join(tail)}")
        if head in scope:
            base = scope[head]
            raw = f"{base}.{'.'.join(tail)}" if tail else base
            return self._canonicalize(raw)
        if not tail and f"{mod_name}.{head}" in self.module_exports.get(mod_name, {}).values():
            return self._canonicalize(f"{mod_name}.{head}")
        raw = ".".join(parts)
        return self._canonicalize(raw)

    def _is_known_router_decorator(
        self,
        dec_expr: ast.AST,
        scope: dict[str, str],
        routers: set[str],
        mod_name: str,
    ) -> bool:
        if isinstance(dec_expr, ast.Name) and dec_expr.id in _FRAMEWORK_DECORATOR_NAMES:
            return True
        if isinstance(dec_expr, ast.Attribute) and dec_expr.attr in _ROUTER_DECORATOR_METHODS:
            if isinstance(dec_expr.value, ast.Name) and dec_expr.value.id in routers:
                return True
            # Also handle `target.get(...)` when `target: FastAPI` parameter is annotated
            sym = self._resolve_expr_symbol(dec_expr.value, scope, mod_name, owner_class=None)
            if sym in ("fastapi.FastAPI", "fastapi.APIRouter", "FastAPI", "APIRouter"):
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
        parent_scope: dict[str, str],
        parent_consts: dict[str, str],
        parent_routers: set[str],
    ) -> tuple[FunctionInfo, dict[str, str], dict[str, str], set[str]]:
        scope = dict(parent_scope)
        consts = dict(parent_consts)
        routers = set(parent_routers)
        calls: set[str] = set()
        sql_writes: set[tuple[str, str]] = set()
        card_state_mutations: set[str] = set()
        forbidden_primitives: set[str] = set()
        outbound_http_sinks: set[str] = set()
        request_raw_reads: set[str] = set()
        request_param_names: set[str] = set()

        def cross_const(expr: ast.AST) -> str | None:
            return self._lookup_cross_module_const(expr, scope, mod_name)

        # Resolve parameter annotations through `scope` (catches `from fastapi import Request as Req`
        # AND `target: FastAPI` in `mount_console(target: FastAPI, ...)`).
        all_args = (
            list(fn_node.args.posonlyargs)
            + list(fn_node.args.args)
            + list(fn_node.args.kwonlyargs)
        )
        for arg in all_args:
            if arg.annotation is not None:
                ann_sym = self._resolve_expr_symbol(
                    arg.annotation, scope, mod_name, owner_class=owner_class
                )
                ann_parts = _dotted_name(arg.annotation)
                if ann_sym in (
                    "fastapi.Request",
                    "starlette.requests.Request",
                    "Request",
                ) or (ann_parts and ann_parts[-1] == "Request"):
                    request_param_names.add(arg.arg)
                if ann_sym in ("fastapi.FastAPI", "fastapi.APIRouter", "FastAPI", "APIRouter"):
                    routers.add(arg.arg)

        # Trace non-framework decorators (never blindly skip arbitrary `.get`!).
        for dec in fn_node.decorator_list:
            dec_expr = dec.func if isinstance(dec, ast.Call) else dec
            if self._is_known_router_decorator(dec_expr, scope, routers, mod_name):
                continue
            sym = self._resolve_expr_symbol(
                dec_expr, scope, mod_name, owner_class=owner_class
            )
            if sym:
                calls.add(sym)

        def bind_local(target: ast.AST, value: ast.AST) -> None:
            if isinstance(target, (ast.Tuple, ast.List)) and isinstance(
                value, (ast.Tuple, ast.List)
            ):
                for sub_t, sub_v in zip(target.elts, value.elts):
                    bind_local(sub_t, sub_v)
                return
            if not isinstance(target, ast.Name):
                return
            if isinstance(value, ast.Name) and value.id in request_param_names:
                request_param_names.add(target.id)
            val_str = _eval_str_expr(value, consts, doc_ids, cross_const)
            if val_str is not None:
                consts[target.id] = val_str
            elif isinstance(value, ast.Call):
                fn_sym = self._resolve_expr_symbol(
                    value.func, scope, mod_name, owner_class=owner_class
                )
                if fn_sym in ("fastapi.FastAPI", "fastapi.APIRouter", "FastAPI", "APIRouter"):
                    routers.add(target.id)
                if fn_sym in ("getattr", "builtins.getattr"):
                    ga = self._resolve_expr_symbol(
                        value, scope, mod_name, owner_class=owner_class
                    )
                    if ga:
                        scope[target.id] = ga
                elif fn_sym:
                    scope[target.id] = fn_sym
            else:
                rhs = self._resolve_expr_symbol(
                    value, scope, mod_name, owner_class=owner_class
                )
                if rhs:
                    scope[target.id] = rhs

        # Track imported module roots in scope so a local dict named `requests`
        # is never misclassified as `import requests`, while any real import
        # (`import requests [as r]`, `from httpx import post`, etc.) is caught.
        imported_roots: set[str] = {
            v.split(".", 1)[0]
            for k, v in scope.items()
            if not k.startswith("__star__:") and not v.startswith("packages.spine.")
        }

        # Pass 1 inside function: local imports, nested defs, local aliases/constants.
        for sub in ast.walk(fn_node):
            if sub is fn_node:
                continue
            if isinstance(sub, ast.Import):
                for alias in sub.names:
                    asname = alias.asname or alias.name.split(".")[0]
                    target = alias.name if alias.asname else alias.name.split(".")[0]
                    scope[asname] = target
                    imported_roots.add(target.split(".", 1)[0])
            elif isinstance(sub, ast.ImportFrom):
                base = _resolve_import_from(mod_name, is_pkg, sub.module, sub.level)
                if base and not base.startswith("packages.spine."):
                    imported_roots.add(base.split(".", 1)[0])
                for alias in sub.names:
                    if alias.name == "*":
                        for sym_name, sym_target in self.module_exports.get(base, {}).items():
                            if not sym_name.startswith("_"):
                                scope[sym_name] = sym_target
                        continue
                    asname = alias.asname or alias.name
                    scope[asname] = f"{base}.{alias.name}" if base else alias.name
            elif isinstance(sub, ast.Assign):
                for tgt in sub.targets:
                    bind_local(tgt, sub.value)
            elif isinstance(sub, ast.AnnAssign) and sub.value is not None:
                bind_local(sub.target, sub.value)
            elif isinstance(sub, ast.NamedExpr):
                bind_local(sub.target, sub.value)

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
            if sym in FORBIDDEN_QUALIFIED_CALLS or sym in FORBIDDEN_CALL_NAMES:
                forbidden_primitives.add(sym)
            if is_real_outbound_http(sym):
                outbound_http_sinks.add(sym)
            # If referencing a module-level dispatch container (dict/list/tuple),
            # pull every function/class stored inside it into `calls`.
            if "." in sym:
                m_part, c_part = sym.rsplit(".", 1)
                contained = self.module_containers.get(m_part, {}).get(c_part)
                if contained:
                    for item in contained:
                        canon = self._canonicalize(item)
                        calls.add(canon)
                        if canon in self.class_bases:
                            calls.update(self._class_lifecycle_targets(canon))

        # Pass 2 inside function: calls, conservative symbol references, SQL writes,
        # forbidden primitives, outbound HTTP/LLM calls, and Request raw reads.
        for sub in ast.walk(fn_node):
            if sub is fn_node:
                continue

            # SQL write extraction across string expressions
            if isinstance(sub, (ast.Constant, ast.BinOp, ast.JoinedStr)):
                if isinstance(sub, ast.Constant) and not isinstance(sub.value, str):
                    pass
                else:
                    rendered = _eval_str_expr(sub, consts, doc_ids, cross_const)
                    if rendered:
                        _extract_sql_from_string(rendered, sql_writes, card_state_mutations)

            # Reflective `.__dict__` attribute access
            if isinstance(sub, ast.Attribute) and sub.attr == "__dict__":
                forbidden_primitives.add(".__dict__")

            # Conservative reference-as-edge for any `Name`/`Attribute` resolving to
            # an indexed `packages.spine.*` callable/class, sink, container, or `sys.modules`.
            if isinstance(sub, (ast.Name, ast.Attribute)):
                if isinstance(sub, ast.Name) and sub.id in self.module_containers.get(
                    mod_name, {}
                ):
                    for item in self.module_containers[mod_name][sub.id]:
                        record_symbol_edge(self._canonicalize(item))
                ref_sym = self._resolve_expr_symbol(
                    sub, scope, mod_name, owner_class=owner_class
                )
                if ref_sym == "sys.modules":
                    forbidden_primitives.add("sys.modules")
                elif ref_sym and (
                    ref_sym in ACTION_FUNCTION_SINKS
                    or ref_sym in MODEL_OR_UNDERSTAND_SINKS
                    or ref_sym in FORBIDDEN_QUALIFIED_CALLS
                    or is_real_outbound_http(ref_sym)
                    or (
                        ref_sym.startswith("packages.spine.")
                        and (ref_sym in self.functions or ref_sym in self.class_bases)
                    )
                ):
                    record_symbol_edge(ref_sym)
                elif ref_sym and "." in ref_sym:
                    m_part, c_part = ref_sym.rsplit(".", 1)
                    if c_part in self.module_containers.get(m_part, {}):
                        record_symbol_edge(ref_sym)

            if not isinstance(sub, ast.Call):
                continue

            # Check `.execute(sql_expr, ...)` / `sql.SQL(...)` / `sql.Composed(...)` / `"".join(...)`
            rendered_call = _eval_str_expr(sub, consts, doc_ids, cross_const)
            if rendered_call:
                _extract_sql_from_string(rendered_call, sql_writes, card_state_mutations)
            if (
                isinstance(sub.func, ast.Attribute)
                and sub.func.attr in ("execute", "executemany")
                and sub.args
            ):
                rendered_arg = _eval_str_expr(sub.args[0], consts, doc_ids, cross_const)
                if rendered_arg:
                    _extract_sql_from_string(rendered_arg, sql_writes, card_state_mutations)

            # Check `req.body()` / `req.json()` / `req.form()` / `req.stream()`
            if (
                isinstance(sub.func, ast.Attribute)
                and sub.func.attr in ("body", "json", "form", "stream")
                and isinstance(sub.func.value, ast.Name)
                and sub.func.value.id in request_param_names
            ):
                request_raw_reads.add(f"{sub.func.value.id}.{sub.func.attr}()")

            # Resolve callee FIRST (catches aliased `getattr` / `builtins.getattr`!)
            callee = self._resolve_expr_symbol(
                sub.func, scope, mod_name, owner_class=owner_class
            )
            if callee in ("getattr", "builtins.getattr"):
                if len(sub.args) >= 2:
                    if isinstance(sub.args[1], ast.Constant) and isinstance(
                        sub.args[1].value, str
                    ):
                        resolved_ga = self._resolve_expr_symbol(
                            sub, scope, mod_name, owner_class=owner_class
                        )
                        record_symbol_edge(resolved_ga)
                    else:
                        forbidden_primitives.add("dynamic_getattr")
                continue

            if isinstance(sub.func, ast.Name) and sub.func.id in FORBIDDEN_CALL_NAMES:
                forbidden_primitives.add(sub.func.id)

            record_symbol_edge(callee)

            callee_tail = None
            if isinstance(sub.func, ast.Name):
                callee_tail = sub.func.id
            elif isinstance(sub.func, ast.Attribute):
                callee_tail = sub.func.attr

            if callee_tail in _INDIRECT_FIRST_ARG_CALLS and sub.args:
                record_symbol_edge(
                    self._resolve_expr_symbol(
                        sub.args[0], scope, mod_name, owner_class=owner_class
                    )
                )
            if callee_tail in _INDIRECT_SECOND_ARG_CALLS and len(sub.args) >= 2:
                record_symbol_edge(
                    self._resolve_expr_symbol(
                        sub.args[1], scope, mod_name, owner_class=owner_class
                    )
                )
            if callee_tail in _INDIRECT_TARGET_KWARG_CALLS:
                for kw in sub.keywords:
                    if kw.arg == "target":
                        record_symbol_edge(
                            self._resolve_expr_symbol(
                                kw.value, scope, mod_name, owner_class=owner_class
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


def _audit_annotation_strict(
    ann: Any,
    trail: str,
    *,
    require_base_model: bool = False,
    seen_types: set[Any] | None = None,
) -> list[str]:
    """Audit a FastAPI parameter / Pydantic field annotation recursively (fail-closed)."""
    errors: list[str] = []
    if seen_types is None:
        seen_types = set()

    # Explicitly reject `pydantic.JsonValue` and any untyped/unresolved annotation.
    if (
        ann is Any
        or ann is dict
        or ann is object
        or ann is JsonValue
        or ann is inspect.Parameter.empty
        or isinstance(ann, (str, typing.ForwardRef))
        or ann in (list, set, tuple, frozenset)
    ):
        errors.append(f"{trail}: untyped/permissive or unresolved annotation {ann!r}")
        return errors

    # Unwrap PEP 695 / typing_extensions `TypeAliasType` (e.g. `type Bad = dict[str, Any]`)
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

    if origin in (dict, Mapping):
        errors.append(f"{trail}: untyped mapping annotation {ann!r}")
        return errors

    if origin is typing.Literal:
        if not args:
            errors.append(f"{trail}: empty Literal annotation")
        return errors

    if origin is typing.Annotated and args:
        return _audit_annotation_strict(
            args[0], trail, require_base_model=require_base_model, seen_types=seen_types
        )

    # Pydantic BaseModel
    if isinstance(ann, type) and issubclass(ann, BaseModel):
        if ann in seen_types:
            return errors
        seen_types.add(ann)
        if not _is_pydantic_forbid_config(ann.model_config):
            errors.append(
                f"{trail}: Pydantic model {ann.__name__} must set extra='forbid' "
                f"(found {ann.model_config.get('extra')!r})"
            )
        for field_name, field_info in ann.model_fields.items():
            errors.extend(
                _audit_annotation_strict(
                    field_info.annotation,
                    f"{trail}.{ann.__name__}.{field_name}",
                    require_base_model=False,
                    seen_types=seen_types,
                )
            )
        return errors

    # TypedDict — forbid unless closed/extra='forbid' AND strictly typed fields
    if typing.is_typeddict(ann):
        if ann in seen_types:
            return errors
        seen_types.add(ann)
        if require_base_model:
            errors.append(
                f"{trail}: action body must be a Pydantic BaseModel, got TypedDict {ann.__name__}"
            )
            return errors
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

    # Dataclasses — forbid on action bodies; on nested fields require Pydantic extra='forbid' + strict fields
    if isinstance(ann, type) and dataclasses.is_dataclass(ann):
        if ann in seen_types:
            return errors
        seen_types.add(ann)
        if require_base_model:
            errors.append(
                f"{trail}: action body must be a Pydantic BaseModel, got dataclass {ann.__name__}"
            )
            return errors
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

    if origin is not None:
        non_none = [a for a in args if a is not type(None)]
        if require_base_model:
            if not non_none or not all(
                isinstance(a, type) and issubclass(a, BaseModel) for a in non_none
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

    if require_base_model:
        errors.append(f"{trail}: action body must be a Pydantic BaseModel, got {ann!r}")
    return errors


def _member_route_checks_closed_buttons(fn_info: FunctionInfo | None, param_name: str) -> bool:
    """Verify `ride_back_answer` guards `word not in ride_back.BUTTONS` before acting."""
    if fn_info is None:
        return False
    for sub in ast.walk(fn_info.node):
        if isinstance(sub, ast.Compare) and len(sub.ops) == 1 and len(sub.comparators) == 1:
            if isinstance(sub.ops[0], (ast.NotIn, ast.In)) and isinstance(sub.left, ast.Name):
                if sub.left.id == param_name:
                    comp = _dotted_name(sub.comparators[0])
                    if comp and comp[-1] == "BUTTONS":
                        return True
    return False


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
        # ZERO body/query/header/cookie/Request/WebSocket across the full Dependant tree.
        path_params = {p.name: p.field_info.annotation for p in root_dep.path_params}
        if not path_params or not any(
            getattr(ann, "__name__", None) == "UUID" for ann in path_params.values()
        ):
            violations.append(
                f"{route.key}: member action surface lacks a typed UUID capability token"
            )
        fn_info = graph.functions.get(route.endpoint_qualname or "")
        for pname, pann in path_params.items():
            if getattr(pann, "__name__", None) == "UUID":
                continue
            origin = typing.get_origin(pann)
            is_closed_enum = origin is typing.Literal or (
                isinstance(pann, type) and issubclass(pann, enum.Enum)
            )
            if not is_closed_enum and not _member_route_checks_closed_buttons(fn_info, pname):
                violations.append(
                    f"{route.key}: member surface path param {pname!r} ({pann!r}) must be "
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

    # Walk EVERY Dependant node (root + every nested Depends(...)) for strict typing,
    # forbidden WebSockets, and forbidden raw Request reads!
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
                _audit_annotation_strict(
                    param.field_info.annotation,
                    f"{node_label} body:{param.name}",
                    require_base_model=True,
                )
            )
        for group_name in ("path_params", "query_params", "header_params", "cookie_params"):
            for param in getattr(node, group_name, ()) or ():
                violations.extend(
                    _audit_annotation_strict(
                        param.field_info.annotation,
                        f"{node_label} {group_name}:{param.name}",
                        require_base_model=False,
                    )
                )

        dep_req_name = getattr(node, "request_param_name", None)
        ast_req_names = fn_info.request_param_names if fn_info else set()
        ast_raw_reads = fn_info.request_raw_reads if fn_info else set()
        # Also detect raw reads on `dep_req_name` if annotation wasn't resolved statically
        extra_reads: set[str] = set()
        if dep_req_name and fn_info is not None:
            for sub in ast.walk(fn_info.node):
                if (
                    isinstance(sub, ast.Call)
                    and isinstance(sub.func, ast.Attribute)
                    and sub.func.attr in ("body", "json", "form", "stream")
                    and isinstance(sub.func.value, ast.Name)
                    and sub.func.value.id == dep_req_name
                ):
                    extra_reads.add(f"{dep_req_name}.{sub.func.attr}()")
        all_raw_reads = ast_raw_reads | extra_reads
        has_raw_req = dep_req_name is not None or bool(ast_req_names) or bool(all_raw_reads)

        if has_raw_req:
            if not is_root and node_call is require_operator:
                continue
            if is_root and route.key in GOVERNED_HANDOFF_STRICT_BODY_ROUTES:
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
                    f"{node_label}: action-reaching route/dependency accepts raw Request "
                    f"(param={dep_req_name!r}, ast_params={sorted(ast_req_names)}, "
                    f"reads={sorted(all_raw_reads)}) instead of a validated Pydantic BaseModel"
                )

    return violations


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
        custom.append(unw)

    walk(lifespan_obj)
    return custom


def _audit_app_hooks(
    target_app: FastAPI,
    graph: SpineCallGraph,
) -> tuple[list[str], list[str], list[str], list[str]]:
    """Audit `user_middleware`, `exception_handlers`, `lifespan_context`, `on_startup`, `on_shutdown`
    on `target_app` AND recursively on any `Mount`ed sub-apps."""
    hook_action_violations: list[str] = []
    hook_model_violations: list[str] = []
    hook_forbidden_violations: list[str] = []
    hook_unindexed: list[str] = []
    seen_apps: set[int] = set()

    def check_callable(label: str, fn_obj: Any, qualname: str | None) -> None:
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

    def audit_one(cur_app: Any, prefix: str) -> None:
        if cur_app is None or id(cur_app) in seen_apps:
            return
        seen_apps.add(id(cur_app))

        # 1. Middleware (`user_middleware`)
        for mw in getattr(cur_app, "user_middleware", ()) or ():
            mw_cls = mw.cls
            mw_kwargs = getattr(mw, "kwargs", None) or {}
            dispatch_fn = mw_kwargs.get("dispatch")
            if dispatch_fn is not None:
                check_callable(
                    f"{prefix}middleware:{mw_cls.__name__}(dispatch)",
                    dispatch_fn,
                    _endpoint_qualname(dispatch_fn),
                )
                continue
            cls_mod = getattr(mw_cls, "__module__", "")
            if cls_mod.startswith(("starlette.", "fastapi.")):
                continue
            call_qn = f"{cls_mod}.{mw_cls.__qualname__}.__call__"
            dispatch_qn = f"{cls_mod}.{mw_cls.__qualname__}.dispatch"
            if call_qn in graph.functions:
                check_callable(f"{prefix}middleware:{mw_cls.__name__}", mw_cls, call_qn)
            elif dispatch_qn in graph.functions:
                check_callable(f"{prefix}middleware:{mw_cls.__name__}", mw_cls, dispatch_qn)
            else:
                hook_unindexed.append(f"{prefix}middleware:{mw_cls.__name__} -> {call_qn}")

        # 2. Exception handlers
        for exc_key, handler in (getattr(cur_app, "exception_handlers", None) or {}).items():
            if handler in FASTAPI_BUILTIN_EXCEPTION_HANDLERS:
                continue
            check_callable(
                f"{prefix}exception_handler:{getattr(exc_key, '__name__', exc_key)}",
                handler,
                _endpoint_qualname(handler),
            )

        # 3. Startup / shutdown / lifespan hooks (recursively unwrapping merged lifespans)
        router = getattr(cur_app, "router", None)
        for fn in list(getattr(router, "on_startup", ()) or ()):
            check_callable(f"{prefix}on_startup", fn, _endpoint_qualname(fn))
        for fn in list(getattr(router, "on_shutdown", ()) or ()):
            check_callable(f"{prefix}on_shutdown", fn, _endpoint_qualname(fn))

        lifespan = getattr(router, "lifespan_context", None)
        if lifespan is not None:
            for custom_life in _unwrap_custom_lifespans(lifespan):
                check_callable(
                    f"{prefix}lifespan_context",
                    custom_life,
                    _endpoint_qualname(custom_life),
                )

        # 4. Recurse into any `Mount`ed sub-apps carrying middleware/exception_handlers/router
        def walk_mounts(routes_seq: Any) -> None:
            for route in routes_seq or ():
                if hasattr(route, "effective_candidates"):
                    walk_mounts(
                        list(route.effective_candidates())
                        + list(route.effective_low_priority_routes())
                    )
                    continue
                if isinstance(route, Mount):
                    sub_app = getattr(route, "app", None)
                    if sub_app is not None and any(
                        hasattr(sub_app, attr)
                        for attr in ("user_middleware", "exception_handlers", "router")
                    ):
                        mount_path = getattr(route, "path", "") or "/"
                        audit_one(sub_app, f"{prefix}mount({mount_path}):")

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
        if r.endpoint_qualname:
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


if __name__ == "__main__":
    unittest.main()
