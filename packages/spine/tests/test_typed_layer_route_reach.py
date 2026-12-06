"""Phase 3 Track P3-3 (`3_Engineering.md` §7 OWED): route-wide reach check for the typed layer.

Promise (`3_Engineering.md` §7):
    "No path from raw outside content to an action except through the typed layer —
     kept for the edge; OWED: a reach check over every route"

This module is a zero-database (`TEST 1`, zero `db_util` import) fail-closed static +
live-FastAPI reachability verification over EVERY route registered on
`packages.spine.api.app.app` and EVERY Python module under `packages/spine/`:

1. **Complete Live FastAPI Route Census** (`resolve_app_routes`):
   Introspects `app.routes` including `_IncludedRouter` (`effective_candidates` /
   `effective_low_priority_routes`), `Mount`, `APIRoute`, raw Starlette `Route`, and
   WebSocket routes. Refuses duplicate `(method, path)` entries, unclassifiable route
   shapes, unclassified new routes, and stale classification entries.

2. **Whole-Package AST Call-Graph & SQL-Sink Reachability Analyzer** (`SpineCallGraph`):
   Parses every non-test `.py` file in `packages/spine/` (and optional virtual overlays
   for self-tests) and resolves:
   - direct calls, module-qualified calls, `import`/`from ... import ... as ...` aliases,
     relative imports, and transitive re-exports,
   - class methods (`self.m`, `cls.m`, `Cls().m`, local instance tracking),
   - nested functions, closures, lambdas, non-routing decorators,
   - `Depends(...)` dependency trees on live FastAPI `APIRoute.dependant`,
   - indirect dispatch: `BackgroundTasks.add_task`, `run_in_threadpool`,
     `asyncio.to_thread`, `run_in_executor`, `executor.submit`, `Thread(target=...)`,
     `Process(target=...)`, `functools.partial`, and higher-order passing of sink
     callables,
   - static `getattr(mod, "attr")` indirection (resolved to `mod.attr`) and dynamic
     `getattr(obj, non_literal)` / `eval` / `exec` / `compile` / `__import__` /
     `importlib.import_module` / `subprocess` / `os.system` / `os.popen` (flagged fail-closed),
   - docstring-free SQL write extraction (`INSERT INTO`, `UPDATE`, `DELETE FROM`,
     `TRUNCATE`) across string literals, concatenations, f-strings, `.replace`/`.format`,
     and module-level SQL constants, plus dynamic SQL table interpolation.

3. **Core Invariants**:
   - **Invariant A**: ZERO `outside_raw_ingress`, `outside_read_or_ack`, `auth_or_health`,
     or `operator_read` routes may transitively reach ANY Python action sink, SQL action
     table write, card state-machine mutation, or forbidden dynamic/shell primitive.
   - **Invariant B & D**: Every route that transitively reaches ANY action sink MUST be
     classified as an authorized surface (`operator_typed_action` with `require_operator`
     wired on its live `APIRoute.dependant`, or capability-token `member_surface` with
     zero free-text body), MUST accept ONLY strictly typed Pydantic `BaseModel`
     (`extra="forbid"`, recursively free of `Any`/`dict`/`Mapping`/`object`) or typed
     constrained path/query parameters (except the closed, mechanically-audited 3
     governed-handoff routes that route `await req.body()` strictly through
     `packages.spine.triage.handoff.parse_body` -> `artifact_body`/`reason_body`), and
     MUST reach zero forbidden primitives.
   - **Invariant C**: ZERO routes may transitively reach raw model/LLM entry points
     (`packages.spine.understand.*` execution/provider calls); `packages/spine/understand/`
     itself reaches ZERO action sinks; and all U-step contracts enforce `extra="forbid"`
     and `frozen=True`.

4. **Kill-Table Self-Tests** (`TypedLayerRouteReachSelfTest`):
   Concrete mutation tests proving every detection leg fails closed on planted violations
   and stays green on lawful intake/action controls.
"""
from __future__ import annotations

import ast
import inspect
import pathlib
import re
import sys
import typing
import unittest
from collections import deque
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from fastapi import APIRouter, BackgroundTasks, Depends, FastAPI, Request  # noqa: E402
from fastapi.staticfiles import StaticFiles  # noqa: E402
from pydantic import BaseModel, ConfigDict, Field  # noqa: E402
from starlette.routing import Mount, Route, WebSocketRoute  # noqa: E402
import tempfile  # noqa: E402

from packages.spine.api import app as api_app  # noqa: E402
from packages.spine.api.session import (  # noqa: E402
    WitnessedOperator,
    require_operator,
)
from packages.spine.understand import contracts as understand_contracts  # noqa: E402

SPINE_ROOT = REPO_ROOT / "packages" / "spine"

# ── Closed Route Surface Classification ──────────────────────────────────────
# Every served route on `packages.spine.api.app.app` MUST appear here with its
# surface class. Any new route not listed here fails the census immediately;
# any entry listed here that no longer exists on `app` also fails immediately.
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
    # UUID capability token minted only after operator approval + closed 3-word
    # enum (`yes`/`no`/`unsure`), zero free-text body.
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

# Only present when `web/dist` exists on disk and `mount_console(app, CONSOLE_DIST)` ran.
OPTIONAL_BUILT_CONSOLE_ROUTES: dict[str, str] = {
    "GET /{spa_path:path}": "outside_read_or_ack",
}

# The closed set of 3 governed-handoff operator routes that validate strict canonical
# JSON bytes via `packages.spine.triage.handoff.parse_body` + `artifact_body`/`reason_body`
# instead of a FastAPI Pydantic body parameter (so duplicate JSON keys and nonfinite
# numbers are rejected before JSON decoding). Each is verified mechanically below.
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

# Built-in FastAPI docs endpoints (not defined inside `packages.spine`).
FASTAPI_BUILTIN_DOC_ROUTES = frozenset({
    "GET /openapi.json",
    "GET /docs",
    "GET /docs/oauth2-redirect",
    "GET /redoc",
})

