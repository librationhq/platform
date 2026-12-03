"""Measure fictional AC-5 receipt identity, visible landing and assigned provider conditions.

The five-second bound is checked per submitted report in the supplied transcript.
Queue-order qualification and approved-host performance are unevaluated.
"""
import argparse
import json
import math
from collections import Counter
from collections.abc import Iterable, Mapping, Set as AbstractSet
from dataclasses import asdict, dataclass, field
from pathlib import Path

RULE = "https://github.com/librationhq/platform/blob/26aeddcf/exchange/RULINGS_2026-10-16.md#L59"
LIMIT_NS = 5_000_000_000
RUN_COUNT = 3


@dataclass(frozen=True)
class Group:
    count: int
    breaker: str | None
    disposition: str
    outcome: str


GROUPS = {
    "first_failure": Group(100, "closed", "admitted", "healthy_to_blackhole"),
    "breaker_blocked": Group(100, "open", "blocked", "no_provider_call"),
    "model_refusal": Group(20, None, "admitted", "native_refusal"),
    "http_failure": Group(20, None, "admitted", "http_5xx"),
    "failed_probe": Group(20, "half_open", "admitted", "recovery_probe_failed"),
}


@dataclass(frozen=True)
class Fixture:
    key: str
    group: str
    text: str
    priority: str = "ordinary"


def fixtures():
    """Stable fictional identifiers for each of the public report counts."""
    def fixture(group, index):
        key = f"{group}-{index:03}"
        # The fixture prescribes its lane independently of the product classifier.
        if index % 20 in {2, 12}:
            priority = "tripwire"
            body = "There is smoke at the north entrance of fictional Cedar Hall."
        elif index % 20 in {3, 9, 16}:
            priority = "lep"
            body = "La puerta automática no abre y nadie puede entrar."
        else:
            priority = "ordinary"
            body = "The light at the north ramp of fictional Cedar Hall is out."
        return Fixture(key, group, f"{body} AC-5 {key}.", priority)

    return tuple(fixture(group, index) for group, shape in GROUPS.items()
                 for index in range(1, shape.count + 1))


@dataclass(frozen=True)
class ProviderActivity:
    """Provider boundary counters at the end of the pass, before fixture cleanup."""
    calls: int
    progress: int
    returned: int
    raised: int

    @property
    def silent(self):
        return (all(type(n) is int for n in (self.calls, self.progress, self.returned, self.raised))
                and self.calls > 0 and self.progress == self.returned == self.raised == 0)


@dataclass(frozen=True)
class CircuitEvidence:
    admissions: tuple[str, ...]
    records: tuple[bool, ...]
    healthy_start: bool
    probe_reopened: bool


# The public Abstained.cause vocabulary. The grader is also a standalone CLI.
_TIMEOUT = {"first_progress", "hard_timeout"}
_ANSWER = {"invalid_output", "low_confidence"}
_CAUSES = _TIMEOUT | _ANSWER | {"breaker_open", "refusal", "transport_error",
                                "not_dispatched", "spend_ceiling", "card_deadline"}


