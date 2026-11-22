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
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass
from functools import partial
from threading import Event, Lock
from typing import Callable, Iterable

from fastapi.testclient import TestClient

from packages.spine.triage.ratify import _RATIFY_BASES
from packages.spine.understand.client import CallResult, ProviderHTTPError
from packages.spine.understand.contracts import Abstained
from packages.spine.understand.pipeline import BREAKER, ProviderHealth, run_pipeline
from packages.spine.understand.prompts import graph_release_in_force, prompts_for
from packages.spine.understand.provider import _anthropic_refused
from tools.ac5_qualification import Fixture, Observation, ProviderActivity, Run, fixtures

QUEUE = "/api/console/queue"
INTAKE = "/api/reports"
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
        self.native_refusal = False
        self.http_status = None

    def activity(self):
        with self._lock:
            return ProviderActivity(self.calls, self.progress, self.returned, self.raised)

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
            self.native_refusal = _completed_native_refusal(REFUSAL)
            on_progress()
            result = Abstained(cause="refusal") if self.native_refusal else ""
            return CallResult(result, 0, 0, MODEL[0])
        if self.group == "http_failure":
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
            self.record(ok=not opened)
        self.initial_opened_at = self.opened_at
        if group == "failed_probe":
            self.offset = BREAKER["open_seconds"]

    def admit(self):
        decision = super().admit()
        self.decisions.append(decision)
        return decision


def _condition(health, fault, causes, activity):
    if not health.decisions:
        return "unknown", "unobserved", "no_breaker_decision"
    allowed, probe = health.decisions[0]
    if not allowed:
        why = "no_provider_call" if not activity.calls and "breaker_open" in causes else "blocked_mismatch"
        return "open", "blocked", why
    timed_out = bool({"first_progress", "hard_timeout"}.intersection(causes))
    if probe:
        retripped = (health.opened_at is not None
                     and health.initial_opened_at is not None
                     and health.opened_at > health.initial_opened_at
                     and not health.probing)
        if activity.calls == 1 and activity.silent and timed_out and retripped:
            return "half_open", "admitted", "recovery_probe_failed"
        return "half_open", "admitted", "probe_mismatch"
    if activity.silent and timed_out:
        return "closed", "admitted", "healthy_to_blackhole"
    if fault.native_refusal and "refusal" in causes:
        return "closed", "admitted", "native_refusal"
    if fault.http_status is not None and "transport_error" in causes:
        return "closed", "admitted", "http_5xx"
    return "closed", "admitted", "provider_outcome_mismatch"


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
        return facts, fault.activity()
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
                activity = causes = None
                try:
                    facts, activity = pipeline.result()
                except Exception as error:
                    breaker, disposition = "unknown", "unobserved"
                    outcome = f"pipeline_error:{type(error).__name__}"
                else:
                    causes = tuple(sorted(facts["causes"]))
                    breaker, disposition, outcome = _condition(health, fault, causes, activity)
                observations.append(Observation(
                    fixture.key, receipt.report_id, row.get("report_id"),
                    arrival, visible, fixture.text, row.get("content_text"),
                    breaker, disposition, outcome, fault.http_status,
                    provider_activity=activity, pipeline_causes=causes,
                ))
            # The caller selects pacing for its fictional intake budget.
            if pace_seconds:
                time.sleep(pace_seconds)
    return Run(run_id, tuple(observations))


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

    tenant_id = os.environ["SPINE_TENANT_ID"]
    with _conn() as conn, conn.cursor() as cur:
        cur.execute("SELECT synthetic FROM spine.tenants WHERE tenant_id = %s", (tenant_id,))
        if cur.fetchone() != (True,):
            raise ValueError("AC-5 collection requires a fictional test tenant")

    def drive(receipt, call, health):
        with _conn() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            graph = graph_release_in_force(conn)
            prompt = partial(prompts_for, conn, receipt.card_id,
                             taxonomy_release=taxonomy_release, graph_release=graph)
            return run_pipeline(
                conn, tenant_id=tenant_id, card_id=receipt.card_id, call=call,
                prompts=prompt, input_refs=[f"report:{receipt.report_id}"],
                model_for=lambda step: MODEL, taxonomy_release=taxonomy_release,
                graph_release=graph, health=health,
            )

    with TestClient(app, raise_server_exceptions=False) as client:
        return collect_run(client, run_id, drive, roster=roster, pace_seconds=pace_seconds)


def write_transcript(path, runs):
    """Write the existing #461 transcript format, including incomplete rows."""
    path.write_text(json.dumps({"runs": [asdict(run) for run in runs]}, indent=2) + "\n",
                    encoding="utf-8")
