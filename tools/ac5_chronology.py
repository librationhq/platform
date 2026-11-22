"""Independent source bounds for the GETs in a fictional AC-5 transcript."""
from dataclasses import dataclass

CONDITIONS = ("pending", "outage", "native_refusal")
_LEVEL = {kind: level for level, kind in enumerate(CONDITIONS)}


def fact(value):
    if not isinstance(value, (list, tuple)) or len(value) != 2:
        return None
    kind, event = value
    if kind == "pending" and event is None:
        return kind, None
    if kind in ("outage", "native_refusal") and isinstance(event, str) and event.strip():
        return kind, event
    return None


@dataclass(frozen=True, slots=True)
class Bounds:
    minimum: int
    maximum: int
    assigned_proven: bool
    missing_read: bool


def receipt_bounds(reads, assigned, *, completed_after):
    """Each entry is (page key, before, after). A None key is a private source read.
    Completion sets a forward floor. It cannot impose an upper bound on an earlier page.
    """
    lower = 0
    assigned_seen = False
    displaced = set()
    last_event = None
    pages = {}
    problems = set()

    def observe(item):
        nonlocal lower, assigned_seen, last_event
        if item is None:
            return
        kind, event = item
        level = _LEVEL[kind]
        if level < lower or event in displaced:
            problems.add("independent source records disagree")
        lower = max(lower, level)
        if last_event and event != last_event:
            displaced.add(last_event)
        last_event = event
        if assigned is not None and item == assigned:
            assigned_seen = True

    for index, (key, before, after) in enumerate(reads):
        if index == completed_after and assigned is not None:
            lower = max(lower, _LEVEL[assigned[0]])
            assigned_seen = True
        observe(before)
        if key is not None:
            pages[key] = Bounds(lower, 2, assigned_seen, before is None or after is None)
        observe(after)

    upper = 2
    for key, before, after in reversed(reads):
        if after:
            upper = min(upper, _LEVEL[after[0]])
        if key is not None:
            old = pages[key]
            pages[key] = Bounds(old.minimum, upper, old.assigned_proven, old.missing_read)
        if before:
            upper = min(upper, _LEVEL[before[0]])
    if problems:
        # Preserve an independent intake obligation even when this history is impossible.
        pages = {key: Bounds(0, 2, False, value.missing_read) for key, value in pages.items()}
    return pages, sorted(problems)


@dataclass
class Chronology:
    by_receipt: dict
    failures: list

    def summary(self, run, selection):
        receipt = next((row.intake_id for row in run.observations if row.fixture_key == selection), None)
        summary = {"run": run.run_id, "receipts": len(self.by_receipt), "observed_bounds": 0,
                   "uncertain_bounds": 0}
        for pages in self.by_receipt.values():
            summary["observed_bounds"] += len(pages)
            summary["uncertain_bounds"] += sum(b.minimum != b.maximum for b in pages.values())
        summary["status"] = ("incomplete or inconsistent" if self.failures else
                             "partially determined" if summary["uncertain_bounds"] else "determined")
        if selection and selection != "*":
            summary["pages"] = [{"fixture": run.observations[index].fixture_key, "phase": phase,
                                 "minimum": CONDITIONS[b.minimum], "maximum": CONDITIONS[b.maximum],
                                 "assigned_proven": b.assigned_proven}
                                for (index, phase), b in self.by_receipt.get(receipt, {}).items()]
        return summary


