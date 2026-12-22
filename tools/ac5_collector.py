"""Collect a fictional AC-5 run through the public intake and operator queue.

Use the application's in-process ASGI transport. The collector records the
public polling and landing pages, their independent source brackets, and the
committed step from the assigned pipeline pass. A run with persistence or clock
doubles is functional evidence. Approved-host qualification is #577.
"""

from __future__ import annotations

import json
import os
import time
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager, nullcontext
from dataclasses import dataclass, fields, is_dataclass
from functools import partial
from threading import Event, Lock
from typing import Callable, Iterable

from fastapi.testclient import TestClient

from packages.spine.roles import SHIELD_SEATS_CORRELATED
from packages.spine.tenancy import assert_session_tenant
from packages.spine.triage.ratify import _RATIFY_BASES
from packages.spine.understand.client import CallResult, ProviderHTTPError
from packages.spine.understand.contracts import Abstained
from packages.spine.understand.pipeline import BREAKER, ProviderHealth, run_pipeline
from packages.spine.understand.prompts import graph_release_in_force, prompts_for
from packages.spine.understand.provider import _anthropic_refused
from tools.ac5_qualification import (CircuitEvidence, Fixture, Observation, PollPage, Priority, ProviderActivity, Run,
                                     fixtures, provider_condition)

QUEUE = "/api/console/queue"
INTAKE = "/api/reports"
QUEUE_PAGE_CAP = 200
_RETIRE_REASON = "AC-5 fictional rehearsal cleanup."
MODEL = ("fictional-ac5", "v1")
LANES = {"tripwire_lexicon": "tripwire", "lep_low_confidence": "lep", "normal": "ordinary"}
REFUSAL = [
    '{"type":"message_start","message":{"content":[],"usage":{"input_tokens":0}}}',
    '{"type":"message_delta","delta":{"stop_reason":"refusal"},"usage":{"output_tokens":0}}',
    '{"type":"message_stop"}',
]


@dataclass(frozen=True)
class Receipt:
    card_id: str
    report_id: str


def _completed_native_refusal(events):
    """The fictional no-content refusal must be a complete Messages stream."""
    try:
        frames = [json.loads(raw) for raw in events]
    except (ValueError, TypeError):
        return False
    if (not all(isinstance(frame, dict) for frame in frames)
            or [frame.get("type") for frame in frames] != ["message_start", "message_delta", "message_stop"]):
        return False
    message = frames[0].get("message")
    return (isinstance(message, dict) and message.get("content") == []
            and _anthropic_refused(events))


class Fault:
    """Provider seam for one report. No provider transport is configured."""

    def __init__(self, group):
        self.group = group
        self.started = Event()
        self.release = Event()
        self.calls = self.progress = self.returned = self.raised = 0
        self._lock = Lock()
        self.native_refusals = 0
        self.http_status = None

    @property
    def native_refusal(self):
        return self.native_refusals > 0

    def boundary_evidence(self):
        with self._lock:
            return ProviderActivity(self.calls, self.progress, self.returned, self.raised), self.native_refusals, self.http_status

    def __call__(self, step, prompt, on_progress):
        with self._lock:
            self.calls += 1
        self.started.set()

        def progress():
            with self._lock:
                self.progress += 1
            on_progress()

        try:
            result = self._respond(step, prompt, progress)
        except BaseException:
            with self._lock:
                self.raised += 1
            raise
        with self._lock:
            self.returned += 1
        return result

    def _respond(self, step, prompt, on_progress):
        if self.group in {"first_failure", "failed_probe"}:
            # No callback or result until the production pipeline budget
            # resolves the silent request. Release its threads after the pass.
            self.release.wait()
            raise TimeoutError("the fictional provider stayed silent")
        if self.group == "model_refusal":
            refused = _completed_native_refusal(REFUSAL)
            on_progress()
            if refused:
                with self._lock:
                    self.native_refusals += 1
            result = Abstained(cause="refusal") if refused else ""
            return CallResult(result, 0, 0, MODEL[0])
        if self.group == "http_failure":
            with self._lock:
                self.http_status = 503
            raise ProviderHTTPError(f"fictional provider answered HTTP {self.http_status}")
        raise RuntimeError("an attempted provider call crossed the blocked fixture")


