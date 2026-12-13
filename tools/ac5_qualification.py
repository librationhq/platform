"""Measure fictional AC-5 receipt identity, visible landing and assigned provider conditions.

The five-second bound is checked per submitted report in the supplied transcript.
Source chronology and visible queue order can be checked separately. Approved-host performance is unevaluated.
"""
from __future__ import annotations

import argparse
import json
import math
from collections import Counter
from collections.abc import Iterable, Mapping, Set as AbstractSet
from dataclasses import asdict, dataclass, field
from pathlib import Path

if __package__:
    from . import ac5_chronology
else:
    import ac5_chronology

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

    @property
    def rank_before_floor(self):
        return 1 if self.priority == "tripwire" else 3

    @property
    def effective_rank(self):
        # Each non-refusal AC-5 group represents a U1 outage. A native
        # refusal shares the first lane with tripwire input under §5.1a.
        if self.group == "model_refusal":
            return 1
        return {"tripwire": 1, "lep": 2, "ordinary": 3}[self.priority]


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
class PollPage:
    at_ns: int
    page: tuple | None
    evidence: tuple | None
    prior_sources: dict | None
    current: tuple | None = None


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
    priority: str | None = None
    observed_queue: tuple[str, ...] | None = None
    observed_ranks: tuple[int, ...] | None = None
    landing_evidence: tuple | None = None
    after_pass: tuple[tuple[str, int], ...] | None = None
    after_evidence: tuple | None = None
    final_evidence: tuple | None = None
    finished_ns: int | None = None
    prior_sources: dict | None = None
    after_prior_sources: dict | None = None
    provider_activity: ProviderActivity | None = field(default=None, kw_only=True)
    pipeline_causes: tuple[str, ...] | None = field(default=None, kw_only=True)
    circuit: CircuitEvidence | None = field(default=None, kw_only=True)
    native_refusals: int | None = field(default=None, kw_only=True)
    polling_pages: tuple[PollPage, ...] | None = field(default=None, kw_only=True)
    after_ns: int | None = field(default=None, kw_only=True)
    intake_card_id: str | None = field(default=None, kw_only=True)
    after_dispositions: tuple | None = field(default=None, kw_only=True)
    assigned_evidence: tuple[str, str] | None = field(default=None, kw_only=True)


@dataclass(frozen=True)
class Priority:
    kind: str
    priority_id: str
    ordinary_id: str
    observed_queue: tuple[str, ...]


@dataclass(frozen=True)
class Run:
    run_id: str
    observations: tuple[Observation, ...]
    priority: tuple[Priority, ...] | None = None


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


def _is_nonempty_stripped_str(value):
    return isinstance(value, str) and bool(value.strip()) and value == value.strip()


_NONACTIONABLE_POLL_BASES = frozenset({"received", "understanding"})


def _grade_page(page, prefix, expected, compared, rank_pairs, *,
                effective_ranks=None, credit_comparisons=True):
    """Grade one public queue GET: every row must be sorted by effective rank.

    Check the fixture-specific rank only for the campaign receipts on this page.
    """
    failures = []
    seen = {}
    seen_ci = set()
    lowest = 0
    for report_id, rank in page:
        if (not _is_nonempty_stripped_str(report_id) or report_id.casefold() in seen_ci
                or type(rank) is not int or rank not in (1, 2, 3)):
            failures.append(f"{prefix}: invalid effective queue rank or receipt")
            continue
        seen[report_id] = rank
        seen_ci.add(report_id.casefold())
        if report_id in expected and rank not in expected[report_id]:
            allowed = " or ".join(str(value) for value in sorted(expected[report_id]))
            failures.append(f"{prefix}: expected effective rank {allowed} "
                            f"for {report_id}, observed {rank}")
        if rank < lowest:
            failures.append(f"{prefix}: priority inversion for {report_id} "
                            f"at rank {rank} behind rank {lowest}")
        lowest = max(lowest, rank)

    if credit_comparisons:
        campaign = {key: rank for key, rank in seen.items()
                    if key in expected and expected[key] == {rank}}
        ranks = set(campaign.values())
        if 3 in ranks:
            compared.update(
                key for key, rank in campaign.items()
                if rank < 3 and (
                    effective_ranks is None
                    or (effective_ranks.get(key) is not None and rank <= effective_ranks[key])
                )
            )
        rank_pairs.update((a, b) for a in ranks for b in ranks if a < b)
    return failures


