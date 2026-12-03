"""Independent source bounds for the GETs in a fictional AC-5 transcript."""
from __future__ import annotations

import argparse
from collections.abc import Iterable, Mapping, Set as AbstractSet
from dataclasses import dataclass
import json
from pathlib import Path

CONDITIONS = ("pending", "outage", "native_refusal")
_LEVEL = {kind: level for level, kind in enumerate(CONDITIONS)}


def fact(value: object) -> tuple[str, str | None] | None:
    """Validate and normalize a committed source fact to `(kind, event_id_or_None)`."""
    if not isinstance(value, (list, tuple)) or len(value) != 2:
        return None
    kind, event = value
    if not isinstance(kind, str):
        return None
    if kind == "pending" and event is None:
        return kind, None
    if (
        kind in ("outage", "native_refusal")
        and isinstance(event, str)
        and bool(event.strip())
        and event == event.strip()
    ):
        return kind, event
    return None


@dataclass(frozen=True, slots=True)
class Bounds:
    minimum: int
    maximum: int
    assigned_proven: bool
    missing_read: bool


@dataclass(frozen=True)
class PollPage:
    at_ns: int
    page: tuple | None
    evidence: tuple | None
    prior_sources: dict | None
    current: tuple | None = None


@dataclass(frozen=True)
class ChronologyObservation:
    fixture_key: str
    intake_id: str
    arrival_ns: int
    visible_ns: int
    finished_ns: int
    polling_pages: tuple[PollPage, ...] | None
    observed_queue: tuple[str, ...] | None
    landing_evidence: tuple | None
    prior_sources: dict | None
    assigned_evidence: tuple[str, str] | None
    final_evidence: tuple[str, str | None] | None
    after_pass: tuple[tuple[str, int], ...] | None = None
    after_ns: int | None = None
    after_evidence: tuple | None = None
    after_prior_sources: dict | None = None


@dataclass(frozen=True)
class ChronologyRun:
    run_id: str
    observations: tuple[ChronologyObservation, ...]


def _is_hashable(value: object) -> bool:
    try:
        hash(value)
    except TypeError:
        return False
    return True


def _is_nonempty_stripped_str(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip()) and value == value.strip()