def provider_condition(activity, causes, circuit, native, http):
    """Infer an outcome independently of both the assigned fixture and the stored label."""
    if activity is None or causes is None or circuit is None or native is None:
        return "unverified", "missing provider activity, pipeline causes, native-return or circuit evidence"
    if (not isinstance(causes, (tuple, list)) or not all(isinstance(c, str) and c in _CAUSES for c in causes)):
        return "unverified", "unknown or malformed pipeline causes"
    causes = set(causes)
    admissions, records = circuit.admissions, circuit.records
    if (not isinstance(admissions, (tuple, list)) or not admissions
            or not all(a in ("closed", "half_open", "open") for a in admissions)
            or not isinstance(records, (tuple, list)) or not all(type(r) is bool for r in records)
            or type(circuit.healthy_start) is not bool or type(circuit.probe_reopened) is not bool):
        return "unverified", "absent or malformed circuit observations"
    counts = (activity.calls, activity.progress, activity.returned, activity.raised, native)
    if (any(type(c) is not int or c < 0 for c in counts)
            or activity.returned + activity.raised > activity.calls or native > activity.returned
            or activity.calls == 0 and activity.progress > 0):
        return "inconsistent", "impossible provider activity counters"
    if http is not None and (type(http) is not int or not 100 <= http <= 599 or not activity.raised):
        return "inconsistent", "HTTP status lacks a corresponding provider exception"
    allowed = len(admissions) - admissions.count("open")
    if (activity.calls > allowed or len(records) != activity.calls or sum(records) > activity.returned
            or circuit.healthy_start and admissions[0] != "closed"
            or circuit.probe_reopened and "half_open" not in admissions
            or "breaker_open" in causes and "open" not in admissions):
        return "inconsistent", "provider activity or pipeline cause contradicts circuit observations"

    timed_out = bool(causes & _TIMEOUT)
    refusal = "refusal" in causes
    transport = "transport_error" in causes
    if refusal and not native:
        return "inconsistent", "pipeline refusal lacks a native return at the provider boundary"
    if transport and not activity.raised:
        return "inconsistent", "pipeline transport error lacks a provider exception"
    if activity.raised and not (transport or timed_out):
        return "inconsistent", "provider exception lacks a corresponding pipeline failure"
    if activity.calls > activity.returned + activity.raised and not timed_out:
        return "unverified", "unfinished provider calls lack pipeline timeout evidence"
    if len(causes & _TIMEOUT) > activity.calls:
        return "inconsistent", "more independent watchdog causes than provider calls"
    if causes & _ANSWER and activity.returned <= native:
        return "inconsistent", "pipeline recorded a model answer without a corresponding return"
    if "spend_ceiling" in causes:
        return "inconsistent", "the spend gate stops the pass before provider admission"
    if admissions[0] == "open":
        if not allowed and not activity.calls and "breaker_open" in causes and not (timed_out or refusal or transport):
            return "no_provider_call", None
        return "inconsistent", "the receipt does not show an exclusively breaker-blocked pass"

    if sum((timed_out, refusal, transport)) > 1 or native and http is not None:
        return "ambiguous", "several provider conditions occurred in the same pass"
    if not activity.calls or not records:
        return "unverified", "admission has no observed provider call or circuit result"
    if native and not (refusal or timed_out):
        return "inconsistent", "observed native refusal disagrees with the pipeline outcome"
    if http is not None and not (transport or timed_out):
        return "inconsistent", "observed HTTP exception disagrees with the pipeline outcome"
    if timed_out:
        if not activity.silent or http is not None or native or False not in records:
            return "inconsistent", "provider silence is contradicted by activity or circuit results"
        if "first_progress" not in causes or "hard_timeout" in causes:
            return "inconsistent", "silent timeout relied on the hard backstop without first-progress detection"
        if admissions[0] == "half_open":
            if activity.calls == 1 and allowed == 1 and circuit.probe_reopened:
                return "recovery_probe_failed", None
            return "inconsistent", "the single timed-out recovery probe did not demonstrably reopen the circuit"
        if circuit.healthy_start:
            if circuit.probe_reopened:
                return "inconsistent", "healthy_to_blackhole cannot claim probe_reopened"
            return "healthy_to_blackhole", None
        return "unverified", "the closed circuit lacks a healthy starting window"
    if refusal and native and http is None:
        return "native_refusal", None
    if transport and http is not None and http >= 500 and not native and False in records:
        return "http_5xx", None
    return "unverified", "the provider return, status and pipeline cause do not establish an assigned outcome"


@dataclass(frozen=True)
class Observation:
    fixture_key: str
    intake_id: str
    operator_id: str | None
    arrival_ns: int
    visible_ns: int | None
    intake_raw: str
    operator_raw: str | None
    breaker: str
    disposition: str
    outcome: str
    http_status: int | None = None
    provider_activity: ProviderActivity | None = field(default=None, kw_only=True)
    pipeline_causes: tuple[str, ...] | None = field(default=None, kw_only=True)
    circuit: CircuitEvidence | None = field(default=None, kw_only=True)
    native_refusals: int | None = field(default=None, kw_only=True)


@dataclass(frozen=True)
class Run:
    run_id: str
    observations: tuple[Observation, ...]


def check_case(fixture, observation):
    shape = GROUPS[fixture.group]
    outcome, problem = provider_condition(observation.provider_activity, observation.pipeline_causes,
                                          observation.circuit, observation.native_refusals, observation.http_status)
    if problem:
        return f"{outcome} provider condition: {problem}"
    breaker = observation.circuit.admissions[0]
    disposition = "blocked" if breaker == "open" else "admitted"
    if ((observation.breaker, observation.disposition, observation.outcome) != (breaker, disposition, outcome)
            or (disposition, outcome) != (shape.disposition, shape.outcome)
            or shape.breaker is not None and breaker != shape.breaker):
        return "breaker admission or provider outcome differs from the assigned condition"
    if (not isinstance(observation.intake_id, str) or not observation.intake_id.strip()
            or observation.intake_id != observation.intake_id.strip()
            or observation.operator_id != observation.intake_id
            or not isinstance(observation.intake_raw, str) or not observation.intake_raw.strip()
            or observation.operator_raw != observation.intake_raw):
        return "operator evidence does not retain the same raw report"
    if observation.intake_raw != fixture.text:
        return "submitted report does not match the assigned fixture"
    if (type(observation.arrival_ns) is not int or type(observation.visible_ns) is not int
            or not (0 < observation.arrival_ns < observation.visible_ns)):
        return "arrival and operator-visible timing evidence is missing or invalid"
    return None