# ── Closed Sets of Action Sinks ──────────────────────────────────────────────
ACTION_FUNCTION_SINKS: dict[str, str] = {
    # Outbound dispatch & send plane
    "packages.spine.notify.dispatch.claim_for_send": "notify_dispatch",
    "packages.spine.notify.dispatch.proceed_to_wire": "notify_dispatch",
    "packages.spine.notify.send.run_send": "notify_send",
    "packages.spine.notify.send.resume_send": "notify_send",
    "packages.spine.notify.send.release_deferred": "notify_send",
    "packages.spine.notify.send.record_unsendable": "notify_send",
    "packages.spine.notify.send.mark_ambiguous": "notify_send",
    "packages.spine.notify.send.reconcile_ambiguous": "notify_send",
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

    # Work orders, assignments, routing, triage ratification, protection, verification
    "packages.spine.workorder.store.draft_work_order": "work_order",
    "packages.spine.workorder.store.record_poll": "work_order",
    "packages.spine.workorder.store.record_manual_entry": "work_order",
    "packages.spine.workorder.store.abandon_draft": "work_order",
    "packages.spine.workorder.store.close_work_order": "work_order",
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

    # Operator adjudication / quarantine readmit / worker beat
    "packages.spine.appeal.answer_appeal": "appeal_verdict",
    "packages.spine.appeal.take_over_appeal": "appeal_verdict",
    "packages.spine.record_requests.answer": "record_request_verdict",
    "packages.spine.record_requests.pass_to_backup": "record_request_verdict",
    "packages.spine.record_requests.close_flood": "record_request_verdict",
    "packages.spine.intake.damper.readmit_quarantined": "quarantine_readmit",
    "packages.spine.worker.beat": "worker_beat",
}

# SQL write sinks: `(verb, schema.table) -> category`.
# Catches direct SQL mutations that bypass Python action helper functions.
_ALL_WRITE_VERBS = ("INSERT", "UPDATE", "DELETE", "TRUNCATE")
_FULL_WRITE_ACTION_TABLES: dict[str, str] = {
    "spine.outbox": "sql_outbox",
    "spine.pages": "sql_pages",
    "spine.page_deliveries": "sql_pages",
    "spine.page_delivery_attempts": "sql_pages",
    "spine.page_manual_fallbacks": "sql_pages",
    "spine.work_orders": "sql_work_orders",
    "spine.notices": "sql_notices",
    "spine.approvals": "sql_approvals",
    "spine.approval_tokens": "sql_approvals",
    "spine.audiences": "sql_audiences",
    "spine.emergency_handoffs": "sql_emergency_handoff",
    "spine.emergency_handoff_artifacts": "sql_emergency_handoff",
    "spine.emergency_handoff_attempts": "sql_emergency_handoff",
    "spine.emergency_handoff_permits": "sql_emergency_handoff",
    "spine.emergency_handoff_revocations": "sql_emergency_handoff",
    "spine.emergency_handoff_outbox": "sql_emergency_handoff",
    "spine.tenant_send_freeze": "sql_send_freeze",
    "spine.send_policy": "sql_send_policy",
    "spine.releases": "sql_releases",
    "spine.assignment_states": "sql_assignments",
    "spine.escalation_tasks": "sql_escalations",
    "spine.restore_reach_tasks": "sql_restore_reach",
    "spine.impact_snapshots": "sql_impact",
    "spine.impact_deltas": "sql_impact",
    "spine.oncall_roster": "sql_oncall_roster",
    "spine.oncall_contacts": "sql_oncall_roster",
    "spine.ride_back_asks": "sql_ride_back",
    "spine.last_inch_holders": "sql_last_inch",
    "spine.events": "sql_chain_bypass",
    "spine.chain_state": "sql_chain_bypass",
}

ACTION_SQL_SINKS: dict[tuple[str, str], str] = {
    **{
        (verb, table): cat
        for table, cat in _FULL_WRITE_ACTION_TABLES.items()
        for verb in _ALL_WRITE_VERBS
    },
    # Member intake lawfully INSERTs into `spine.appeals` (`appeal.open_appeal`)
    # and `spine.record_requests` (`record_requests.file_request`).
    # UPDATE/DELETE/TRUNCATE on either is an operator/verdict mutation.
    ("UPDATE", "spine.appeals"): "sql_appeal_verdict",
    ("DELETE", "spine.appeals"): "sql_appeal_verdict",
    ("TRUNCATE", "spine.appeals"): "sql_appeal_verdict",
    ("UPDATE", "spine.record_requests"): "sql_record_request_verdict",
    ("DELETE", "spine.record_requests"): "sql_record_request_verdict",
    ("TRUNCATE", "spine.record_requests"): "sql_record_request_verdict",
    # Quarantine readmission / mutation (not append-only quarantine insert on poison)
    ("UPDATE", "spine.staging_quarantine"): "sql_quarantine_mutation",
    ("DELETE", "spine.staging_quarantine"): "sql_quarantine_mutation",
    ("TRUNCATE", "spine.staging_quarantine"): "sql_quarantine_mutation",
    # Card deletion is never lawful from any route
    ("DELETE", "spine.cards"): "sql_card_delete",
    ("TRUNCATE", "spine.cards"): "sql_card_delete",
}

# Raw model / LLM / understanding execution entry points (Invariant C).
MODEL_OR_UNDERSTAND_SINKS: dict[str, str] = {
    "packages.spine.understand.client.stream_call": "llm_wire_call",
    "packages.spine.understand.provider.make_anthropic_call": "llm_provider",
    "packages.spine.understand.provider.make_openai_compat_call": "llm_provider",
    "packages.spine.understand.pipeline.run_pipeline": "understand_pipeline",
    "packages.spine.understand.pipeline.enter_understanding": "understand_pipeline",
    "packages.spine.understand.runs.record_step": "understand_runs",
}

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
})

# Regexes for SQL write extraction.
_SQL_WRITE_RE = re.compile(
    r"\b(INSERT\s+INTO|UPDATE|DELETE\s+FROM|TRUNCATE(?:\s+TABLE)?)"
    r"\s+([a-zA-Z_][a-zA-Z0-9_]*\.[a-zA-Z_][a-zA-Z0-9_]*)",
    re.IGNORECASE,
)
_SQL_DYNAMIC_TABLE_RE = re.compile(
    r"\b(INSERT\s+INTO|UPDATE|DELETE\s+FROM|TRUNCATE(?:\s+TABLE)?)"
    r"\s+(?:[a-zA-Z_][a-zA-Z0-9_]*\.)?\{[^}]*\}",
    re.IGNORECASE,
)
_SQL_CARD_STATE_UPDATE_RE = re.compile(
    r"\bUPDATE\s+spine\.cards\b[^;]*\bSET\b[^;]*\b(base|resolve|protect)\s*=",
    re.IGNORECASE | re.DOTALL,
)