def _owed_rank(fixture, condition, *, landed=False):
    if fixture.priority == "tripwire" or condition == "native_refusal":
        return 1
    # Ruling 264: once an LEP card is actionable on the queue (first actionable
    # landing onward), it owes rank 2 (or 1 once a native refusal commits),
    # never rank 3 behind earlier ordinary reports.
    if condition == "pending" and not (landed and fixture.priority == "lep"):
        return fixture.rank_before_floor
    return {"tripwire": 1, "lep": 2, "ordinary": 3}[fixture.priority]


def _disposition(row, *, visible):
    """The queue excludes these four committed card bases (0038)."""
    bounds = row.after_dispositions
    if not isinstance(bounds, (tuple, list)) or len(bounds) != 2:
        return None
    if not _is_nonempty_stripped_str(row.intake_id) or not _is_nonempty_stripped_str(row.intake_card_id):
        return None
    for item in bounds:
        if (not isinstance(item, (tuple, list)) or len(item) != 4
                or tuple(item[:2]) != (row.intake_id, row.intake_card_id)
                or not all(_is_nonempty_stripped_str(value) for value in item[2:])):
            return None
    terminal = ("resolved", "closed_unverified", "closed_not_campus", "merged")
    eligible = all(item[2] not in terminal for item in bounds)
    # A visible receipt has independent evidence of its owed rank. A change
    # between queue-eligible bases does not undo that public observation.
    if tuple(bounds[0]) != tuple(bounds[1]) and not (visible and eligible):
        return "overlap"
    return "active" if eligible else "terminal"