def receipt_bounds(reads, assigned, *, completed_after):
    """Each entry is (page key, before, after). A None key is a private source read.
    Completion sets a forward floor. It cannot impose an upper bound on an earlier page.
    """
    problems: set[str] = set()
    pages: dict = {}

    if (
        isinstance(reads, (str, bytes, bytearray, memoryview, Mapping, AbstractSet))
        or not isinstance(reads, Iterable)
    ):
        return {}, ["invalid receipt reads sequence"]
    raw_reads = tuple(reads)

    norm_assigned = None
    if assigned is not None:
        norm_assigned = fact(assigned)
        if norm_assigned is None or norm_assigned[0] == "pending":
            problems.add("invalid assigned source record")
            norm_assigned = None

    if type(completed_after) is not int or not (0 <= completed_after <= len(raw_reads)):
        problems.add("invalid completion boundary")
        valid_completed_after = None
    else:
        valid_completed_after = completed_after

    normalized: list[tuple[object, tuple[str, str | None] | None, tuple[str, str | None] | None]] = []
    seen_keys: set = set()
    for entry in raw_reads:
        if not isinstance(entry, (tuple, list)) or len(entry) != 3:
            problems.add("invalid receipt read entry")
            continue
        key, raw_before, raw_after = entry
        if key is not None:
            if not _is_hashable(key):
                problems.add("invalid page key in receipt reads")
                key = None
            elif key in seen_keys:
                problems.add("duplicate page key in receipt reads")
            else:
                seen_keys.add(key)
        before = fact(raw_before) if raw_before is not None else None
        if raw_before is not None and before is None:
            problems.add("invalid committed source record")
        after = fact(raw_after) if raw_after is not None else None
        if raw_after is not None and after is None:
            problems.add("invalid committed source record")
        normalized.append((key, before, after))

    lower = 0
    assigned_seen = False
    displaced: set[str] = set()
    last_event: str | None = None
    event_kinds: dict[str, str] = {}
    norm_assigned_ci = (
        (norm_assigned[0], norm_assigned[1].casefold())
        if norm_assigned is not None and norm_assigned[1] is not None
        else None
    )
    if norm_assigned_ci is not None:
        event_kinds[norm_assigned_ci[1]] = norm_assigned_ci[0]

    def observe(item):
        nonlocal lower, assigned_seen, last_event
        if item is None:
            return
        kind, event = item
        level = _LEVEL[kind]
        event_ci = event.casefold() if event is not None else None
        if event_ci is not None:
            prev_kind = event_kinds.setdefault(event_ci, kind)
            if prev_kind != kind:
                problems.add("independent source records disagree")
        if level < lower or (event_ci is not None and event_ci in displaced):
            problems.add("independent source records disagree")
        lower = max(lower, level)
        if last_event is not None and event_ci != last_event:
            displaced.add(last_event)
        last_event = event_ci
        if norm_assigned_ci is not None and event_ci is not None and (kind, event_ci) == norm_assigned_ci:
            assigned_seen = True

    for index, (key, before, after) in enumerate(normalized):
        if valid_completed_after is not None and index == valid_completed_after and norm_assigned is not None:
            lower = max(lower, _LEVEL[norm_assigned[0]])
            assigned_seen = True
        observe(before)
        if key is not None and key not in pages:
            pages[key] = Bounds(lower, 2, assigned_seen, before is None or after is None)
        observe(after)

    upper = 2
    seen_rev: set = set()
    for key, before, after in reversed(normalized):
        if after is not None:
            upper = min(upper, _LEVEL[after[0]])
        if key is not None and key in pages and key not in seen_rev:
            seen_rev.add(key)
            old = pages[key]
            if old.minimum > upper:
                problems.add("independent source records disagree")
            pages[key] = Bounds(old.minimum, upper, old.assigned_proven, old.missing_read)
        if before is not None:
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
        observations = getattr(run, "observations", ())
        if not isinstance(observations, (list, tuple)):
            observations = ()
        receipt = next(
            (getattr(row, "intake_id", None) for row in observations if getattr(row, "fixture_key", None) == selection),
            None,
        )
        summary = {
            "run": getattr(run, "run_id", None),
            "receipts": len(self.by_receipt),
            "observed_bounds": 0,
            "uncertain_bounds": 0,
            "missing_reads": 0,
        }
        for pages in self.by_receipt.values():
            summary["observed_bounds"] += len(pages)
            summary["uncertain_bounds"] += sum(b.minimum != b.maximum for b in pages.values())
            summary["missing_reads"] += sum(b.missing_read for b in pages.values())
        summary["status"] = (
            "incomplete or inconsistent"
            if (self.failures or summary["missing_reads"])
            else "partially determined"
            if summary["uncertain_bounds"]
            else "determined"
        )
        if selection and selection != "*":
            pages_out = []
            receipt_pages = self.by_receipt.get(receipt, {}) if isinstance(receipt, str) else {}
            for (index, phase), b in receipt_pages.items():
                if type(index) is int and 0 <= index < len(observations):
                    fixture_key = getattr(observations[index], "fixture_key", None)
                else:
                    fixture_key = None
                pages_out.append({
                    "fixture": fixture_key,
                    "phase": phase,
                    "minimum": CONDITIONS[b.minimum],
                    "maximum": CONDITIONS[b.maximum],
                    "assigned_proven": b.assigned_proven,
                })
            summary["pages"] = pages_out
        return summary