# Indirect invocation functions whose first (or named) argument is a callable target.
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
_FRAMEWORK_DECORATOR_ATTRS = frozenset({
    "get", "post", "put", "delete", "patch", "options", "head", "trace",
    "api_route", "websocket", "exception_handler", "middleware",
    "on_event", "field_validator", "model_validator", "model_serializer",
})
_FRAMEWORK_DECORATOR_NAMES = frozenset({
    "contextmanager", "asynccontextmanager", "classmethod", "staticmethod",
    "property", "dataclass", "field_validator", "model_validator",
    "model_serializer", "lru_cache", "cache", "wraps",
})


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

        # FastAPI >= 0.141 included routers expose resolved routes via effective_candidates()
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

        # Mounted sub-apps (`Mount`)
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

        # Raw Starlette `Route` or `WebSocketRoute`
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


def dependant_callables(dependant: Any) -> list[tuple[str, Any]]:
    """Return every dependency callable `(qualname, fn)` in FastAPI's resolved `Dependant` tree."""
    if dependant is None:
        return []
    out: list[tuple[str, Any]] = []
    seen: set[int] = set()
    stack = list(getattr(dependant, "dependencies", ()) or ())
    while stack:
        dep = stack.pop()
        if id(dep) in seen:
            continue
        seen.add(id(dep))
        call = getattr(dep, "call", None)
        if call is not None:
            qn = _endpoint_qualname(call)
            if qn:
                out.append((qn, call))
        stack.extend(getattr(dep, "dependencies", ()) or ())
    return out


def has_operator_dependency(dependant: Any) -> bool:
    """True iff `require_operator` is wired anywhere in the route's resolved `Dependant` tree."""
    return any(fn is require_operator for _qn, fn in dependant_callables(dependant))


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
    request_raw_reads: set[str]
    node: ast.FunctionDef | ast.AsyncFunctionDef


def _module_name_for_path(py_path: pathlib.Path, root: pathlib.Path) -> str:
    rel = py_path.relative_to(root.parents[1])
    parts = list(rel.with_suffix("").parts)
    if parts and parts[-1] == "__init__":
        parts = parts[:-1]
    return ".".join(parts)


def _docstring_nodes(tree: ast.AST) -> set[int]:
    """Return AST node ids of module/class/function docstring `ast.Constant` nodes."""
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
) -> str | None:
    """Best-effort static string reconstruction for SQL write detection."""
    if id(node) in doc_ids:
        return None
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.Name) and node.id in const_map:
        return const_map[node.id]
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        left = _eval_str_expr(node.left, const_map, doc_ids)
        right = _eval_str_expr(node.right, const_map, doc_ids)
        if left is not None and right is not None:
            return left + right
        return (left or "{expr}") + (right or "{expr}")
    if isinstance(node, ast.JoinedStr):
        parts: list[str] = []
        for val in node.values:
            if isinstance(val, ast.Constant) and isinstance(val.value, str):
                parts.append(val.value)
            elif isinstance(val, ast.FormattedValue):
                sub = _eval_str_expr(val.value, const_map, doc_ids)
                parts.append(sub if sub is not None else "{expr}")
        return "".join(parts)
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
        if node.func.attr in ("replace", "format"):
            return _eval_str_expr(node.func.value, const_map, doc_ids)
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


def _extract_sql_from_string(
    text: str,
    sql_writes: set[tuple[str, str]],
    card_state_mutations: set[str],
) -> None:
    for m in _SQL_WRITE_RE.finditer(text):
        verb = m.group(1).upper().split()[0]
        table = m.group(2).lower()
        sql_writes.add((verb, table))
    if _SQL_DYNAMIC_TABLE_RE.search(text):
        sql_writes.add(("DYNAMIC_WRITE", "sql:dynamic_table"))
    m_card = _SQL_CARD_STATE_UPDATE_RE.search(text)
    if m_card:
        card_state_mutations.add(f"card_state_mutation:{m_card.group(1).lower()}")