def resolve(run, planned):
    """Read serial receipt windows in order, keeping the before/GET/after order even on timestamp ties."""
    campaign_receipts = {row.intake_id for row in run.observations if isinstance(row.intake_id, str) and row.intake_id}
    timelines, completion, assignments, owners = {}, {}, {}, {}
    failures = []
    last_finish = None

    def record(value, report_id, prefix):
        item = fact(value)
        if value is not None and item is None:
            failures.append(f"{prefix}: unknown order, invalid committed source record")
        if item and item[1] and owners.setdefault(item[1], (report_id, item[0])) != (report_id, item[0]):
            failures.append(f"{prefix}: independent source record reused for different receipts or conditions")
        return item

    for i, row in enumerate(run.observations):
        report = row.intake_id
        prefix = f"{run.run_id}/{row.fixture_key}"
        if not isinstance(report, str) or not report or report in timelines:
            failures.append(f"{prefix}: unknown order, missing or repeated intake receipt")
            continue
        timelines[report] = []
        valid_times = (type(row.arrival_ns) is int and type(row.visible_ns) is int
                       and type(row.finished_ns) is int and 0 <= row.arrival_ns <= row.visible_ns <= row.finished_ns
                       and (last_finish is None or row.arrival_ns >= last_finish))
        if not valid_times:
            failures.append(f"{prefix}: unknown order, missing or overlapping receipt observation times")
        if type(row.finished_ns) is int:
            last_finish = max(last_finish or 0, row.finished_ns)

        def sample(phase, ids, evidence, prior):
            key = i, phase
            def add(report_id, value, *, waiting=False):
                if waiting and fact(value):
                    value = (value, value)
                if value is None:
                    value = (None, None)
                if not isinstance(value, (tuple, list)) or len(value) != 2:
                    failures.append(f"{prefix}: unknown order, invalid source bracket")
                    value = (None, None)
                left, right = (record(x, report_id, prefix) for x in value)
                timelines[report_id].append((key, left, right))
            add(report, evidence)
            for prior_id in dict.fromkeys(ids):
                if prior_id == report:
                    continue
                if prior_id in timelines:
                    add(prior_id, prior.get(prior_id) if isinstance(prior, dict) else None, waiting=True)
                elif prior_id in campaign_receipts:
                    page_name = f"poll {phase + 1}" if isinstance(phase, int) else phase
                    failures.append(f"{prefix}: {page_name} page shows campaign receipt {prior_id} before its intake")

        def page_ids(page):
            if (not isinstance(page, (list, tuple)) or
                    not all(isinstance(pair, (list, tuple)) and len(pair) == 2
                            and isinstance(pair[0], str) for pair in page)):
                failures.append(f"{prefix}: unknown order, missing or invalid public queue page")
                return ()
            return [pair[0] for pair in page]

        last = row.arrival_ns
        if row.polling_pages is None:
            failures.append(f"{prefix}: unknown order, earlier queue polls were not recorded")
        for j, poll in enumerate(row.polling_pages or ()):
            if (type(poll.at_ns) is not int or type(last) is not int or type(row.visible_ns) is not int
                    or not last <= poll.at_ns <= row.visible_ns):
                failures.append(f"{prefix}: unknown order, polling time outside its observation window")
            last = poll.at_ns
            sample(j, page_ids(poll.page), poll.evidence, poll.prior_sources)
        ids = row.observed_queue
        if not isinstance(ids, (list, tuple)) or not all(isinstance(key, str) for key in ids) or ids.count(report) != 1:
            failures.append(f"{prefix}: unknown order, missing or invalid first actionable queue page")
            ids = ()
        sample("landing", ids, row.landing_evidence, row.prior_sources)

        fixture = planned.get(row.fixture_key)
        required = "native_refusal" if fixture and fixture.group == "model_refusal" else "outage"
        assigned = record(row.assigned_evidence, report, prefix)
        if assigned is None or assigned[0] != required:
            failures.append(f"{prefix}: unknown order, missing assigned committed {required} record")
            assigned = None
        assignments[report] = assigned
        completion[report] = len(timelines[report])
        # This independent private lookup happens after the pass returns, before the
        # post-pass GET. It supplies a bound, never a displayed rank or a public page.
        final = record(row.final_evidence, report, prefix)
        timelines[report].append((None, final, final))
        if row.after_pass is not None:
            if not valid_times or type(row.after_ns) is not int or not row.visible_ns <= row.after_ns <= row.finished_ns:
                failures.append(f"{prefix}: unknown order, post-pass time outside its observation window")
            sample("after", page_ids(row.after_pass), row.after_evidence, row.after_prior_sources)

    by_receipt = {}
    for report, reads in timelines.items():
        pages, problems = receipt_bounds(reads, assignments[report], completed_after=completion[report])
        by_receipt[report] = pages
        failures.extend(f"{run.run_id}: unknown order for {report}, {p}" for p in problems)
    return Chronology(by_receipt, list(dict.fromkeys(failures)))