def resolve(
    run,
    planned,
    *,
    known_receipts_ci: set[str] | frozenset[str] | None = None,
    shared_owners: dict[str, tuple[object, str, str]] | None = None,
    seen_receipts_ci: set[str] | None = None,
    run_tag: object = 0,
):
    """Read serial receipt windows in order, keeping the before/GET/after order even on timestamp ties."""
    run_id = getattr(run, "run_id", None)
    observations = getattr(run, "observations", None)
    if not _is_nonempty_stripped_str(run_id):
        return Chronology({}, ["unknown order, missing or invalid run_id"])
    if not isinstance(observations, (list, tuple)) or not observations:
        return Chronology({}, [f"{run_id}: unknown order, missing or empty receipt observations"])
    if not isinstance(planned, dict):
        return Chronology({}, [f"{run_id}: unknown order, invalid planned fixture map"])

    campaign_receipts = {
        row.intake_id
        for row in observations
        if hasattr(row, "intake_id") and _is_nonempty_stripped_str(row.intake_id)
    }
    campaign_receipts_ci = {r.casefold() for r in campaign_receipts}
    if known_receipts_ci is not None:
        campaign_receipts_ci |= set(known_receipts_ci)
    timelines: dict[str, list] = {}
    timelines_ci: set[str] = set()
    completion: dict[str, int] = {}
    assignments: dict[str, tuple[str, str | None] | None] = {}
    owners: dict[str, tuple[object, str, str]] = shared_owners if shared_owners is not None else {}
    seen_fixtures: set[str] = set()
    failures: list[str] = []
    last_finish: int | None = None

    def record(value, report_id, prefix):
        item = fact(value)
        if value is not None and item is None:
            failures.append(f"{prefix}: unknown order, invalid committed source record")
        if item and item[1]:
            ev_ci = item[1].casefold()
            owner = (run_tag, report_id.casefold(), item[0])
            if owners.setdefault(ev_ci, owner) != owner:
                failures.append(f"{prefix}: independent source record reused for different receipts or conditions")
        return item

    for i, row in enumerate(observations):
        fixture_key = getattr(row, "fixture_key", None)
        report = getattr(row, "intake_id", None)
        prefix = f"{run_id}/{fixture_key}"
        if not _is_nonempty_stripped_str(fixture_key) or fixture_key not in planned:
            failures.append(f"{prefix}: unknown order, unknown or invalid fixture key")
        elif fixture_key in seen_fixtures:
            failures.append(f"{prefix}: unknown order, repeated fixture key")
        else:
            seen_fixtures.add(fixture_key)

        if not _is_nonempty_stripped_str(report) or report in timelines or report.casefold() in timelines_ci:
            failures.append(f"{prefix}: unknown order, missing or repeated intake receipt")
            continue
        report_ci = report.casefold()
        if seen_receipts_ci is not None:
            if report_ci in seen_receipts_ci:
                failures.append(f"{prefix}: unknown order, replayed intake receipt across runs")
            else:
                seen_receipts_ci.add(report_ci)
        timelines[report] = []
        timelines_ci.add(report_ci)

        arrival_ns = getattr(row, "arrival_ns", None)
        visible_ns = getattr(row, "visible_ns", None)
        finished_ns = getattr(row, "finished_ns", None)
        valid_times = (
            type(arrival_ns) is int
            and type(visible_ns) is int
            and type(finished_ns) is int
            and 0 <= arrival_ns <= visible_ns <= finished_ns
            and (last_finish is None or arrival_ns >= last_finish)
        )
        if not valid_times:
            failures.append(f"{prefix}: unknown order, missing or overlapping receipt observation times")
        if type(finished_ns) is int and finished_ns >= 0:
            last_finish = finished_ns if last_finish is None else max(last_finish, finished_ns)

        def sample(phase, ids, evidence, prior):
            key = (i, phase)
            page_name = f"poll {phase + 1}" if isinstance(phase, int) else phase
            ids_set = set(ids)
            if prior is not None and not isinstance(prior, dict):
                failures.append(f"{prefix}: unknown order, invalid prior sources map")
                prior_map: dict = {}
            else:
                prior_map = prior or {}
                seen_prior_ci: set[str] = set()
                for k, val in prior_map.items():
                    if not _is_nonempty_stripped_str(k):
                        failures.append(f"{prefix}: unknown order, invalid prior source receipt key")
                        continue
                    k_ci = k.casefold()
                    if k_ci in seen_prior_ci:
                        failures.append(f"{prefix}: unknown order, duplicate prior source receipt key {k}")
                        continue
                    seen_prior_ci.add(k_ci)
                    if k_ci == report_ci:
                        failures.append(f"{prefix}: {page_name} prior_sources cannot reference current receipt {k}")
                    elif k_ci in campaign_receipts_ci:
                        if k_ci not in timelines_ci:
                            failures.append(f"{prefix}: {page_name} prior_sources references campaign receipt {k} before its intake")
                        elif k not in timelines:
                            failures.append(f"{prefix}: {page_name} prior_sources uses case-mismatched campaign receipt {k}")
                        elif k not in ids_set:
                            failures.append(f"{prefix}: {page_name} prior_sources references receipt {k} absent from page")
                    elif k not in ids_set:
                        failures.append(f"{prefix}: {page_name} prior_sources references receipt {k} absent from page")
                    if fact(val) is not None:
                        record(val, k, prefix)
                        failures.append(f"{prefix}: unknown order, single source read cannot bracket {page_name} for {k}")
                    elif isinstance(val, (tuple, list)) and len(val) == 2:
                        for side in val:
                            record(side, k, prefix)
                    elif val is not None:
                        failures.append(f"{prefix}: unknown order, invalid prior source bracket for {k}")

            def add(report_id, value):
                if value is None:
                    value = (None, None)
                elif fact(value) is not None:
                    record(value, report_id, prefix)
                    failures.append(f"{prefix}: unknown order, single source read cannot bracket {page_name} for {report_id}")
                    value = (None, None)
                elif not isinstance(value, (tuple, list)) or len(value) != 2:
                    failures.append(f"{prefix}: unknown order, invalid source bracket")
                    value = (None, None)
                left, right = (record(x, report_id, prefix) for x in value)
                timelines[report_id].append((key, left, right))

            add(report, evidence)
            for prior_id in dict.fromkeys(ids):
                if prior_id == report:
                    continue
                if prior_id in timelines:
                    add(prior_id, prior_map.get(prior_id))
                elif prior_id.casefold() in timelines_ci:
                    failures.append(f"{prefix}: {page_name} page uses case-mismatched campaign receipt {prior_id}")
                elif prior_id.casefold() in campaign_receipts_ci:
                    failures.append(f"{prefix}: {page_name} page shows campaign receipt {prior_id} before its intake")

        def page_ids(page):
            if (
                not isinstance(page, (list, tuple))
                or not all(
                    isinstance(pair, (list, tuple))
                    and len(pair) == 2
                    and _is_nonempty_stripped_str(pair[0])
                    and type(pair[1]) is int
                    and pair[1] > 0
                    for pair in page
                )
            ):
                failures.append(f"{prefix}: unknown order, missing or invalid public queue page")
                return ()
            extracted = [pair[0] for pair in page]
            if len(extracted) != len({item.casefold() for item in extracted}):
                failures.append(f"{prefix}: unknown order, duplicate receipt in public queue page")
            return extracted

        last = arrival_ns if (type(arrival_ns) is int and arrival_ns >= 0) else None
        polling_pages = getattr(row, "polling_pages", None)
        if polling_pages is None:
            failures.append(f"{prefix}: unknown order, earlier queue polls were not recorded")
            polls: tuple = ()
        elif not isinstance(polling_pages, (list, tuple)):
            failures.append(f"{prefix}: unknown order, invalid polling pages sequence")
            polls = ()
        else:
            polls = tuple(polling_pages)

        for j, poll in enumerate(polls):
            if not all(hasattr(poll, attr) for attr in ("at_ns", "page", "evidence", "prior_sources")):
                failures.append(f"{prefix}: unknown order, malformed poll page entry")
                continue
            at_ns = poll.at_ns
            if (
                type(at_ns) is not int
                or last is None
                or type(visible_ns) is not int
                or not (last <= at_ns <= visible_ns)
            ):
                failures.append(f"{prefix}: unknown order, polling time outside its observation window")
            else:
                last = at_ns
            sample(j, page_ids(poll.page), poll.evidence, poll.prior_sources)

        ids = getattr(row, "observed_queue", None)
        if (
            not isinstance(ids, (list, tuple))
            or not all(_is_nonempty_stripped_str(k) for k in ids)
            or len(ids) != len({k.casefold() for k in ids})
            or ids.count(report) != 1
        ):
            failures.append(f"{prefix}: unknown order, missing or invalid first actionable queue page")
            ids = ()
        sample("landing", ids, getattr(row, "landing_evidence", None), getattr(row, "prior_sources", None))

        fixture = planned.get(fixture_key) if _is_nonempty_stripped_str(fixture_key) else None
        required = "native_refusal" if fixture is not None and getattr(fixture, "group", None) == "model_refusal" else "outage"
        assigned = record(getattr(row, "assigned_evidence", None), report, prefix)
        if assigned is None or assigned[0] != required:
            failures.append(f"{prefix}: unknown order, missing assigned committed {required} record")
            assigned = None
        assignments[report] = assigned
        completion[report] = len(timelines[report])
        # This independent private lookup happens after the pass returns, before the
        # post-pass GET. It supplies a bound, never a displayed rank or a public page.
        final = record(getattr(row, "final_evidence", None), report, prefix)
        timelines[report].append((None, final, final))

        after_pass = getattr(row, "after_pass", None)
        after_ns = getattr(row, "after_ns", None)
        after_evidence = getattr(row, "after_evidence", None)
        after_prior_sources = getattr(row, "after_prior_sources", None)
        if after_pass is not None:
            if not valid_times or type(after_ns) is not int or not (visible_ns <= after_ns <= finished_ns):
                failures.append(f"{prefix}: unknown order, post-pass time outside its observation window")
            sample("after", page_ids(after_pass), after_evidence, after_prior_sources)
        elif after_ns is not None or after_evidence is not None or after_prior_sources is not None:
            failures.append(f"{prefix}: unknown order, post-pass evidence without a post-pass queue page")

    by_receipt = {}
    for report, reads in timelines.items():
        pages, problems = receipt_bounds(reads, assignments[report], completed_after=completion[report])
        by_receipt[report] = pages
        failures.extend(f"{run_id}: unknown order for {report}, {p}" for p in problems)
    return Chronology(by_receipt, list(dict.fromkeys(failures)))