class SpineCallGraph:
    """Whole-package AST call-graph & SQL-sink analyzer for `packages/spine/`."""

    def __init__(
        self,
        module_sources: dict[str, tuple[str, bool]],
    ) -> None:
        self.module_sources = module_sources
        self.functions: dict[str, FunctionInfo] = {}
        self.module_exports: dict[str, dict[str, str]] = {}
        self.module_consts: dict[str, dict[str, str]] = {}
        self.module_classes: dict[str, set[str]] = {}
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
        """Clone this parsed call graph with virtual overlay modules (fast for self-tests)."""
        clone = SpineCallGraph.__new__(SpineCallGraph)
        clone.module_sources = dict(self.module_sources)
        clone.functions = dict(self.functions)
        clone.module_exports = {k: dict(v) for k, v in self.module_exports.items()}
        clone.module_consts = {k: dict(v) for k, v in self.module_consts.items()}
        clone.module_classes = {k: set(v) for k, v in self.module_classes.items()}
        clone._trees = dict(self._trees)

        for mod_name, src in extra_modules.items():
            clone.module_sources[mod_name] = (src, False)
            # Clear any previously indexed functions in an overlaid module
            prefix = f"{mod_name}."
            for existing in [q for q in clone.functions if q.startswith(prefix)]:
                del clone.functions[existing]
            tree = ast.parse(src, filename=mod_name)
            clone._trees[mod_name] = tree
            doc_ids = _docstring_nodes(tree)
            exports, consts, classes = clone._collect_module_symbols(
                mod_name, False, tree, doc_ids
            )
            clone.module_exports[mod_name] = exports
            clone.module_consts[mod_name] = consts
            clone.module_classes[mod_name] = classes

        for mod_name in extra_modules:
            clone._expand_star_imports({mod_name: clone.module_exports[mod_name]})
            tree = clone._trees[mod_name]
            doc_ids = _docstring_nodes(tree)
            clone._index_body(
                tree.body,
                mod_name=mod_name,
                is_pkg=False,
                prefix=mod_name,
                owner_class=None,
                doc_ids=doc_ids,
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

    def _collect_module_symbols(
        self,
        mod_name: str,
        is_pkg: bool,
        tree: ast.Module,
        doc_ids: set[int],
    ) -> tuple[dict[str, str], dict[str, str], set[str]]:
        exports: dict[str, str] = {}
        consts: dict[str, str] = {}
        classes: set[str] = set()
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
                classes.add(stmt.name)
            elif isinstance(stmt, ast.Assign) and len(stmt.targets) == 1:
                tgt = stmt.targets[0]
                if isinstance(tgt, ast.Name):
                    val_str = _eval_str_expr(stmt.value, consts, doc_ids)
                    if val_str is not None:
                        consts[tgt.id] = val_str
                    else:
                        resolved_rhs = self._resolve_expr_symbol(
                            stmt.value, exports, mod_name, owner_class=None
                        )
                        if resolved_rhs:
                            exports[tgt.id] = resolved_rhs
        return exports, consts, classes

    def _build(self) -> None:
        # Pass 1: parse all modules, collect module-level imports, constants,
        # classes, and function/method definitions.
        for mod_name, (src, is_pkg) in self.module_sources.items():
            tree = ast.parse(src, filename=mod_name)
            self._trees[mod_name] = tree
            doc_ids = _docstring_nodes(tree)
            exports, consts, classes = self._collect_module_symbols(
                mod_name, is_pkg, tree, doc_ids
            )
            self.module_exports[mod_name] = exports
            self.module_consts[mod_name] = consts
            self.module_classes[mod_name] = classes

        # Expand any module-level wildcard `from X import *` exports now that
        # all modules' symbol tables are populated.
        self._expand_star_imports(self.module_exports)

        # Pass 2: analyze every function & method body.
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
    ) -> None:
        for stmt in body:
            if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)):
                qn = f"{prefix}.{stmt.name}"
                info = self._analyze_function(
                    stmt,
                    qualname=qn,
                    mod_name=mod_name,
                    is_pkg=is_pkg,
                    owner_class=owner_class,
                    doc_ids=doc_ids,
                )
                self.functions[qn] = info
            elif isinstance(stmt, ast.ClassDef):
                cls_qn = f"{prefix}.{stmt.name}"
                self._index_body(
                    stmt.body,
                    mod_name=mod_name,
                    is_pkg=is_pkg,
                    prefix=cls_qn,
                    owner_class=cls_qn,
                    doc_ids=doc_ids,
                )

    def _canonicalize(self, symbol: str) -> str:
        """Follow module re-exports transitively to the defining module.symbol."""
        cur = symbol
        seen: set[str] = set()
        while cur not in seen:
            seen.add(cur)
            if cur in self.functions or cur in ACTION_FUNCTION_SINKS or cur in MODEL_OR_UNDERSTAND_SINKS:
                return cur
            if "." not in cur:
                return cur
            mod_part, attr = cur.rsplit(".", 1)
            exports = self.module_exports.get(mod_part)
            if exports and attr in exports:
                nxt = exports[attr]
                if nxt != cur:
                    cur = nxt
                    continue
            # Also try prefix matching when a submodule was imported as an alias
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

    def _resolve_expr_symbol(
        self,
        expr: ast.AST,
        scope: dict[str, str],
        mod_name: str,
        *,
        owner_class: str | None,
    ) -> str | None:
        # Static `getattr(obj, "literal")`
        if (
            isinstance(expr, ast.Call)
            and isinstance(expr.func, ast.Name)
            and expr.func.id == "getattr"
            and len(expr.args) >= 2
            and isinstance(expr.args[1], ast.Constant)
            and isinstance(expr.args[1].value, str)
        ):
            base = self._resolve_expr_symbol(
                expr.args[0], scope, mod_name, owner_class=owner_class
            )
            if base:
                return self._canonicalize(f"{base}.{expr.args[1].value}")
            return None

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
            return self._canonicalize(f"{owner_class}.{'.'.join(tail)}")
        if head in scope:
            base = scope[head]
            raw = f"{base}.{'.'.join(tail)}" if tail else base
            return self._canonicalize(raw)
        if not tail and f"{mod_name}.{head}" in self.module_exports.get(mod_name, {}).values():
            return self._canonicalize(f"{mod_name}.{head}")
        raw = ".".join(parts)
        return self._canonicalize(raw)

    def _analyze_function(
        self,
        fn_node: ast.FunctionDef | ast.AsyncFunctionDef,
        *,
        qualname: str,
        mod_name: str,
        is_pkg: bool,
        owner_class: str | None,
        doc_ids: set[int],
    ) -> FunctionInfo:
        scope = dict(self.module_exports.get(mod_name, {}))
        consts = dict(self.module_consts.get(mod_name, {}))
        calls: set[str] = set()
        sql_writes: set[tuple[str, str]] = set()
        card_state_mutations: set[str] = set()
        forbidden_primitives: set[str] = set()
        request_raw_reads: set[str] = set()

        # Identify parameters typed as `Request` (to catch `req.body()` / `req.json()`).
        request_param_names: set[str] = set()
        all_args = (
            list(fn_node.args.posonlyargs)
            + list(fn_node.args.args)
            + list(fn_node.args.kwonlyargs)
        )
        for arg in all_args:
            if arg.annotation is not None:
                ann_parts = _dotted_name(arg.annotation)
                if ann_parts and ann_parts[-1] == "Request":
                    request_param_names.add(arg.arg)

        # Check non-framework decorators on `fn_node`.
        for dec in fn_node.decorator_list:
            dec_expr = dec.func if isinstance(dec, ast.Call) else dec
            if (
                isinstance(dec_expr, ast.Attribute)
                and dec_expr.attr in _FRAMEWORK_DECORATOR_ATTRS
            ):
                continue
            if (
                isinstance(dec_expr, ast.Name)
                and dec_expr.id in _FRAMEWORK_DECORATOR_NAMES
            ):
                continue
            sym = self._resolve_expr_symbol(
                dec_expr, scope, mod_name, owner_class=owner_class
            )
            if sym:
                calls.add(sym)

        # First pass inside function: collect local imports, nested defs, local aliases,
        # and local SQL string constants (conservative flow-insensitive over-approximation).
        for sub in ast.walk(fn_node):
            if sub is fn_node:
                continue
            if isinstance(sub, ast.Import):
                for alias in sub.names:
                    asname = alias.asname or alias.name.split(".")[0]
                    target = alias.name if alias.asname else alias.name.split(".")[0]
                    scope[asname] = target
            elif isinstance(sub, ast.ImportFrom):
                base = _resolve_import_from(mod_name, is_pkg, sub.module, sub.level)
                for alias in sub.names:
                    if alias.name == "*":
                        for sym_name, sym_target in self.module_exports.get(base, {}).items():
                            if not sym_name.startswith("_"):
                                scope[sym_name] = sym_target
                        continue
                    asname = alias.asname or alias.name
                    scope[asname] = f"{base}.{alias.name}" if base else alias.name
            elif isinstance(sub, ast.Assign) and len(sub.targets) == 1:
                tgt = sub.targets[0]
                if isinstance(tgt, ast.Name):
                    # Track aliases like `req = request`
                    if isinstance(sub.value, ast.Name) and sub.value.id in request_param_names:
                        request_param_names.add(tgt.id)
                    val_str = _eval_str_expr(sub.value, consts, doc_ids)
                    if val_str is not None:
                        consts[tgt.id] = val_str
                    else:
                        # Track `obj = SomeClass(...)` -> map `obj` to `SomeClass`
                        if isinstance(sub.value, ast.Call):
                            rhs = self._resolve_expr_symbol(
                                sub.value.func, scope, mod_name, owner_class=owner_class
                            )
                            if rhs and rhs != "getattr":
                                # Handle `fn = getattr(mod, "sink")` vs `obj = Cls()`
                                if (
                                    isinstance(sub.value.func, ast.Name)
                                    and sub.value.func.id == "getattr"
                                ):
                                    ga = self._resolve_expr_symbol(
                                        sub.value, scope, mod_name, owner_class=owner_class
                                    )
                                    if ga:
                                        scope[tgt.id] = ga
                                else:
                                    scope[tgt.id] = rhs
                        else:
                            rhs = self._resolve_expr_symbol(
                                sub.value, scope, mod_name, owner_class=owner_class
                            )
                            if rhs:
                                scope[tgt.id] = rhs

        # Second pass: collect calls, indirect invocations, SQL writes, forbidden primitives,
        # and Request raw body/json reads across the function and all nested defs/lambdas.
        for sub in ast.walk(fn_node):
            if sub is fn_node:
                continue

            # SQL write extraction from string constants, BinOp(Add), JoinedStr,
            # and module-level / local SQL variables passed into `.execute(...)`.
            if isinstance(sub, (ast.Constant, ast.BinOp, ast.JoinedStr)):
                if isinstance(sub, ast.Constant) and not isinstance(sub.value, str):
                    pass
                else:
                    rendered = _eval_str_expr(sub, consts, doc_ids)
                    if rendered:
                        _extract_sql_from_string(rendered, sql_writes, card_state_mutations)

            # Reflective `sys.modules` access inside a route-reachable function
            if (
                isinstance(sub, ast.Attribute)
                and sub.attr == "modules"
                and self._resolve_expr_symbol(
                    sub.value, scope, mod_name, owner_class=owner_class
                )
                == "sys"
            ):
                forbidden_primitives.add("sys.modules")

            if not isinstance(sub, ast.Call):
                continue

            # Check `.execute(sql_expr, ...)` explicitly for variable/constant refs
            if (
                isinstance(sub.func, ast.Attribute)
                and sub.func.attr in ("execute", "executemany")
                and sub.args
            ):
                rendered = _eval_str_expr(sub.args[0], consts, doc_ids)
                if rendered:
                    _extract_sql_from_string(rendered, sql_writes, card_state_mutations)

            # Check `req.body()` / `req.json()` / `req.form()` / `req.stream()`
            if (
                isinstance(sub.func, ast.Attribute)
                and sub.func.attr in ("body", "json", "form", "stream")
                and isinstance(sub.func.value, ast.Name)
                and sub.func.value.id in request_param_names
            ):
                request_raw_reads.add(f"{sub.func.value.id}.{sub.func.attr}()")

            # Check `getattr(obj, attr)` — static string resolves, non-string flags!
            if isinstance(sub.func, ast.Name) and sub.func.id == "getattr":
                if len(sub.args) >= 2:
                    if isinstance(sub.args[1], ast.Constant) and isinstance(
                        sub.args[1].value, str
                    ):
                        resolved_ga = self._resolve_expr_symbol(
                            sub, scope, mod_name, owner_class=owner_class
                        )
                        if resolved_ga:
                            calls.add(resolved_ga)
                    else:
                        forbidden_primitives.add("dynamic_getattr")
                continue

            # Direct forbidden builtin calls
            if isinstance(sub.func, ast.Name) and sub.func.id in FORBIDDEN_CALL_NAMES:
                forbidden_primitives.add(sub.func.id)

            # Resolve callee symbol
            callee = self._resolve_expr_symbol(
                sub.func, scope, mod_name, owner_class=owner_class
            )
            if callee:
                calls.add(callee)
                if callee in FORBIDDEN_QUALIFIED_CALLS or callee in FORBIDDEN_CALL_NAMES:
                    forbidden_primitives.add(callee)

            # Indirect dispatch: `add_task(fn)`, `run_in_threadpool(fn)`, `partial(fn)`, etc.
            callee_tail = None
            if isinstance(sub.func, ast.Name):
                callee_tail = sub.func.id
            elif isinstance(sub.func, ast.Attribute):
                callee_tail = sub.func.attr

            if callee_tail in _INDIRECT_FIRST_ARG_CALLS and sub.args:
                target = self._resolve_expr_symbol(
                    sub.args[0], scope, mod_name, owner_class=owner_class
                )
                if target:
                    calls.add(target)
            if callee_tail in _INDIRECT_SECOND_ARG_CALLS and len(sub.args) >= 2:
                target = self._resolve_expr_symbol(
                    sub.args[1], scope, mod_name, owner_class=owner_class
                )
                if target:
                    calls.add(target)
            if callee_tail in _INDIRECT_TARGET_KWARG_CALLS:
                for kw in sub.keywords:
                    if kw.arg == "target":
                        target = self._resolve_expr_symbol(
                            kw.value, scope, mod_name, owner_class=owner_class
                        )
                        if target:
                            calls.add(target)

            # Higher-order callback safety net: if ANY argument or keyword value
            # references a known action sink or LLM sink symbol, record the edge.
            for arg_expr in [*sub.args, *(kw.value for kw in sub.keywords)]:
                ref_sym = self._resolve_expr_symbol(
                    arg_expr, scope, mod_name, owner_class=owner_class
                )
                if ref_sym and (
                    ref_sym in ACTION_FUNCTION_SINKS
                    or ref_sym in MODEL_OR_UNDERSTAND_SINKS
                ):
                    calls.add(ref_sym)

        return FunctionInfo(
            qualname=qualname,
            module=mod_name,
            lineno=fn_node.lineno,
            calls=calls,
            sql_writes=sql_writes,
            card_state_mutations=card_state_mutations,
            forbidden_primitives=forbidden_primitives,
            request_raw_reads=request_raw_reads,
            node=fn_node,
        )

    def trace_from(
        self,
        entry_qualnames: list[str],
    ) -> tuple[list[ReachHit], list[ReachHit], list[ReachHit], set[str]]:
        """BFS over the call graph from `entry_qualnames`.

        Returns `(action_hits, model_hits, forbidden_hits, visited_functions)`.
        """
        action_hits: list[ReachHit] = []
        model_hits: list[ReachHit] = []
        forbidden_hits: list[ReachHit] = []
        seen_action: set[str] = set()
        seen_model: set[str] = set()
        seen_forbidden: set[str] = set()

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
                elif (verb, table) in ACTION_SQL_SINKS:
                    sink_label = f"sql:{verb}:{table}"
                    if sink_label not in seen_action:
                        seen_action.add(sink_label)
                        action_hits.append(
                            ReachHit(
                                sink=sink_label,
                                category=ACTION_SQL_SINKS[(verb, table)],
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

            for nxt in sorted(info.calls):
                if nxt not in visited:
                    visited.add(nxt)
                    queue.append((nxt, chain + (nxt,)))

        return action_hits, model_hits, forbidden_hits, visited


# ── Typed-Boundary Schema Validators (Invariants B & D) ──────────────────────
def _audit_annotation_strict(
    ann: Any,
    trail: str,
    *,
    require_base_model: bool = False,
    seen_models: set[type] | None = None,
) -> list[str]:
    """Audit a FastAPI parameter annotation recursively for strict typed-layer hygiene."""
    errors: list[str] = []
    if seen_models is None:
        seen_models = set()

    if (
        ann is Any
        or ann is dict
        or ann is object
        or ann is inspect.Parameter.empty
        or isinstance(ann, (str, typing.ForwardRef))
    ):
        errors.append(f"{trail}: untyped/permissive or unresolved annotation {ann!r}")
        return errors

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
            args[0], trail, require_base_model=require_base_model, seen_models=seen_models
        )

    if isinstance(ann, type) and issubclass(ann, BaseModel):
        if ann in seen_models:
            return errors
        seen_models.add(ann)
        if ann.model_config.get("extra") != "forbid":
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
                    seen_models=seen_models,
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
            errors.extend(
                _audit_annotation_strict(
                    a, trail, require_base_model=False, seen_models=seen_models
                )
            )
        return errors

    if require_base_model:
        errors.append(f"{trail}: action body must be a Pydantic BaseModel, got {ann!r}")
    return errors


def audit_action_route_boundary(
    route: ResolvedRoute,
    surface: str,
    graph: SpineCallGraph,
) -> list[str]:
    """Check Invariants B & D for a route that transitively reaches an action sink."""
    violations: list[str] = []

    if surface not in ("operator_typed_action", "member_surface"):
        violations.append(
            f"{route.key}: action-reaching route is classified as {surface!r}, "
            "not an authorized acting surface"
        )
        return violations

    dep = route.dependant
    if dep is None:
        violations.append(
            f"{route.key}: action-reaching route has no FastAPI Dependant "
            f"(route_type={route.route_type})"
        )
        return violations

    if surface == "operator_typed_action":
        if not has_operator_dependency(dep):
            violations.append(
                f"{route.key}: operator action route is missing Depends(require_operator)"
            )
    elif surface == "member_surface":
        # Capability-token member surface: must carry a typed UUID path token,
        # zero body parameters, and zero raw Request parameter.
        path_params = {p.name: p.field_info.annotation for p in dep.path_params}
        if not path_params or not any(
            getattr(ann, "__name__", None) == "UUID" for ann in path_params.values()
        ):
            violations.append(
                f"{route.key}: member action surface lacks a typed UUID capability token"
            )
        if dep.body_params or dep.request_param_name is not None:
            violations.append(
                f"{route.key}: member action surface must not accept a raw body or Request"
            )

    # Audit every body, path, and query parameter on the live Dependant.
    for param in dep.body_params:
        violations.extend(
            _audit_annotation_strict(
                param.field_info.annotation,
                f"{route.key} body:{param.name}",
                require_base_model=True,
            )
        )
    for group_name in ("path_params", "query_params"):
        for param in getattr(dep, group_name):
            violations.extend(
                _audit_annotation_strict(
                    param.field_info.annotation,
                    f"{route.key} {group_name}:{param.name}",
                    require_base_model=False,
                )
            )

    # Raw Request access check.
    fn_info = graph.functions.get(route.endpoint_qualname or "")
    has_raw_req = dep.request_param_name is not None or bool(
        fn_info and fn_info.request_raw_reads
    )
    if has_raw_req:
        if route.key in GOVERNED_HANDOFF_STRICT_BODY_ROUTES:
            target_fn, validator_fn = GOVERNED_HANDOFF_STRICT_BODY_ROUTES[route.key]
            if fn_info is None:
                violations.append(f"{route.key}: handler AST missing for strict-body audit")
            else:
                if "packages.spine.triage.handoff.parse_body" not in fn_info.calls:
                    violations.append(
                        f"{route.key}: governed handoff route must parse raw bytes via "
                        "packages.spine.triage.handoff.parse_body"
                    )
                if any(r.endswith(".json()") or r.endswith(".form()") for r in fn_info.request_raw_reads):
                    violations.append(
                        f"{route.key}: governed handoff route must not call .json()/.form()"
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
                f"{route.key}: action-reaching route accepts raw Request "
                f"(param={dep.request_param_name!r}, reads={sorted(fn_info.request_raw_reads) if fn_info else []}) "
                "instead of a validated Pydantic BaseModel"
            )

    return violations


def analyze_app(
    target_app: FastAPI,
    graph: SpineCallGraph,
    classification: dict[str, str],
    *,
    optional_routes: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Run the full route census and reachability audit over `target_app`."""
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
        for dep_qn, _dep_fn in dependant_callables(r.dependant):
            entries.append(dep_qn)

        action_hits, model_hits, forbidden_hits, _visited = graph.trace_from(entries)

        if model_hits:
            for hit in model_hits:
                model_violations.append(
                    f"{r.key} ({surface}) reaches model/LLM sink {hit.sink} "
                    f"[{hit.category}] via {' -> '.join(hit.chain)}"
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
            f"route endpoints missing from AST call graph: {self.report['unindexed_endpoints']}",
        )

    def test_invariant_a_outside_and_non_action_routes_reach_zero_action_sinks(self) -> None:
        self.assertEqual(
            self.report["outside_action_violations"],
            [],
            "non-action or outside raw-content route reached an action sink:\n"
            + "\n".join(self.report["outside_action_violations"]),
        )
        self.assertEqual(
            self.report["forbidden_violations"],
            [],
            "route reached forbidden dynamic/shell primitive:\n"
            + "\n".join(self.report["forbidden_violations"]),
        )

    def test_invariant_b_and_d_every_action_reaching_route_enforces_auth_and_typed_layer(self) -> None:
        self.assertEqual(
            self.report["boundary_violations"],
            [],
            "action-reaching route violated auth or typed-layer boundary:\n"
            + "\n".join(self.report["boundary_violations"]),
        )
        # Positive completeness: every declared action route must actually reach
        # an action sink so our sink catalog cannot drift blind.
        self.assertEqual(
            self.report["silent_action_surface_routes"],
            [],
            "declared action route reached no cataloged action sink (update sink catalog): "
            f"{self.report['silent_action_surface_routes']}",
        )
        expected_action_routes = sorted(
            k
            for k, surface in ROUTE_SURFACE_CLASSIFICATION.items()
            if surface in ("operator_typed_action", "member_surface")
        )
        self.assertEqual(self.report["action_reaching_routes"], expected_action_routes)

    def test_invariant_c_typed_edge_integrity_for_understand_and_routes(self) -> None:
        # 1. Zero HTTP routes may reach raw LLM / understanding execution directly.
        self.assertEqual(
            self.report["model_violations"],
            [],
            "HTTP route reached raw model/LLM or understanding pipeline:\n"
            + "\n".join(self.report["model_violations"]),
        )

        # 2. Every function in `packages/spine/understand/` itself reaches ZERO
        #    action sinks (no U-step has tools or direct action-plane reach).
        understand_entries = sorted(
            qn
            for qn in self.graph.functions
            if qn.startswith("packages.spine.understand.")
        )
        self.assertGreater(len(understand_entries), 0)
        understand_action_violations: list[str] = []
        for qn in understand_entries:
            action_hits, _m, _f, _v = self.graph.trace_from([qn])
            for hit in action_hits:
                # `understand/pipeline.py` legitimately moves `spine.cards.base`
                # `received -> understanding -> triage_review/triaged` (never an
                # outbound/work-order/approval/dispatch action sink).
                if (
                    hit.category == "sql_card_state_mutation"
                    and len(hit.chain) >= 2
                    and hit.chain[-2].startswith("packages.spine.understand.pipeline.")
                ):
                    continue
                understand_action_violations.append(
                    f"{qn} reaches action sink {hit.sink} [{hit.category}] via "
                    f"{' -> '.join(hit.chain)}"
                )
        self.assertEqual(
            understand_action_violations,
            [],
            "packages/spine/understand/ reached an action sink:\n"
            + "\n".join(understand_action_violations),
        )

        # 3. Every U-step contract + Abstained enforces extra='forbid' and frozen=True.
        all_models = [*understand_contracts.CLAIM_TYPES.values(), understand_contracts.Abstained]
        for model_cls in all_models:
            with self.subTest(model=model_cls.__name__):
                self.assertEqual(model_cls.model_config.get("extra"), "forbid")
                self.assertTrue(model_cls.model_config.get("frozen"))

    def test_built_console_mount_stays_classified_and_reaches_zero_action_sinks(self) -> None:
        """When `mount_console` serves `web/dist`, `/assets` and `console_spa` remain closed."""
        with tempfile.TemporaryDirectory() as tmp:
            dist = pathlib.Path(tmp)
            (dist / "assets").mkdir()
            (dist / "index.html").write_text("<!doctype html>", encoding="utf-8")
            mounted_app = FastAPI(openapi_url=None, docs_url=None, redoc_url=None)
            api_app.mount_console(mounted_app, dist)
            routes, unknown = resolve_app_routes(mounted_app)
            self.assertEqual(unknown, [])
            self.assertEqual([r.key for r in routes], ["GET /{spa_path:path}"])
            # `mount_console`'s closure `console_spa` sits inside `packages.spine.api.app.mount_console`
            action_hits, model_hits, forbidden_hits, _v = self.graph.trace_from(
                ["packages.spine.api.app.mount_console"]
            )
            self.assertEqual(action_hits, [])
            self.assertEqual(model_hits, [])
            self.assertEqual(forbidden_hits, [])


# ── Module-Scope Fixture Models for Kill-Table Self-Tests ────────────────────
class _StrictTestBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    reason: str = Field(min_length=1)


class _PermissiveTestBody(BaseModel):
    # Deliberately missing `extra="forbid"` to verify fail-closed detection.
    reason: str = Field(min_length=1)


class _LawfulIntakeTestBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    content_text: str = Field(min_length=1, max_length=2000)


class _LawfulApproveTestBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    reason: str = Field(min_length=1, max_length=2000)


# ── Kill-Table / Mutation Self-Tests ─────────────────────────────────────────
class TypedLayerRouteReachSelfTest(unittest.TestCase):
    """Fail-closed kill-table proving every leg catches a planted violation."""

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
                action_hits, _m, _f, _v = graph.trace_from(
                    ["packages.spine.api._fake_outside.sneaky_outside"]
                )
                self.assertTrue(
                    any(h.sink == f"{mod_path}.{fn_name}" for h in action_hits),
                    f"failed to detect direct call to {mod_path}.{fn_name}",
                )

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
        action_hits, _m, _f, _v = graph.trace_from(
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
        # And transitive SQL inside `record_approval` is traced too.
        self.assertIn("sql:INSERT:spine.approvals", by_sink)
        self.assertIn("sql:UPDATE:spine.notices", by_sink)

    def test_kill_background_tasks_and_depends_hidden_action_and_executors(self) -> None:
        # 1. BackgroundTasks.add_task on an outside route
        bg_src = (
            "from packages.spine.notify.dispatch import claim_for_send\n"
            "def outside_bg(bg):\n"
            "    bg.add_task(claim_for_send, 'x')\n"
        )
        # 2. run_in_threadpool / executor.submit / Thread(target=...) / functools.partial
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
        # 3. FastAPI nested Depends(outer -> hidden_action) wired on a live synthetic app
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

        hits_bg, _, _, _ = graph.trace_from(["packages.spine.api._fake_bg.outside_bg"])
        self.assertTrue(
            any(h.sink == "packages.spine.notify.dispatch.claim_for_send" for h in hits_bg)
        )

        hits_tp, _, _, _ = graph.trace_from(["packages.spine.api._fake_exec.via_threadpool"])
        self.assertTrue(
            any(h.sink == "packages.spine.notify.freeze.set_freeze" for h in hits_tp)
        )

        hits_th, _, _, _ = graph.trace_from(["packages.spine.api._fake_exec.via_thread"])
        self.assertTrue(
            any(h.sink == "packages.spine.paging.sweep_pages" for h in hits_th)
        )

        hits_pt, _, _, _ = graph.trace_from(["packages.spine.api._fake_exec.via_partial"])
        self.assertTrue(
            any(h.sink == "packages.spine.workorder.store.draft_work_order" for h in hits_pt)
        )

        # Live FastAPI nested Depends(outer_dep -> hidden_action) wiring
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
            fake_app,
            graph,
            {"POST /api/public/intake": "outside_raw_ingress"},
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

        hits_lam, _, _, _ = graph.trace_from(["packages.spine.api._fake_ind.via_lambda"])
        self.assertTrue(
            any(h.sink == "packages.spine.notify.compose.record_approval" for h in hits_lam)
        )

        hits_clo, _, _, _ = graph.trace_from(["packages.spine.api._fake_ind.via_closure"])
        self.assertTrue(
            any(h.sink == "packages.spine.notify.freeze.set_freeze" for h in hits_clo)
        )

        hits_cls, _, _, _ = graph.trace_from(["packages.spine.api._fake_ind.via_class_method"])
        self.assertTrue(
            any(h.sink == "packages.spine.notify.compose.record_approval" for h in hits_cls)
        )

        hits_dec, _, _, _ = graph.trace_from(["packages.spine.api._fake_ind.via_decorator"])
        self.assertTrue(
            any(h.sink == "packages.spine.notify.freeze.set_freeze" for h in hits_dec)
        )

        hits_task, _, _, _ = graph.trace_from(["packages.spine.api._fake_ind.via_create_task"])
        self.assertTrue(
            any(h.sink == "packages.spine.notify.dispatch.claim_for_send" for h in hits_task)
        )

        hits_ga, _, _, _ = graph.trace_from(["packages.spine.api._fake_ind.via_static_getattr"])
        self.assertTrue(
            any(h.sink == "packages.spine.notify.compose.record_approval" for h in hits_ga)
        )

        _, _, forb_dyn, _ = graph.trace_from(["packages.spine.api._fake_ind.via_dynamic_getattr"])
        self.assertTrue(any(h.sink == "dynamic_getattr" for h in forb_dyn))

        _, _, forb_eval, _ = graph.trace_from(["packages.spine.api._fake_ind.via_eval"])
        self.assertTrue(any(h.sink == "eval" for h in forb_eval))

        _, _, forb_sub, _ = graph.trace_from(["packages.spine.api._fake_ind.via_subprocess"])
        self.assertTrue(any(h.sink == "subprocess.run" for h in forb_sub))

        _, _, forb_sys, _ = graph.trace_from(["packages.spine.api._fake_ind.via_sys_modules"])
        self.assertTrue(any(h.sink == "sys.modules" for h in forb_sys))

        _, _, forb_glob, _ = graph.trace_from(["packages.spine.api._fake_ind.via_globals"])
        self.assertTrue(any(h.sink == "globals" for h in forb_glob))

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
        # Note: every synthetic SQL statement carries `tenant_id` so the
        # tenancy static census (`_unscoped_statements`) stays cleanly empty.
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

        hits_outbox, _, _, _ = graph.trace_from(["packages.spine.api._fake_sql.direct_outbox_sql"])
        self.assertTrue(any(h.sink == "sql:INSERT:spine.outbox" for h in hits_outbox))

        hits_notice, _, _, _ = graph.trace_from(["packages.spine.api._fake_sql.const_notice_sql"])
        self.assertTrue(any(h.sink == "sql:UPDATE:spine.notices" for h in hits_notice))

        hits_card, _, _, _ = graph.trace_from(["packages.spine.api._fake_sql.card_base_mutation_sql"])
        self.assertTrue(any(h.category == "sql_card_state_mutation" for h in hits_card))

        hits_dyn, _, _, _ = graph.trace_from(["packages.spine.api._fake_sql.dynamic_table_sql"])
        self.assertTrue(any(h.category == "sql_dynamic_write" for h in hits_dyn))

    def test_kill_outside_route_reaching_llm_pipeline_directly(self) -> None:
        src = (
            "from packages.spine.understand.client import stream_call\n"
            "def raw_to_llm(body):\n"
            "    return stream_call(body)\n"
        )
        graph = self.base_graph.with_extra_modules({"packages.spine.api._fake_llm": src})
        _a, model_hits, _f, _v = graph.trace_from(["packages.spine.api._fake_llm.raw_to_llm"])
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


if __name__ == "__main__":
    unittest.main()