def check_priority(run, reports, *, chronology=None):
    if not isinstance(reports, dict) or not isinstance(getattr(run, "observations", None), (list, tuple)):
        return ["unknown order, malformed run or reports map"]
    planned = {fixture.key: fixture for fixture in fixtures()}
    if chronology is None:
        chronology = ac5_chronology.resolve(run, planned)
    failures = list(chronology.failures)
    compared = set()
    rank_pairs = set()
    pages = {}
    ranks_by_receipt = {}
    settled = {}
    display_floor = {}
    for index, row in enumerate(run.observations):
        prefix = f"{run.run_id}/{row.fixture_key}"
        fixture = planned.get(row.fixture_key) if _is_nonempty_stripped_str(row.fixture_key) else None
        if fixture is None:
            failures.append(f"{prefix}: unknown fixture for queue ranking")
            continue
        if row.priority != fixture.priority:
            failures.append(f"{prefix}: expected {fixture.priority} input lane, observed {row.priority!r}")
        valid_intake = _is_nonempty_stripped_str(row.intake_id)
        order, ranks = row.observed_queue, row.observed_ranks
        has_landing = (
            valid_intake
            and isinstance(order, (list, tuple))
            and isinstance(ranks, (list, tuple))
            and len(order) == len(ranks)
            and all(_is_nonempty_stripped_str(item) for item in order)
            and len(order) == len({item.casefold() for item in order})
            and order.count(row.intake_id) == 1
        )
        if has_landing:
            pages[row.intake_id] = order
            ranks_by_receipt[row.intake_id] = ranks
        else:
            failures.append(f"{prefix}: missing or invalid first actionable queue page or ranks")
        required = 2 if fixture.group == "model_refusal" else 1

        def obligation(report_id, report_fixture, phase, displayed, *, landed):
            bound = chronology.by_receipt.get(report_id, {}).get((index, phase))
            if bound is None:
                failures.append(f"{prefix}: unknown order, unavailable source chronology")
                bound = ac5_chronology.Bounds(0, 2, False, True)
            levels = range(bound.minimum, bound.maximum + 1)
            owed = {
                level: _owed_rank(report_fixture, ac5_chronology.CONDITIONS[level], landed=landed)
                for level in levels
            }
            allowed_ranks = frozenset(owed.values())
            if len(allowed_ranks) > 1:
                context = f" for waiting {report_id}" if report_id != row.intake_id else ""
                reason = ("unavailable committed evidence" if bound.missing_read else
                          "source commit overlapped the public page observation")
                failures.append(f"{prefix}: unknown order{context}, {reason}")
            # Displayed ranks can disprove a history, never establish its source.
            # Keep the weakest still-possible level for the whole displayed sequence.
            if type(displayed) is int and displayed in allowed_ranks:
                floor = display_floor.get(report_id, 0)
                consistent = [level for level, rank in owed.items() if level >= floor and rank == displayed]
                if consistent:
                    display_floor[report_id] = min(consistent)
                else:
                    failures.append(f"{prefix}: effective ranks for {report_id} cannot occur in observed order")
            return bound, allowed_ranks

        def grade_sample(page, phase, *, poll=None, completed=False, earned_rank=None):
            if (not isinstance(page, (tuple, list))
                    or not all(isinstance(entry, (tuple, list)) and len(entry) == 2 for entry in page)):
                failures.append(f"{prefix}: unknown order, missing or invalid public queue page")
                return None
            if len(page) > 200:
                failures.append(f"{prefix}: public queue page exceeds 200 rows")
                return None
            if not all(_is_nonempty_stripped_str(entry[0]) for entry in page):
                failures.append(f"{prefix}: invalid receipt on the public queue page")
                return None
            observed = {}
            observed_effective = {}
            for report_id, displayed in page:
                if report_id in settled:
                    prior_fixture = settled[report_id]
                    _, observed[report_id] = obligation(
                        report_id, prior_fixture, phase, displayed, landed=True,
                    )
                    observed_effective[report_id] = prior_fixture.effective_rank
            own_ranks = [rank for report_id, rank in page if valid_intake and report_id == row.intake_id]
            verified_rank = None
            if poll is not None and (own_ranks or poll.current is not None):
                current = poll.current
                if (not own_ranks or not valid_intake or not _is_nonempty_stripped_str(row.intake_card_id)
                        or not isinstance(current, (tuple, list)) or len(current) != 4
                        or tuple(current[:2]) != (row.intake_id, row.intake_card_id)
                        or current[2] not in _NONACTIONABLE_POLL_BASES or current[3] is not False):
                    failures.append(f"{prefix}: unknown order, earlier poll lacks a matching nonactionable receipt")
            ranks_owed = frozenset()
            if own_ranks or completed:
                displayed = own_ranks[0] if len(own_ranks) == 1 else None
                if valid_intake:
                    bound, ranks_owed = obligation(
                        row.intake_id, fixture, phase, displayed, landed=(poll is None),
                    )
                    if completed and bound.maximum == 0:
                        failures.append(f"{prefix}: missing committed condition on the post-pass page")
                    if own_ranks:
                        observed[row.intake_id] = ranks_owed
                        observed_effective[row.intake_id] = fixture.effective_rank
                        # A genuinely higher, persistent source can already establish a
                        # promotion. A different event of the same kind does not date
                        # the assigned event to this earlier GET.
                        if (type(displayed) is int and ranks_owed == {displayed}
                                and (bound.assigned_proven or bound.minimum > required)):
                            verified_rank = displayed
                else:
                    failures.append(f"{prefix}: unknown order, unavailable source chronology")
            failures.extend(_grade_page(
                page, prefix, observed, compared, rank_pairs,
                effective_ranks=observed_effective,
                credit_comparisons=(poll is None),
            ))
            if completed:
                disposition = _disposition(row, visible=bool(own_ranks))
                if disposition == "overlap":
                    failures.append(f"{prefix}: unknown order, card revision overlapped the post-pass page")
                elif disposition is None:
                    failures.append(f"{prefix}: unknown order, missing or invalid post-pass card disposition")
                elif not own_ranks and not (disposition == "terminal" and earned_rank is not None
                                            and ranks_owed == {earned_rank}):
                    failures.append(f"{prefix}: unknown order, missing post-pass receipt without a verified "
                                    "effective landing and a stable terminal disposition")
                elif own_ranks and disposition == "terminal":
                    failures.append(f"{prefix}: terminal receipt appeared on the post-pass queue page")
            return verified_rank

        if isinstance(row.polling_pages, (list, tuple)):
            for poll_index, sample in enumerate(row.polling_pages):
                if not hasattr(sample, "page") or not hasattr(sample, "current"):
                    failures.append(f"{prefix}: unknown order, malformed poll page entry")
                    continue
                grade_sample(sample.page, poll_index, poll=sample)
        elif row.polling_pages is not None:
            failures.append(f"{prefix}: unknown order, invalid polling pages sequence")
        effective_at_landing = None
        if has_landing:
            effective_at_landing = grade_sample(tuple(zip(order, ranks)), "landing")
        if row.after_pass is not None:
            grade_sample(row.after_pass, "after", completed=True, earned_rank=effective_at_landing)
        elif fixture.rank_before_floor != fixture.effective_rank:
            failures.append(f"{prefix}: unknown order, missing post-pass evidence for effective rank {fixture.effective_rank}")
        if valid_intake:
            settled[row.intake_id] = fixture

    # The separate priority comparisons in existing transcripts quote the
    # priority report's first landing. Bind each quote to the same page.
    if run.priority is not None and not isinstance(run.priority, (list, tuple)):
        failures.append(f"{run.run_id}: invalid priority comparisons sequence")
    else:
        for pair in run.priority or ():
            pid = getattr(pair, "priority_id", None)
            oid = getattr(pair, "ordinary_id", None)
            kind = getattr(pair, "kind", None)
            q_obs = getattr(pair, "observed_queue", None)
            order = pages.get(pid) if _is_nonempty_stripped_str(pid) else None
            if (kind not in {"tripwire", "lep"}
                    or not _is_nonempty_stripped_str(pid)
                    or not _is_nonempty_stripped_str(oid)
                    or reports.get(pid) != kind
                    or reports.get(oid) != "ordinary"
                    or order is None
                    or not isinstance(q_obs, (list, tuple))
                    or tuple(order) != tuple(q_obs)
                    or order.count(oid) != 1
                    or type(ranks_by_receipt[pid][order.index(oid)]) is not int
                    or ranks_by_receipt[pid][order.index(oid)] != 3):
                failures.append(f"{run.run_id}: invalid {kind} priority comparison for {pid}")
    missing_pairs = sorted({(1, 2), (1, 3), (2, 3)} - rank_pairs)
    if missing_pairs:
        failures.append(f"{run.run_id}: unknown order, no joint queue observation for rank pairs {missing_pairs}")
    for report_id, fixture in settled.items():
        if fixture.effective_rank < 3 and report_id not in compared:
            failures.append(f"{run.run_id}: unknown order, missing priority comparison for {report_id}")
    return list(dict.fromkeys(failures))


