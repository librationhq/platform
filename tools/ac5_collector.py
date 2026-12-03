"""Collect a fictional AC-5 run through the public intake and operator queue.

Use the application's in-process ASGI transport. The collector records the
first actionable queue page seen for each submitted report and retains the
outcome from the pipeline and the breaker. A run with persistence or clock
doubles is functional evidence. Approved-host qualification is #577.
"""

from __future__ import annotations

import json
import os
import time
from collections.abc import Callable, Iterable, Mapping, Set as AbstractSet
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, fields, is_dataclass
from functools import partial
from threading import Event, Lock

from fastapi.testclient import TestClient

from packages.spine.tenancy import assert_session_tenant
from packages.spine.triage.ratify import _RATIFY_BASES
from packages.spine.understand.client import CallResult, ProviderHTTPError
from packages.spine.understand.contracts import Abstained
from packages.spine.understand.pipeline import BREAKER, ProviderHealth, run_pipeline
from packages.spine.understand.prompts import graph_release_in_force, prompts_for
from packages.spine.understand.provider import _anthropic_refused
from tools.ac5_qualification import (CircuitEvidence, Fixture, Observation, ProviderActivity, Run,
                                     fixtures, provider_condition)

QUEUE = "/api/console/queue"
INTAKE = "/api/reports"
QUEUE_PAGE_CAP = 200
_RETIRE_REASON = "AC-5 fictional rehearsal cleanup."
MODEL = ("fictional-ac5", "v1")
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
    if (
        isinstance(events, (str, bytes, bytearray, memoryview, Mapping, AbstractSet))
        or not isinstance(events, Iterable)
    ):
        return False
    raw_events = tuple(events)
    try:
        frames = [json.loads(raw) for raw in raw_events]
    except (ValueError, TypeError):
        return False
    if (not all(isinstance(frame, dict) for frame in frames)
            or [frame.get("type") for frame in frames] != ["message_start", "message_delta", "message_stop"]):
        return False
    message = frames[0].get("message")
    return (isinstance(message, dict) and message.get("content") == []
            and _anthropic_refused(raw_events))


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


def _operator_landing(client, receipt, deadline, poll_seconds):
    while True:
        response = client.get(QUEUE)
        at = time.monotonic_ns()
        rows = response.json()["rows"] if response.is_success else []
        for row in rows:
            if (row["card_id"] == receipt.card_id
                    and row["report_id"] == receipt.report_id
                    and row["base"] in _RATIFY_BASES):
                return at, row
        if time.monotonic() >= deadline:
            return None, {}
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
    observations = []
    with ThreadPoolExecutor(max_workers=1) as worker:
        for fixture in fixtures() if roster is None else roster:
            fault = Fault(fixture.group)
            health = ObservedHealth(fixture.group)
            arrival = time.monotonic_ns()
            deadline = time.monotonic() + observation_seconds
            response = client.post(INTAKE, json={"content_text": fixture.text})
            data = response.json() if response.is_success else {}
            if (data.get("disposition") != "admitted"
                    or not data.get("card_id") or not data.get("report_id")):
                observations.append(Observation(
                    fixture.key, "", None, arrival, None, fixture.text, None,
                    "unknown", "unobserved", "intake_not_admitted",
                ))
            else:
                receipt = Receipt(data["card_id"], data["report_id"])
                pipeline = worker.submit(_exercise, drive, receipt, fault, health)
                visible, row = _operator_landing(client, receipt, deadline, poll_seconds)
                activity = causes = circuit = native = http = None
                try:
                    facts, activity, native, http, circuit = pipeline.result()
                except Exception as error:
                    breaker, disposition = "unknown", "unobserved"
                    outcome = f"pipeline_error:{type(error).__name__}"
                else:
                    causes = tuple(sorted(facts["causes"]))
                    breaker = circuit.admissions[0] if circuit.admissions else "unknown"
                    disposition = {"closed": "admitted", "half_open": "admitted", "open": "blocked"}.get(breaker, "unobserved")
                    outcome, _ = provider_condition(activity, causes, circuit, native, http)
                observations.append(Observation(
                    fixture.key, receipt.report_id, row.get("report_id"),
                    arrival, visible, fixture.text, row.get("content_text"),
                    breaker, disposition, outcome, http,
                    provider_activity=activity, pipeline_causes=causes, circuit=circuit, native_refusals=native,
                ))
                if after_observation is not None:
                    after_observation(receipt, data, row)
            # The caller selects pacing for its fictional intake budget.
            if pace_seconds:
                time.sleep(pace_seconds)
    return Run(run_id, tuple(observations))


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
        cur.execute(
            "SELECT operator_id::text FROM spine.operators "
            "WHERE tenant_id = %s AND active ORDER BY operator_id LIMIT 1",
            (tenant_id,),
        )
        seat = cur.fetchone()
        if seat is None:
            raise ValueError("AC-5 collection requires an existing active operator seat on the fictional test tenant")
        operator_id = seat[0]

    def drive(receipt, call, health):
        with _conn() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
                assert_session_tenant(cur, tenant_id)
            graph = graph_release_in_force(conn)
            prompt = partial(prompts_for, conn, receipt.card_id,
                             taxonomy_release=taxonomy_release, graph_release=graph)
            return run_pipeline(
                conn, tenant_id=tenant_id, card_id=receipt.card_id, call=call,
                prompts=prompt, input_refs=[f"report:{receipt.report_id}"],
                model_for=lambda step: MODEL, taxonomy_release=taxonomy_release,
                graph_release=graph, health=health,
            )

    with TestClient(app, raise_server_exceptions=False,
                    cookies={SESSION_COOKIE: mint_token(operator_id, tenant_id)}) as client:
        initial = client.get(QUEUE)
        if not initial.is_success:
            raise ValueError(
                f"AC-5 collection could not read operator queue (HTTP {initial.status_code})"
            )
        body = initial.json()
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
        return collect_run(
            client, run_id, drive, roster=roster, pace_seconds=pace_seconds,
            after_observation=partial(
                _retire_card, client,
                require_fictional=partial(_require_fictional_tenant, _conn, tenant_id),
            ),
        )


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