class ObservedHealth(ProviderHealth):
    """Use the product circuit and observe each admission decision."""

    def __init__(self, group):
        self.offset = 0.0
        self.decisions = []
        super().__init__(clock=lambda: time.monotonic() + self.offset)
        # Exercise the closed window with healthy history for a first failure.
        # Seed failures separately for the open and elapsed-open cases, then
        # make the cooldown elapse before starting the receipt clock.
        opened = group in {"breaker_blocked", "failed_probe"}
        for _ in range(max(1, BREAKER["window"])):
            super().record(ok=not opened)
        with self._lock:
            self.initial_opened_at = self.opened_at
            self.healthy_start = self.opened_at is None and all(ok for ok, _ in self.outcomes)
            self.records = []
            if group == "failed_probe":
                # Keep a full 1s margin past open_seconds so float64 binade
                # rounding at large monotonic uptimes cannot pin the probe shut.
                self.offset = BREAKER["open_seconds"] + 1.0

    def record(self, ok, latency_ms=None):
        super().record(ok, latency_ms)
        with self._lock:
            self.records.append(ok)

    def admit(self):
        decision = super().admit()
        with self._lock:
            self.decisions.append(decision)
        return decision

    def evidence(self):
        with self._lock:
            admissions = tuple("half_open" if probe else "closed" if allowed else "open"
                               for allowed, probe in self.decisions)
            reopened = ("half_open" in admissions and self.opened_at is not None
                        and self.initial_opened_at is not None and self.opened_at > self.initial_opened_at
                        and not self.probing)
            return CircuitEvidence(admissions, tuple(self.records), self.healthy_start, reopened)


def _unavailable_evidence(receipts):
    return nullcontext(dict)


@dataclass
class SourceReader:
    steps: Callable
    disposition: Callable

    def __call__(self):
        return self.steps()


@contextmanager
def _with_disposition(window, receipt, states, receipts):
    """Read this receipt's independent card base on each side of the same GET."""
    with window(receipts) as read:
        def snapshot():
            steps = read()
            lookup = getattr(read, "disposition", None)
            states.append(lookup(receipt) if lookup is not None else None)
            return steps
        yield snapshot


def _json_object(response):
    if not response.is_success:
        return None
    try:
        body = response.json()
    except ValueError:
        return None
    return body if isinstance(body, dict) else None


def _sample_page(client, receipts, evidence_window):
    # Timestamp the HTTP response before the second source read. The two
    # separate snapshots bound the queue read even if it used another clock.
    with evidence_window(receipts) as read:
        before = read()
        response = client.get(QUEUE)
        at = time.monotonic_ns()
        after = read()
    body = _json_object(response)
    raw_rows = body.get("rows") if body is not None else None
    valid_rows = (
        isinstance(raw_rows, list)
        and all(isinstance(row, dict) and "report_id" in row and "intake_rank" in row for row in raw_rows)
    )
    rows = raw_rows if valid_rows else []
    page = tuple((row["report_id"], row["intake_rank"]) for row in rows) if valid_rows else None
    target = receipts[-1].report_id
    captured = {item.report_id for item in receipts}
    # Store both reads `(before, after)` for each prior receipt on the page so
    # independent chronology always verifies a two-read bracket around the GET.
    prior = {}
    for report_id, _ in page or ():
        if report_id != target and report_id in captured:
            prior[report_id] = (before.get(report_id), after.get(report_id))
    return at, rows, page, (before.get(target), after.get(target)), prior


def _operator_landing(client, receipt, deadline, poll_seconds, evidence_window, receipts, polls):
    while True:
        at, rows, page, evidence, prior = _sample_page(client, receipts, evidence_window)
        current = None
        for row in rows:
            if row["report_id"] == receipt.report_id:
                actionable = row["base"] in _RATIFY_BASES
                current = (row["report_id"], row["card_id"], row["base"], actionable)
                if row["card_id"] == receipt.card_id and actionable:
                    return at, row, page, evidence, prior
        polls.append(PollPage(at, page, evidence, prior, current))
        if time.monotonic() >= deadline:
            return None, {}, (), None, {}
        time.sleep(poll_seconds)


