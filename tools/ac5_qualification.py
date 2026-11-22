"""Measure fictional AC-5 receipt identity, visible landing and assigned provider conditions.

The five-second bound is checked per submitted report in the supplied transcript.
Page ordering can be checked when independent event observations accompany the pages.
Approved-host performance is unevaluated.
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
        if admissions[0] == "half_open":
            if activity.calls == 1 and admissions.count("half_open") == 1 and circuit.probe_reopened:
                return "recovery_probe_failed", None
            return "inconsistent", "the single timed-out recovery probe did not demonstrably reopen the circuit"
        if circuit.healthy_start:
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
    evidence: tuple
    prior_sources: dict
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
    provider_activity: ProviderActivity | None = field(default=None, kw_only=True)
    pipeline_causes: tuple[str, ...] | None = field(default=None, kw_only=True)
    circuit: CircuitEvidence | None = field(default=None, kw_only=True)
    native_refusals: int | None = field(default=None, kw_only=True)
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
    polling_pages: tuple[PollPage, ...] | None = None
    after_ns: int | None = None
    intake_card_id: str | None = None
    after_dispositions: tuple | None = None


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


def _grade_page(page, prefix, expected, compared, rank_pairs):
    """Read ranks in the order actually returned, including unrelated backlog.
    Check the fixture-specific rank only for the campaign receipts on this page.
    """
    failures = []
    seen = {}
    lowest = 0
    for report_id, rank in page:
        if (not isinstance(report_id, str) or not report_id or report_id in seen
                or type(rank) is not int or rank not in (1, 2, 3)):
            failures.append(f"{prefix}: invalid effective queue rank or receipt")
            continue
        seen[report_id] = rank
        if report_id in expected and rank != expected[report_id]:
            failures.append(f"{prefix}: expected effective rank {expected[report_id]} "
                            f"for {report_id}, observed {rank}")
        if rank < lowest:
            failures.append(f"{prefix}: priority inversion for {report_id} "
                            f"at rank {rank} behind rank {lowest}")
        lowest = max(lowest, rank)

    campaign = {key: rank for key, rank in seen.items()
                if key in expected and rank == expected[key]}
    ranks = set(campaign.values())
    if 3 in ranks:
        compared.update(key for key, rank in campaign.items() if rank < 3)
    rank_pairs.update((a, b) for a in ranks for b in ranks if a < b)
    return failures


def _fact(value):
    if not isinstance(value, (tuple, list)) or len(value) != 2:
        return None
    kind, event = value
    if kind == "pending" and event is None:
        return kind, None
    if kind in ("native_refusal", "outage") and isinstance(event, str) and event.strip():
        return kind, event
    return None


def _page_condition(bracket, final):
    """Independent append-only source reads bracket this particular GET."""
    if not isinstance(bracket, (tuple, list)) or len(bracket) != 2 or final is None:
        return None, "unavailable committed evidence"
    before, after = (_fact(item) for item in bracket)
    if before is None or after is None:
        return None, "unavailable committed evidence"
    # Several immutable refusal steps can commit for the same receipt.
    # Their UUIDs may differ while the obligation remains present throughout.
    if before[0] == after[0] and before[0] in ("pending", final[0]):
        return before[0], None
    if (before[0] == "pending" and after[0] == final[0]
            or before[0] == "outage" and after[0] == "native_refusal"):
        return None, "source commit overlapped the public page observation"
    return None, "independent source records disagree"


def _bind_events(values, owners, report_id):
    """One independently observed event cannot establish two receipts."""
    valid = True
    for value in values:
        fact = _fact(value)
        if fact and fact[1] and owners.setdefault(fact[1], report_id) != report_id:
            valid = False
    return valid


def _waiting_rank(value, fixture, previous, *, compressed=True):
    """Read a waiting receipt's source again on this page; later refusal can promote it."""
    stable = _fact(value) if compressed else None
    bracket = (stable, stable) if stable else value
    if not isinstance(bracket, (tuple, list)) or len(bracket) != 2:
        return None, previous, "unavailable committed evidence", ()
    before, after = (_fact(item) for item in bracket)
    if not before or not after:
        return None, previous, "unavailable committed evidence", bracket
    if (before[0] == "outage" and after[0] == "native_refusal" and previous[0] == "outage"):
        return None, after, "source commit overlapped the public page observation", bracket
    if before[0] == after[0] == "native_refusal":
        return 1, after, None, bracket
    if before[0] == after[0] == previous[0] == "outage":
        return fixture.effective_rank, after, None, bracket
    return None, previous, "independent source records disagree", bracket


