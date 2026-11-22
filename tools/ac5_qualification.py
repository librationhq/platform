"""Measure fictional AC-5 receipt identity, visible landing and assigned provider conditions.

The five-second bound is checked per submitted report in the supplied transcript.
Queue-order qualification and approved-host performance are unevaluated.
"""
import argparse
import json
import math
from collections import Counter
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


@dataclass(frozen=True)
class Run:
    run_id: str
    observations: tuple[Observation, ...]


def check_case(fixture, observation):
    shape = GROUPS[fixture.group]
    if (observation.breaker not in {"closed", "open", "half_open"}
            or shape.breaker is not None and observation.breaker != shape.breaker
            or shape.breaker is None and observation.breaker == "open"
            or (observation.disposition, observation.outcome) != (shape.disposition, shape.outcome)):
        return "breaker admission or provider outcome differs from the assigned condition"
    if fixture.group in {"first_failure", "failed_probe"}:
        causes = observation.pipeline_causes
        if not isinstance(causes, (list, tuple)) or not any(c in ("first_progress", "hard_timeout") for c in causes):
            return "pipeline timeout evidence is missing for the assigned silent condition"
        activity = observation.provider_activity
        if (activity is None or not activity.silent
                or fixture.group == "failed_probe" and activity.calls != 1):
            return "provider silence is missing or contradicted by observed call activity"
    if fixture.group == "http_failure" and (
            type(observation.http_status) is not int or not 500 <= observation.http_status <= 599):
        return "HTTP failure has no observed 5xx status"
    if fixture.group != "http_failure" and observation.http_status is not None:
        return "unexpected HTTP failure status for the assigned condition"
    if (not isinstance(observation.intake_id, str) or not observation.intake_id.strip()
            or observation.operator_id != observation.intake_id
            or not isinstance(observation.intake_raw, str) or not observation.intake_raw.strip()
            or observation.operator_raw != observation.intake_raw):
        return "operator evidence does not retain the same raw report"
    if observation.intake_raw != fixture.text:
        return "submitted report does not match the assigned fixture"
    if (type(observation.arrival_ns) is not int or type(observation.visible_ns) is not int
            or not 0 <= observation.arrival_ns <= observation.visible_ns):
        return "arrival and operator-visible timing evidence is missing or invalid"
    return None


def check_campaign(runs):
    """Return separate per-condition statistics and every transcript failure."""
    planned = {fixture.key: fixture for fixture in fixtures()}
    run_ids = Counter(run.run_id for run in runs)
    failures = []
    if len(runs) != RUN_COUNT or any(
            not isinstance(key, str) or not key.strip() or count != 1 for key, count in run_ids.items()):
        failures.append(f"Expected {RUN_COUNT} distinct named executions")
    statistics = []
    for run in runs:
        seen = set()
        reports = set()
        elapsed = {group: [] for group in GROUPS}
        for row in run.observations:
            prefix = f"{run.run_id}/{row.fixture_key}"
            fixture = planned.get(row.fixture_key)
            if fixture is None or row.fixture_key in seen:
                failures.append(f"{prefix}: unexpected or repeated fixture")
                continue
            seen.add(row.fixture_key)
            if row.intake_id in reports:
                failures.append(f"{prefix}: reused intake report")
            reports.add(row.intake_id)
            reason = check_case(fixture, row)
            if reason:
                failures.append(f"{prefix}: {reason}")
                continue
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


def _observation(data):
    activity = data.get("provider_activity")
    if activity is not None:
        data = {**data, "provider_activity": ProviderActivity(**activity)}
    return Observation(**data)


def transcript(path):
    blob = json.loads(path.read_text(encoding="utf-8"))
    return tuple(Run(
        run["run_id"], tuple(_observation(row) for row in run["observations"]),
    ) for run in blob["runs"])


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