def check_campaign(runs):
    """Return separate per-condition statistics and every transcript failure."""
    if (
        isinstance(runs, (str, bytes, bytearray, memoryview, Mapping, AbstractSet))
        or not isinstance(runs, Iterable)
    ):
        return [], [f"Expected {RUN_COUNT} distinct named executions"]
    runs = tuple(runs)
    planned = {fixture.key: fixture for fixture in fixtures()}
    bad_run_ids = any(
        not isinstance(run.run_id, str) or not run.run_id.strip() or run.run_id != run.run_id.strip()
        for run in runs
    )
    run_ids = Counter(run.run_id.casefold() for run in runs if isinstance(run.run_id, str))
    failures = []
    if len(runs) != RUN_COUNT or bad_run_ids or any(count != 1 for count in run_ids.values()):
        failures.append(f"Expected {RUN_COUNT} distinct named executions")
    statistics = []
    seen_intake_ids = set()
    for run in runs:
        seen = set()
        reports = set()
        last_arrival_ns = None
        elapsed = {group: [] for group in GROUPS}
        for row in run.observations:
            prefix = f"{run.run_id}/{row.fixture_key}"
            fixture = planned.get(row.fixture_key)
            if fixture is None or row.fixture_key in seen:
                failures.append(f"{prefix}: unexpected or repeated fixture")
                continue
            seen.add(row.fixture_key)
            canon_intake = (
                row.intake_id.strip().casefold()
                if isinstance(row.intake_id, str) and row.intake_id.strip()
                else None
            )
            if canon_intake is not None:
                if canon_intake in reports:
                    failures.append(f"{prefix}: reused intake report")
                    continue
                reports.add(canon_intake)
            reason = check_case(fixture, row)
            if reason:
                failures.append(f"{prefix}: {reason}")
                continue
            if canon_intake in seen_intake_ids:
                failures.append(f"{prefix}: replayed intake report across runs")
                continue
            seen_intake_ids.add(canon_intake)
            if last_arrival_ns is not None and row.arrival_ns < last_arrival_ns:
                failures.append(
                    f"{prefix}: arrival_ns {row.arrival_ns} precedes earlier observation {last_arrival_ns}"
                )
                continue
            last_arrival_ns = row.arrival_ns
            duration = row.visible_ns - row.arrival_ns
            elapsed[fixture.group].append(duration)
            if duration > LIMIT_NS:
                failures.append(f"{prefix}: {duration} ns exceeds {LIMIT_NS} ns")
        missing = sorted(planned.keys() - seen)
        if missing:
            failures.append(f"{run.run_id}: absent observations for {', '.join(missing)}")
        for group, durations in elapsed.items():
            durations.sort()
            statistics.append({
                "run": run.run_id, "group": group, "expected": GROUPS[group].count,
                "timed": len(durations), "max_ns": durations[-1] if durations else None,
                "p95_ns": durations[math.ceil(0.95 * len(durations)) - 1] if durations else None,
            })
    return statistics, failures


def _as_tuple(value):
    return tuple(value) if isinstance(value, list) else value


def _observation(data):
    if not isinstance(data, dict):
        raise ValueError(f"observation entry must be an object, got {type(data).__name__}")
    fields = dict(data)
    if "pipeline_causes" in fields:
        fields["pipeline_causes"] = _as_tuple(fields["pipeline_causes"])
    activity = fields.get("provider_activity")
    if activity is not None:
        if not isinstance(activity, dict):
            raise ValueError(f"provider_activity must be an object, got {type(activity).__name__}")
        fields["provider_activity"] = ProviderActivity(**activity)
    circuit = fields.get("circuit")
    if circuit is not None:
        if not isinstance(circuit, dict):
            raise ValueError(f"circuit must be an object, got {type(circuit).__name__}")
        circuit = dict(circuit)
        if "admissions" in circuit:
            circuit["admissions"] = _as_tuple(circuit["admissions"])
        if "records" in circuit:
            circuit["records"] = _as_tuple(circuit["records"])
        fields["circuit"] = CircuitEvidence(**circuit)
    return Observation(**fields)


def transcript(path):
    blob = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(blob, dict) or not isinstance(blob.get("runs"), list):
        raise ValueError("transcript must be an object with a 'runs' list")
    runs = []
    for run in blob["runs"]:
        if not isinstance(run, dict) or not isinstance(run.get("observations"), list):
            raise ValueError("each transcript run must be an object with an 'observations' list")
        runs.append(Run(
            run["run_id"], tuple(_observation(row) for row in run["observations"]),
        ))
    return tuple(runs)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--fixtures", action="store_true", help="print the fictional report roster")
    action.add_argument("--observations", type=Path, help="check a captured JSON transcript")
    args = parser.parse_args(argv)
    if args.fixtures:
        print(json.dumps({"ruling": RULE, "runs_required": RUN_COUNT,
                          "queue_order": "unevaluated", "approved_host_performance": "unevaluated",
                          "conditions": {key: asdict(group) for key, group in GROUPS.items()},
                          "fixtures": [asdict(fixture) for fixture in fixtures()]}, indent=2))
        return 0
    if args.observations is None:
        parser.exit(2, "AC-5 UNMEASURED. Supply a functional transcript. Queue order and approved-host performance are unevaluated.\n")
    try:
        statistics, failures = check_campaign(transcript(args.observations))
    except (OSError, ValueError, TypeError, KeyError) as error:
        parser.exit(2, f"Invalid AC-5 transcript: {error}\n")
    print(json.dumps({"ruling": RULE, "statistics": statistics, "failures": failures,
                      "queue_order": "unevaluated", "approved_host_performance": "unevaluated"},
                     indent=2))
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