def _exercise(drive, receipt, fault, health):
    try:
        facts = drive(receipt, fault, health)
        # Cleanup wakes blocked fake calls and makes them raise. Read the
        # provider boundary before releasing them, after the pass resolves.
        return facts, *fault.boundary_evidence(), health.evidence()
    finally:
        fault.release.set()


def collect_run(
    client: TestClient,
    run_id: str,
    drive: Callable,
    *,
    roster: Iterable[Fixture] | None = None,
    evidence_window: Callable | None = None,
    observation_seconds: float = 6.0,
    poll_seconds: float = 0.05,
    pace_seconds: float = 0.0,
    after_observation: Callable[[Receipt, dict, dict], None] | None = None,
) -> Run:
    """Capture one run. `drive(receipt, call, health)` returns pipeline facts.

    The monotonic clock starts on submission, before the ASGI intake call.
    Queue polling runs while the pipeline advances, so a later provider
    result cannot become the timestamp for an earlier operator landing.
    """
    observations, priority = [], []
    ordinary_ids = set()
    receipts = []
    if evidence_window is None:
        evidence_window = _unavailable_evidence
    with ThreadPoolExecutor(max_workers=1) as worker:
        for fixture in fixtures() if roster is None else roster:
            fault = Fault(fixture.group)
            health = ObservedHealth(fixture.group)
            arrival = time.monotonic_ns()
            deadline = time.monotonic() + observation_seconds
            response = client.post(INTAKE, json={"content_text": fixture.text})
            data = _json_object(response) or {}
            if (data.get("disposition") != "admitted"
                    or not data.get("card_id") or not data.get("report_id")):
                observations.append(Observation(
                    fixture.key, "", None, arrival, None, fixture.text, None,
                    "unknown", "unobserved", "intake_not_admitted",
                ))
            else:
                receipt = Receipt(data["card_id"], data["report_id"])
                receipts.append(receipt)
                pipeline = worker.submit(_exercise, drive, receipt, fault, health)
                polls = []
                visible, row, landing, bracket, prior = _operator_landing(
                    client, receipt, deadline, poll_seconds, evidence_window, receipts, polls,
                )
                order = tuple(report_id for report_id, _ in landing)
                activity = causes = circuit = native = http = assigned = None
                try:
                    facts, activity, native, http, circuit = pipeline.result()
                except Exception as error:
                    breaker, disposition = "unknown", "unobserved"
                    outcome = f"pipeline_error:{type(error).__name__}"
                else:
                    assigned = facts.get("assigned_evidence")
                    causes = tuple(sorted(facts["causes"]))
                    breaker = circuit.admissions[0] if circuit.admissions else "unknown"
                    disposition = {"closed": "admitted", "half_open": "admitted", "open": "blocked"}.get(breaker, "unobserved")
                    outcome, _ = provider_condition(activity, causes, circuit, native, http)
                lane = LANES.get(row.get("intake_priority"), "unobserved")
                with evidence_window([receipt]) as read:
                    final = read().get(receipt.report_id)
                after_pass = after_evidence = after_prior = after_at = None
                dispositions = []
                if row and fixture.rank_before_floor != fixture.effective_rank:
                    # The independent late sample never moves the first landing time.
                    window = partial(_with_disposition, evidence_window, receipt, dispositions)
                    after_at, _, after_pass, after_evidence, after_prior = _sample_page(client, receipts, window)
                observations.append(Observation(
                    fixture.key, receipt.report_id, row.get("report_id"),
                    arrival, visible, fixture.text, row.get("content_text"),
                    breaker, disposition, outcome, http, lane,
                    order if visible is not None else None,
                    tuple(rank for _, rank in landing) if visible is not None else None,
                    bracket, after_pass, after_evidence, final, time.monotonic_ns(), prior, after_prior,
                    provider_activity=activity, pipeline_causes=causes, circuit=circuit, native_refusals=native,
                    polling_pages=tuple(polls), after_ns=after_at, intake_card_id=receipt.card_id,
                    after_dispositions=tuple(dispositions), assigned_evidence=assigned,
                ))
                if lane == "ordinary":
                    ordinary_ids.add(receipt.report_id)
                elif lane in {"tripwire", "lep"}:
                    ordinary = next((item for item, rank in landing if rank == 3 and item in ordinary_ids), None)
                    if ordinary is not None:
                        priority.append(Priority(lane, receipt.report_id, ordinary, order))
                if after_observation is not None:
                    after_observation(receipt, data, row)
            # The caller selects pacing for its fictional intake budget.
            if pace_seconds:
                time.sleep(pace_seconds)
    return Run(run_id, tuple(observations), tuple(priority))