def _disposition(row, *, visible):
    """The queue excludes these four committed card bases (0038)."""
    bounds = row.after_dispositions
    if not isinstance(bounds, (tuple, list)) or len(bounds) != 2:
        return None
    for fact in bounds:
        if (not isinstance(fact, (tuple, list)) or len(fact) != 4
                or not row.intake_card_id or tuple(fact[:2]) != (row.intake_id, row.intake_card_id)
                or not all(isinstance(value, str) and value for value in fact[2:])):
            return None
    terminal = ("resolved", "closed_unverified", "closed_not_campus", "merged")
    eligible = all(fact[2] not in terminal for fact in bounds)
    # A visible receipt has independent evidence of its owed rank. A change
    # between queue-eligible bases does not undo that public observation.
    if tuple(bounds[0]) != tuple(bounds[1]) and not (visible and eligible):
        return "overlap"
    return "active" if eligible else "terminal"


def check_priority(run, reports):
    failures = []
    compared = set()
    rank_pairs = set()
    pages = {}
    ranks_by_receipt = {}
    planned = {fixture.key: fixture for fixture in fixtures()}
    # Submissions are serial. Prior passes have finished by the next receipt.
    settled = {}
    source_owners = {}
    previous_finish = None
    for row in run.observations:
        prefix = f"{run.run_id}/{row.fixture_key}"
        if (type(row.arrival_ns) is not int or type(row.visible_ns) is not int
                or type(row.finished_ns) is not int or row.finished_ns < row.visible_ns
                or previous_finish is not None and row.arrival_ns < previous_finish):
            failures.append(f"{prefix}: unknown order, missing or overlapping receipt observation times")
        if type(row.finished_ns) is int:
            previous_finish = max(previous_finish or 0, row.finished_ns)
        fixture = planned.get(row.fixture_key)
        if fixture is None:
            failures.append(f"{prefix}: unknown fixture for queue ranking")
            continue
        if row.priority != fixture.priority:
            failures.append(f"{prefix}: expected {fixture.priority} input lane, observed {row.priority!r}")
        order, ranks = row.observed_queue, row.observed_ranks
        has_landing = (isinstance(order, (list, tuple)) and isinstance(ranks, (list, tuple))
                       and len(order) == len(ranks) and order.count(row.intake_id) == 1)
        if has_landing:
            pages[row.intake_id] = order
            ranks_by_receipt[row.intake_id] = ranks
        else:
            failures.append(f"{prefix}: missing or invalid first actionable queue page or ranks")
        final = _fact(row.final_evidence)
        required = "native_refusal" if fixture.group == "model_refusal" else "outage"
        if final is None or final[0] != required:
            failures.append(f"{prefix}: unknown order, missing assigned committed {required} record")
            final = None
        elif not _bind_events([final], source_owners, row.intake_id):
            failures.append(f"{prefix}: independent source record reused for different receipts")

        def grade_sample(page, bracket, prior_sources, *, poll=None, completed=False, earned=False):
            if (not isinstance(page, (tuple, list))
                    or not all(isinstance(entry, (tuple, list)) and len(entry) == 2 for entry in page)):
                failures.append(f"{prefix}: unknown order, missing or invalid public queue page")
                return False
            if len(page) > 200:
                failures.append(f"{prefix}: public queue page exceeds 200 rows")
                return False
            if not all(isinstance(entry[0], str) for entry in page):
                failures.append(f"{prefix}: invalid receipt on the public queue page")
                return False
            observed = {}
            for report_id, _ in page:
                if report_id not in settled:
                    continue
                earlier, earlier_fact = settled[report_id]
                value = prior_sources.get(report_id) if isinstance(prior_sources, dict) else None
                rank, latest, issue, records = _waiting_rank(value, earlier, earlier_fact)
                if not _bind_events(records, source_owners, report_id):
                    failures.append(f"{prefix}: independent source record reused for different receipts")
                if issue:
                    failures.append(f"{prefix}: unknown order for waiting {report_id}, {issue}")
                else:
                    observed[report_id] = rank
                settled[report_id] = (earlier, latest)
            own_ranks = [rank for report_id, rank in page if report_id == row.intake_id]
            verified_effective = False
            if poll is not None and (own_ranks or poll.current is not None):
                current = poll.current
                if (not own_ranks or not isinstance(current, (tuple, list)) or len(current) != 4
                        or tuple(current[:2]) != (row.intake_id, row.intake_card_id)
                        or not isinstance(current[2], str) or not current[2] or current[3] is not False):
                    failures.append(f"{prefix}: unknown order, earlier poll lacks a matching nonactionable receipt")
            if (own_ranks and poll is None) or completed:
                if isinstance(bracket, (tuple, list)) and not _bind_events(bracket, source_owners, row.intake_id):
                    failures.append(f"{prefix}: independent source record reused for different receipts")
                if completed and final is not None:
                    # This is now a waiting receipt too. A second provider step
                    # can promote it after its assigned pass has completed.
                    rank, latest, reason, records = _waiting_rank(bracket, fixture, final, compressed=False)
                    settled[row.intake_id] = (fixture, latest)
                    if len(records) == 2 and all(_fact(r) == ("pending", None) for r in records):
                        failures.append(f"{prefix}: missing committed condition on the post-pass page")
                    elif reason:
                        failures.append(f"{prefix}: unknown order, {reason}")
                    else:
                        observed[row.intake_id] = rank
                else:
                    relation, reason = _page_condition(bracket, final)
                    if reason:
                        failures.append(f"{prefix}: unknown order, {reason}")
                    elif own_ranks:
                        observed[row.intake_id] = (fixture.rank_before_floor if relation == "pending"
                                                   else fixture.effective_rank)
                        verified_effective = relation == required and own_ranks == [fixture.effective_rank]
            # The whole ranked page was public. On an early poll the current
            # receipt has yet to land; only earlier receipts have an actionable obligation.
            failures.extend(_grade_page(page, prefix, observed, compared, rank_pairs))
            if completed:
                disposition = _disposition(row, visible=bool(own_ranks))
                if disposition == "overlap":
                    failures.append(f"{prefix}: unknown order, card revision overlapped the post-pass page")
                elif not own_ranks and not (earned and disposition == "terminal"
                                           and observed.get(row.intake_id) == fixture.effective_rank):
                    failures.append(f"{prefix}: unknown order, missing post-pass receipt without a verified "
                                    "effective landing and a stable terminal disposition")
                elif own_ranks and disposition == "terminal":
                    failures.append(f"{prefix}: terminal receipt appeared on the post-pass queue page")
            return verified_effective

        last_at = row.arrival_ns
        if row.polling_pages is None:
            failures.append(f"{prefix}: unknown order, earlier queue polls were not recorded")
        for sample in row.polling_pages or ():
            end = row.visible_ns if has_landing else row.finished_ns
            if (type(sample.at_ns) is not int or type(last_at) is not int or type(end) is not int
                    or not last_at <= sample.at_ns <= end):
                failures.append(f"{prefix}: unknown order, polling time outside its observation window")
            last_at = sample.at_ns
            grade_sample(sample.page, sample.evidence, sample.prior_sources, poll=sample)
        effective_at_landing = False
        if has_landing:
            effective_at_landing = grade_sample(tuple(zip(order, ranks)), row.landing_evidence, row.prior_sources)
        if row.after_pass is not None:
            if (type(row.after_ns) is not int or type(row.visible_ns) is not int or type(row.finished_ns) is not int
                    or not row.visible_ns <= row.after_ns <= row.finished_ns):
                failures.append(f"{prefix}: unknown order, post-pass time outside its observation window")
            grade_sample(row.after_pass, row.after_evidence, row.after_prior_sources,
                         completed=True, earned=effective_at_landing)
        elif fixture.rank_before_floor != fixture.effective_rank:
            failures.append(f"{prefix}: unknown order, missing post-pass evidence for effective rank {fixture.effective_rank}")
        # Each following submission is made after this pass and its committed
        # source read. Only an independently observed final event carries forward.
        if final is not None:
            settled.setdefault(row.intake_id, (fixture, final))

    # The separate priority comparisons in existing transcripts quote the
    # priority report's first landing. Bind each quote to the same page.
    for pair in run.priority or ():
        order = pages.get(pair.priority_id)
        if (pair.kind not in {"tripwire", "lep"} or reports.get(pair.priority_id) != pair.kind
                or reports.get(pair.ordinary_id) != "ordinary" or order is None
                or not isinstance(pair.observed_queue, (list, tuple))
                or tuple(order) != tuple(pair.observed_queue) or order.count(pair.ordinary_id) != 1
                or ranks_by_receipt[pair.priority_id][order.index(pair.ordinary_id)] != 3):
            failures.append(f"{run.run_id}: invalid {pair.kind} priority comparison for {pair.priority_id}")
    missing_pairs = sorted({(1, 2), (1, 3), (2, 3)} - rank_pairs)
    if missing_pairs:
        failures.append(f"{run.run_id}: unknown order, no joint queue observation for rank pairs {missing_pairs}")
    for report_id, (fixture, _) in settled.items():
        if fixture.effective_rank < 3 and report_id not in compared:
            failures.append(f"{run.run_id}: unknown order, missing priority comparison for {report_id}")
    return failures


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
    circuit = data.get("circuit")
    if circuit is not None:
        data = {**data, "circuit": CircuitEvidence(**circuit)}
    if data.get("polling_pages") is not None:
        data = {**data, "polling_pages": tuple(PollPage(**p) for p in data["polling_pages"])}
    return Observation(**data)