def _tuple_evidence(value: object) -> object:
    if isinstance(value, list):
        return tuple(tuple(item) if isinstance(item, list) else item for item in value)
    return value


def _load_poll_page(data: object) -> PollPage:
    if not isinstance(data, dict):
        raise ValueError(f"poll page entry must be an object, got {type(data).__name__}")
    allowed = {"at_ns", "page", "evidence", "prior_sources", "current"}
    unknown = set(data) - allowed
    if unknown:
        raise ValueError(f"unexpected poll page field(s): {sorted(unknown)}")
    for req in ("at_ns", "page", "evidence", "prior_sources"):
        if req not in data:
            raise ValueError(f"poll page entry missing required field {req!r}")
    return PollPage(
        at_ns=data["at_ns"],
        page=tuple(tuple(p) if isinstance(p, list) else p for p in data["page"])
        if isinstance(data["page"], list) else data["page"],
        evidence=_tuple_evidence(data["evidence"]),
        prior_sources=data["prior_sources"],
        current=tuple(data["current"]) if isinstance(data.get("current"), list) else data.get("current"),
    )


def _load_observation(data: object) -> ChronologyObservation:
    if not isinstance(data, dict):
        raise ValueError(f"observation entry must be an object, got {type(data).__name__}")
    raw_polls = data.get("polling_pages")
    if raw_polls is None:
        polls = None
    elif isinstance(raw_polls, list):
        polls = tuple(_load_poll_page(p) for p in raw_polls)
    else:
        polls = raw_polls
    raw_after = data.get("after_pass")
    after_pass = (
        tuple(tuple(p) if isinstance(p, list) else p for p in raw_after)
        if isinstance(raw_after, list) else raw_after
    )
    raw_queue = data.get("observed_queue")
    observed_queue = tuple(raw_queue) if isinstance(raw_queue, list) else raw_queue
    return ChronologyObservation(
        fixture_key=data.get("fixture_key"),
        intake_id=data.get("intake_id"),
        arrival_ns=data.get("arrival_ns"),
        visible_ns=data.get("visible_ns"),
        finished_ns=data.get("finished_ns"),
        polling_pages=polls,
        observed_queue=observed_queue,
        landing_evidence=_tuple_evidence(data.get("landing_evidence")),
        prior_sources=data.get("prior_sources"),
        assigned_evidence=_tuple_evidence(data.get("assigned_evidence")),
        final_evidence=_tuple_evidence(data.get("final_evidence")),
        after_pass=after_pass,
        after_ns=data.get("after_ns"),
        after_evidence=_tuple_evidence(data.get("after_evidence")),
        after_prior_sources=data.get("after_prior_sources"),
    )