def check_campaign(runs):
    """Return separate per-condition statistics and every transcript failure."""
    planned = {fixture.key: fixture for fixture in fixtures()}
    if (
        isinstance(runs, (str, bytes, bytearray, memoryview, Mapping, AbstractSet))
        or not isinstance(runs, Iterable)
    ):
        return [], [f"Expected {RUN_COUNT} distinct named executions"]
    runs = tuple(runs)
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


def _reject_json_constant(token):
    raise ValueError(f"non-standard JSON constant {token!r} is not permitted")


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
    polling_pages = fields.get("polling_pages")
    if polling_pages is not None:
        if not isinstance(polling_pages, list):
            raise ValueError(f"polling_pages must be a list, got {type(polling_pages).__name__}")
        parsed_polls = []
        for entry in polling_pages:
            if not isinstance(entry, dict):
                raise ValueError(f"poll page entry must be an object, got {type(entry).__name__}")
            parsed_polls.append(PollPage(**entry))
        fields["polling_pages"] = tuple(parsed_polls)
    return Observation(**fields)


def transcript(path):
    blob = json.loads(path.read_text(encoding="utf-8"), parse_constant=_reject_json_constant)
    if not isinstance(blob, dict) or not isinstance(blob.get("runs"), list):
        raise ValueError("transcript must be an object with a 'runs' list")
    runs = []
    for run in blob["runs"]:
        if not isinstance(run, dict) or not isinstance(run.get("observations"), list):
            raise ValueError("each transcript run must be an object with an 'observations' list")
        raw_priority = run.get("priority")
        if raw_priority is None:
            priority = None
        elif isinstance(raw_priority, list):
            parsed_priority = []
            for pair in raw_priority:
                if not isinstance(pair, dict):
                    raise ValueError(f"priority entry must be an object, got {type(pair).__name__}")
                parsed_priority.append(Priority(**pair))
            priority = tuple(parsed_priority)
        else:
            raise ValueError(f"priority must be a list or null, got {type(raw_priority).__name__}")
        runs.append(Run(
            run["run_id"],
            tuple(_observation(row) for row in run["observations"]),
            priority,
        ))
    return tuple(runs)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--fixtures", action="store_true", help="print the fictional report roster")
    action.add_argument("--observations", type=Path, help="check a captured JSON transcript")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--measurement-only", action="store_true", help="only check receipt and provider measurements")
    mode.add_argument("--require-queue-order", action="store_true", help="require ordering evidence on all public GETs")
    mode.add_argument("--source-chronology", nargs="?", const="*", metavar="FIXTURE",
                        help="check source timelines and optionally show one fixture's bounds on every GET")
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
        runs = transcript(args.observations)
        statistics, failures = check_campaign(runs)
        details = {}
        queue_order = "unevaluated"
        if args.source_chronology:
            planned = {f.key: f for f in fixtures()}
            if args.source_chronology != "*" and args.source_chronology not in planned:
                raise ValueError("unknown fixture for source chronology")
            chronologies, chrono_failures = ac5_chronology.resolve_campaign(runs, planned)
            summaries = [chronology.summary(run, args.source_chronology)
                         for run, chronology in zip(runs, chronologies)]
            failures.extend(chrono_failures)
            details["source_chronology"] = summaries
        elif not args.measurement_only and (args.require_queue_order or any(run.priority is not None for run in runs)):
            planned = {f.key: f for f in fixtures()}
            priority_runs = tuple(run for run in runs if run.priority is not None)
            priority_chronologies = (
                iter(ac5_chronology.resolve_campaign(priority_runs, planned)[0])
                if priority_runs else iter(())
            )
            ordering = []
            for run in runs:
                if run.priority is None:
                    ordering.append(f"{run.run_id}: unknown order, no recorded public pages")
                else:
                    reports = {row.intake_id: row.priority for row in run.observations
                               if _is_nonempty_stripped_str(row.intake_id)}
                    ordering.extend(check_priority(run, reports, chronology=next(priority_chronologies)))
            if ordering:
                queue_order = "unknown" if all("unknown order" in msg for msg in ordering) else "failed"
            else:
                queue_order = "observed pages passed" if not failures else "incomplete campaign"
            failures.extend(ordering)
    except (OSError, ValueError, TypeError, KeyError, json.JSONDecodeError) as error:
        parser.exit(2, f"Invalid AC-5 transcript: {error}\n")
    print(json.dumps({**details, "ruling": RULE, "statistics": statistics, "failures": failures,
                      "queue_order": queue_order, "approved_host_performance": "unevaluated"},
                     indent=2))
    return int(
        bool(failures)
        or any(s["missing_reads"] > 0 for s in details.get("source_chronology", ()))
    )


if __name__ == "__main__":
    raise SystemExit(main())