def _require_fictional_tenant(conn_factory: Callable[[], object], tenant_id: str) -> None:
    """Fail closed unless `tenant_id` is still marked synthetic in Postgres."""
    with conn_factory() as conn, conn.cursor() as cur:
        cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        assert_session_tenant(cur, tenant_id)
        cur.execute("SELECT synthetic FROM spine.tenants WHERE tenant_id = %s", (tenant_id,))
        if cur.fetchone() != (True,):
            raise ValueError("AC-5 collection requires a fictional test tenant")


def _retire_card(
    client: TestClient, receipt: Receipt, intake_data: dict, row: dict, *,
    require_fictional: Callable[[], None],
) -> None:
    """Close an observed AC-5 rehearsal card via public routes so the 200-row queue never saturates."""
    overlay_live = (
        bool(intake_data.get("emergency_redirect"))
        or row.get("overlay") in ("engaged", "contact_attempted")
    )
    if not overlay_live:
        require_fictional()
        closed = client.post(
            f"/api/console/cards/{receipt.card_id}/not-campus",
            json={"reason": _RETIRE_REASON},
        )
        if closed.is_success:
            return
        if closed.status_code != 409 or "overlay" not in closed.text.lower():
            raise RuntimeError(
                f"AC-5 cleanup not-campus failed for {receipt.card_id}: "
                f"HTTP {closed.status_code} {closed.text}"
            )
    render_token = intake_data.get("render_token")
    if not render_token:
        raise RuntimeError(
            f"AC-5 cleanup cannot seal deflection for {receipt.report_id}: missing render_token"
        )
    require_fictional()
    sealed = client.post(
        f"/api/reports/{receipt.report_id}/deflection-rendered",
        json={"render_token": render_token},
    )
    if not sealed.is_success:
        raise RuntimeError(
            f"AC-5 cleanup deflection-rendered failed for {receipt.report_id}: "
            f"HTTP {sealed.status_code} {sealed.text}"
        )
    require_fictional()
    handoff = client.post(
        f"/api/console/cards/{receipt.card_id}/handoff-confirmed",
        json={"reason": _RETIRE_REASON},
    )
    if not handoff.is_success:
        raise RuntimeError(
            f"AC-5 cleanup handoff-confirmed failed for {receipt.card_id}: "
            f"HTTP {handoff.status_code} {handoff.text}"
        )
    require_fictional()
    closed = client.post(
        f"/api/console/cards/{receipt.card_id}/not-campus",
        json={"reason": _RETIRE_REASON},
    )
    if not closed.is_success:
        raise RuntimeError(
            f"AC-5 cleanup not-campus failed for {receipt.card_id}: "
            f"HTTP {closed.status_code} {closed.text}"
        )


# Exclude staging rows dead-lettered into `spine.staging_quarantine`. Guard the
# UUID cast with the canonical regex (matching `packages/spine/triage/ratify.py`)
# so malformed non-UUID `staging_row->>'staging_id'` strings or non-object JSONB
# rows never raise a PostgreSQL cast error while non-canonical UUID forms
# (uppercase, 32-hex, braced) still match.
def _not_quarantined(alias: str) -> str:
    return (
        "NOT EXISTS (\n"
        "    SELECT 1 FROM spine.staging_quarantine q\n"
        f"    WHERE q.tenant_id = {alias}.tenant_id\n"
        "      AND (\n"
        f"          q.staging_row->>'staging_id' = {alias}.staging_id::text\n"
        "          OR (\n"
        "              CASE WHEN q.staging_row->>'staging_id' ~*\n"
        r"              '\A([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"
        r"|[0-9a-f]{32}"
        r"|\{[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\}"
        r"|\{[0-9a-f]{32}\})\Z'" "\n"
        "              THEN (q.staging_row->>'staging_id')::uuid END\n"
        f"          ) = {alias}.staging_id\n"
        "      )\n"
        ")"
    )