def transcript(path):
    blob = json.loads(path.read_text(encoding="utf-8"))
    return tuple(Run(
        run["run_id"], tuple(_observation(row) for row in run["observations"]),
        None if run.get("priority") is None else tuple(Priority(**pair) for pair in run["priority"]),
    ) for run in blob["runs"])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--fixtures", action="store_true", help="print the fictional report roster")
    action.add_argument("--observations", type=Path, help="check a captured JSON transcript")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--measurement-only", action="store_true",
                      help="only grade receipt identity, landing time and assigned condition")
    mode.add_argument("--require-queue-order", action="store_true",
                        help="require committed-source and public-page ordering evidence for every run")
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
        queue_order = "unevaluated"
        if not args.measurement_only and (args.require_queue_order or any(run.priority is not None for run in runs)):
            ordering = []
            for run in runs:
                if run.priority is None:
                    ordering.append(f"{run.run_id}: unknown order, no recorded public pages")
                else:
                    reports = {row.intake_id: row.priority for row in run.observations}
                    ordering.extend(check_priority(run, reports))
            if ordering:
                queue_order = "unknown" if all("unknown order" in msg for msg in ordering) else "failed"
            else:
                queue_order = "observed pages passed" if not failures else "incomplete campaign"
            failures.extend(ordering)
    except (OSError, ValueError, TypeError, KeyError) as error:
        parser.exit(2, f"Invalid AC-5 transcript: {error}\n")
    print(json.dumps({"ruling": RULE, "statistics": statistics, "failures": failures,
                      "queue_order": queue_order, "approved_host_performance": "unevaluated"},
                     indent=2))
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