def _reject_json_constant(token: str):
    raise ValueError(f"non-standard JSON constant {token!r} is not permitted")


def load_transcript(path: Path) -> tuple[ChronologyRun, ...]:
    blob = json.loads(Path(path).read_text(encoding="utf-8"), parse_constant=_reject_json_constant)
    if not isinstance(blob, dict) or not isinstance(blob.get("runs"), list) or not blob["runs"]:
        raise ValueError("transcript must be an object with a non-empty 'runs' list")
    runs: list[ChronologyRun] = []
    for run in blob["runs"]:
        if not isinstance(run, dict) or not isinstance(run.get("observations"), list):
            raise ValueError("each transcript run must be an object with an 'observations' list")
        runs.append(ChronologyRun(
            run_id=run.get("run_id"),
            observations=tuple(_load_observation(row) for row in run["observations"]),
        ))
    return tuple(runs)


def resolve_campaign(runs, planned) -> tuple[list[Chronology], list[str]]:
    """Resolve all runs in a transcript, enforcing cross-run receipt and event uniqueness."""
    if (
        isinstance(runs, (str, bytes, bytearray, memoryview, Mapping, AbstractSet))
        or not isinstance(runs, Iterable)
    ):
        return [], ["unknown order, missing or invalid runs sequence"]
    runs = tuple(runs)
    if not runs:
        return [], ["unknown order, missing or empty runs sequence"]
    all_receipts_ci = {
        row.intake_id.casefold()
        for run in runs
        if isinstance(getattr(run, "observations", None), (list, tuple))
        for row in run.observations
        if _is_nonempty_stripped_str(getattr(row, "intake_id", None))
    }
    seen_run_ids: set[str] = set()
    seen_receipts_ci: set[str] = set()
    shared_owners: dict[str, tuple[object, str, str]] = {}
    chronologies: list[Chronology] = []
    all_failures: list[str] = []
    for run_index, run in enumerate(runs):
        run_failures: list[str] = []
        run_id = getattr(run, "run_id", None)
        if _is_nonempty_stripped_str(run_id):
            ci = run_id.casefold()
            if ci in seen_run_ids:
                run_failures.append(f"{run_id}: duplicate run_id in transcript")
            seen_run_ids.add(ci)
        chronology = resolve(
            run,
            planned,
            known_receipts_ci=all_receipts_ci,
            shared_owners=shared_owners,
            seen_receipts_ci=seen_receipts_ci,
            run_tag=run_index,
        )
        if run_failures:
            chronology = Chronology(
                chronology.by_receipt,
                list(dict.fromkeys([*run_failures, *chronology.failures])),
            )
        chronologies.append(chronology)
        all_failures.extend(chronology.failures)
    return chronologies, list(dict.fromkeys(all_failures))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--observations", type=Path, required=True, help="captured JSON chronology transcript")
    parser.add_argument(
        "--source-chronology",
        nargs="?",
        const="*",
        default="*",
        metavar="FIXTURE",
        help="show source bounds across all receipts or for one named fixture",
    )
    args = parser.parse_args(argv)
    if __package__:
        from . import ac5_qualification
    else:
        import ac5_qualification
    planned = {fixture.key: fixture for fixture in ac5_qualification.fixtures()}
    selection = args.source_chronology
    if selection != "*" and selection not in planned:
        parser.exit(2, f"Invalid AC-5 chronology selection: unknown fixture {selection!r}\n")
    try:
        runs = load_transcript(args.observations)
    except (OSError, ValueError, TypeError, json.JSONDecodeError) as error:
        parser.exit(2, f"Invalid AC-5 transcript: {error}\n")
    chronologies, failures = resolve_campaign(runs, planned)
    summaries = [chronology.summary(run, selection) for run, chronology in zip(runs, chronologies)]
    print(json.dumps({
        "source_chronology": summaries,
        "failures": failures,
        "queue_order": "unevaluated",
        "approved_host_performance": "unevaluated",
    }, indent=2))
    return int(bool(failures) or any(s["missing_reads"] > 0 for s in summaries))


if __name__ == "__main__":
    raise SystemExit(main())