# Bind the assigned pass's committed event to the exact staging_id read by
# `_COMMITTED_SOURCE`: `understand.abstained` for a native refusal, and the
# matching `understand.pipeline_degraded` row staged by that pass for an outage.
_ASSIGNED_STEP = f"""
SELECT CASE a.output->>'cause' WHEN 'refusal' THEN 'native_refusal' ELSE 'outage' END,
       CASE a.output->>'cause' WHEN 'refusal' THEN s.staging_id::text ELSE d.staging_id::text END
FROM spine.ai_runs a
JOIN spine.event_staging s ON (s.tenant_id, s.card_id) = (a.tenant_id, a.card_id)
LEFT JOIN LATERAL (
    SELECT deg.staging_id
    FROM spine.event_staging deg
    WHERE (deg.tenant_id, deg.card_id) = (a.tenant_id, a.card_id)
      AND deg.staging_seq > s.staging_seq
      AND deg.literal = 'understand.pipeline_degraded'
      AND deg.payload->'_actor'->>'type' = 'system_job'
      AND deg.payload->'_actor'->>'ref' = 'understand.pipeline'
      AND deg.payload->'cause' ? (a.output->>'cause')
      AND (deg.payload->'cause' ? 'breaker_open'
           OR (deg.payload->'cause' ?| ARRAY['transport_error','first_progress','hard_timeout',
                                             'not_dispatched','card_deadline']
               AND (deg.payload->>'gated_at_u1' = 'true'
                    OR jsonb_array_length(deg.payload->'steps_degraded') >= 4)))
      AND {_not_quarantined("deg")}
    ORDER BY deg.staging_seq ASC
    LIMIT 1
) d ON a.output->>'cause' <> 'refusal'
WHERE a.tenant_id = %s AND a.card_id = %s AND a.run_id = %s AND a.step = 'u1'
  AND a.input_refs @> jsonb_build_array('report:' || %s::text)
  AND a.output->>'cause' IN ('refusal', 'breaker_open', 'first_progress', 'hard_timeout', 'transport_error',
                             'not_dispatched', 'card_deadline')
  AND s.literal = 'understand.abstained' AND s.payload->>'step' = a.step
  AND s.payload->>'cause' = a.output->>'cause'
  AND s.payload->>'ai_run_id' = a.run_id::text
  AND s.payload->'_actor'->>'type' = 'ai_run' AND s.payload->'_actor'->>'ref' = a.run_id::text
  AND {_not_quarantined("s")}
  AND (a.output->>'cause' = 'refusal' OR d.staging_id IS NOT NULL)
ORDER BY s.staging_seq ASC
LIMIT 1
"""

# Read committed base records independently of the public console projection.
# A trusted step and its ai_run are written together. For an outage the final
# gated/spread degradation is the event which makes the LEP floor applicable.
_COMMITTED_SOURCE = f"""
SELECT DISTINCT ON (r.report_id) r.report_id::text,
       CASE s.literal WHEN 'understand.abstained' THEN 'native_refusal' ELSE 'outage' END,
       s.staging_id::text
FROM spine.reports r
JOIN spine.event_staging s ON (s.tenant_id, s.card_id) = (r.tenant_id, r.card_id)
WHERE r.tenant_id = %s AND r.card_id = ANY(%s::uuid[]) AND r.report_id = ANY(%s::uuid[]) AND (
    (s.literal = 'understand.abstained' AND s.payload->>'cause' = 'refusal'
     AND s.payload->'_actor'->>'type' = 'ai_run'
     AND s.payload->'_actor'->>'ref' = s.payload->>'ai_run_id'
     AND EXISTS (SELECT 1 FROM spine.ai_runs a
                 WHERE (a.tenant_id, a.card_id) = (r.tenant_id, r.card_id)
                   AND a.run_id::text = s.payload->>'ai_run_id'
                   AND a.step = s.payload->>'step' AND a.output->>'cause' = 'refusal'
                   AND a.input_refs @> jsonb_build_array('report:' || r.report_id::text)))
    OR (s.literal = 'understand.pipeline_degraded'
        AND s.payload->'_actor'->>'type' = 'system_job'
        AND s.payload->'_actor'->>'ref' = 'understand.pipeline'
        AND (s.payload->'cause' ? 'breaker_open'
             OR (s.payload->'cause' ?| ARRAY['transport_error','first_progress','hard_timeout',
                                            'not_dispatched','card_deadline']
                 AND (s.payload->>'gated_at_u1' = 'true'
                      OR jsonb_array_length(s.payload->'steps_degraded') >= 4)))))
  AND {_not_quarantined("s")}
ORDER BY r.report_id, (s.literal = 'understand.abstained') DESC, s.staging_seq ASC, s.staging_id
"""


# Select an active operational seat on the fictional tenant, excluding
# Ruling 140 shield seats (`shield_officer`, `shield_backup`) which are
# refused HTTP 403 `shield_seat` on operational console routes.
_OPERATIONAL_SEAT = (
    "SELECT o.operator_id::text FROM spine.operators o "
    "WHERE o.tenant_id = %s AND o.active "
    "AND o.handle NOT IN (" + SHIELD_SEATS_CORRELATED + ") "
    "ORDER BY o.operator_id LIMIT 1"
)


def collect_database_run(
    run_id: str, *, taxonomy_release: str, pace_seconds: float,
    roster: Iterable[Fixture] | None = None,
) -> Run:
    """Run the normal understanding pass and ASGI endpoints on a fictional DB.

    This uses an isolated circuit per case to realize the prescribed breaker
    state. It does not choose the host, start external services, or certify
    qualification. The driver calls no paid or network provider.
    """
    from packages.spine.api.app import _conn, app
    from packages.spine.api.session import SESSION_COOKIE, mint_token

    tenant_id = os.environ["SPINE_TENANT_ID"]
    with _conn() as conn, conn.cursor() as cur:
        cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        assert_session_tenant(cur, tenant_id)
        cur.execute("SELECT synthetic FROM spine.tenants WHERE tenant_id = %s", (tenant_id,))
        if cur.fetchone() != (True,):
            raise ValueError("AC-5 collection requires a fictional test tenant")
        cur.execute(_OPERATIONAL_SEAT, (tenant_id,))
        seat = cur.fetchone()
        if seat is None:
            raise ValueError(
                "AC-5 collection requires an existing active non-shield operator seat "
                "on the fictional test tenant"
            )
        operator_id = seat[0]

    def drive(receipt, call, health):
        with _conn() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
                assert_session_tenant(cur, tenant_id)
            graph = graph_release_in_force(conn)
            prompt = partial(prompts_for, conn, receipt.card_id,
                             taxonomy_release=taxonomy_release, graph_release=graph)
            facts = run_pipeline(
                conn, tenant_id=tenant_id, card_id=receipt.card_id, call=call,
                prompts=prompt, input_refs=[f"report:{receipt.report_id}"],
                model_for=lambda step: MODEL, taxonomy_release=taxonomy_release,
                graph_release=graph, health=health,
            )

            # The returned U1 run belongs to this invocation even if another
            # pass has already changed the receipt's effective queue rank.
            # Bind its committed abstention to the same tenant, card and report.
            with conn.cursor() as cur:
                cur.execute(_ASSIGNED_STEP, (tenant_id, receipt.card_id, facts["runs"]["u1"], receipt.report_id))
                assigned = cur.fetchone()
            return {**facts, "assigned_evidence": assigned}

    @contextmanager
    def evidence_window(receipts):
        with _conn() as conn, conn.cursor() as cur:
            # _conn uses autocommit, so either side sees a fresh committed snapshot.
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            assert_session_tenant(cur, tenant_id)

            cards = [r.card_id for r in receipts]
            reports = [r.report_id for r in receipts]

            def read():
                cur.execute(_COMMITTED_SOURCE, (tenant_id, cards, reports))
                observed = dict.fromkeys(reports, ("pending", None))
                observed.update((key, (kind, event)) for key, kind, event in cur.fetchall())
                return observed

            def disposition(receipt):
                # A card can reopen. Its PostgreSQL row version distinguishes
                # two observations of the same named base across a revision.
                cur.execute("SELECT r.report_id::text, c.card_id::text, c.base, c.xmin::text FROM spine.reports r "
                            "JOIN spine.cards c ON (c.tenant_id, c.card_id) = (r.tenant_id, r.card_id) "
                            "WHERE r.tenant_id = %s AND r.report_id = %s AND c.card_id = %s",
                            (tenant_id, receipt.report_id, receipt.card_id))
                return cur.fetchone()

            yield SourceReader(read, disposition)

    with TestClient(app, raise_server_exceptions=False,
                    cookies={SESSION_COOKIE: mint_token(operator_id, tenant_id)}) as client:
        initial = client.get(QUEUE)
        if not initial.is_success:
            raise ValueError(
                f"AC-5 collection could not read operator queue (HTTP {initial.status_code})"
            )
        body = _json_object(initial)
        if body is None:
            raise ValueError(
                f"AC-5 collection could not parse operator queue JSON (HTTP {initial.status_code})"
            )
        open_total = body.get("total", len(body.get("rows", ())))
        if type(open_total) is not int or open_total < 0:
            raise ValueError(f"AC-5 collection refused: invalid queue total {open_total!r}")
        backlog = body.get("backlog")
        if backlog is None:
            waiting = 0
        elif isinstance(backlog, dict):
            waiting = backlog.get("waiting", 0)
            if type(waiting) is not int or waiting < 0:
                raise ValueError(f"AC-5 collection refused: invalid backlog waiting count {waiting!r}")
        else:
            raise ValueError(f"AC-5 collection refused: invalid backlog payload {backlog!r}")
        if open_total + waiting >= QUEUE_PAGE_CAP:
            raise ValueError(
                f"AC-5 collection refused: fictional queue already holds {open_total} open cards "
                f"and {waiting} waiting backlog reports (queue page cap is {QUEUE_PAGE_CAP})"
            )
        require_fictional = partial(_require_fictional_tenant, _conn, tenant_id)
        unretired = deque()

        def retire_if_needed(receipt, intake_data, row):
            unretired.append((receipt, intake_data, row))
            while open_total + waiting + len(unretired) >= QUEUE_PAGE_CAP:
                old_receipt, old_intake, old_row = unretired[0]
                _retire_card(client, old_receipt, old_intake, old_row,
                             require_fictional=require_fictional)
                unretired.popleft()

        succeeded = False
        try:
            run = collect_run(
                client, run_id, drive, roster=roster, pace_seconds=pace_seconds,
                evidence_window=evidence_window,
                after_observation=retire_if_needed,
            )
            succeeded = True
            return run
        finally:
            first_error = None
            failed = deque()
            while unretired:
                entry = unretired[0]
                old_receipt, old_intake, old_row = entry
                try:
                    _retire_card(client, old_receipt, old_intake, old_row,
                                 require_fictional=require_fictional)
                except ValueError:
                    # Wall-1 fail-closed refusal: stop immediately without retiring further cards.
                    if succeeded:
                        raise
                    break
                except Exception as exc:
                    unretired.popleft()
                    failed.append(entry)
                    if first_error is None:
                        first_error = exc
                    continue
                unretired.popleft()
            if failed:
                unretired.extendleft(reversed(failed))
            if succeeded and first_error is not None:
                raise first_error


def _shallow_dataclass(value):
    if is_dataclass(value) and not isinstance(value, type):
        if hasattr(value, "__dict__"):
            return value.__dict__
        return {item.name: getattr(value, item.name) for item in fields(value)}
    raise TypeError(f"Object of type {type(value).__name__} is not JSON serializable")


def write_transcript(path, runs):
    """Write the existing #461 transcript format, including incomplete rows."""
    path.write_text(
        json.dumps({"runs": list(runs)}, default=_shallow_dataclass, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )
