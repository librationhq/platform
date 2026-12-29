"""Fictional acceptance cases run through the offline public command."""

import argparse
from copy import deepcopy
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

HANG = 60  # seconds that end a child which hangs; no answer depends on them
ROOT = Path(__file__).resolve().parent
READER = ROOT.parent / "runner_shadow.py"
ENTRY = ROOT / "slot_records.py"
EXPORT = ROOT / "collect.py"
REPO = {"full_name": "librationhq/platform"}
CALLER = ".github/workflows/runner-shadow.yml"
CALLEE = "librationhq/platform/.github/workflows/runner-guest-jobs.yml@" + "c" * 40
FIXTURE = "a" * 40
BRANCH_SHA = "b" * 40
RUNNER = {"id": 57, "name": "fictional-slot", "group_id": 23, "group_name": "fictional-group", "label": "fictional-guest"}
BASE = datetime(2026, 1, 1, tzinfo=timezone.utc)
STAGE, CHECKOUT, SUITE, TEARDOWN = ("Stage the approved source", "Record checked-out commit",
                                   "One job of the suite", "Tear down the guest")
CHECKOUT_STEP, SUITE_STEP = 2, 3


def at(seconds):
    return (BASE + timedelta(seconds=seconds)).strftime("%Y-%m-%dT%H:%M:%SZ")


def run(run_id, attempt=1):
    return {"id": run_id, "workflow_id": 311, "path": CALLER, "repository": REPO, "run_attempt": attempt,
            "status": "completed", "conclusion": "cancelled", "event": "pull_request", "head_sha": BRANCH_SHA,
            "referenced_workflows": [{"path": CALLEE, "sha": CALLEE.rsplit("@", 1)[1]}]}


def job(run_id, job_id, role, start, end, *, attempt=1, scoped=True, conclusion="success"):
    slot = {"runner_id": 57, "runner_name": "fictional-slot", "runner_group_id": 23,
            "runner_group_name": "fictional-group", "labels": ["fictional-guest"]}
    hosted = {"runner_id": 900 + job_id, "runner_name": f"GitHub Actions {900 + job_id}", "runner_group_id": 0,
              "runner_group_name": "GitHub Actions", "labels": ["ubuntu-latest"]}
    steps = [{"name": name, "number": number, "status": "completed", "conclusion": conclusion}
             for number, name in enumerate((STAGE, CHECKOUT, SUITE, TEARDOWN), 1)] if scoped else []
    return dict(slot if scoped else hosted, id=job_id, run_id=run_id, run_attempt=attempt, name=f"shadow / {role}",
                status="completed", conclusion=conclusion, created_at=at(start - 1), started_at=at(start),
                completed_at=at(end), steps=steps)


def add_attempt(sweep, run_id, attempt, jobs):
    sweep["attempts"].append({"run": run(run_id, attempt), "jobs": {"total_count": len(jobs), "jobs": jobs}})
    listed = sweep["runs"]["workflow_runs"]
    for index, row in enumerate(listed):
        if row["id"] == run_id and row["run_attempt"] < attempt:
            listed[index] = run(run_id, attempt)
            break
    else:
        listed.append(run(run_id, attempt))
    sweep["runs"]["total_count"] = len(listed)


def fixture():
    targets = [{"run_id": 601, "attempt": 1, "job_id": 101, "shard": 1},
               {"run_id": 603, "attempt": 1, "job_id": 201, "shard": 2}]
    policy = {"window": {"start": at(0), "end": at(200)}, "workflow_id": 311, "callee": CALLEE,
              "runner": RUNNER, "targets": targets,
              "fixture": {"checkout": FIXTURE, "module": "test_slot_marker", "tests": 1}}
    sweep = {"observed_from": at(201), "observed_to": at(204),
             "runs": {"total_count": 0, "workflow_runs": []}, "attempts": []}
    add_attempt(sweep, 601, 1, [job(601, 100, "admission", 2, 4, scoped=False),
                                 job(601, 101, "suite 1 of 8", 10, 20)])
    add_attempt(sweep, 602, 1, [job(602, 150, "admission", 24, 30, scoped=False)])
    add_attempt(sweep, 603, 1, [job(603, 200, "admission", 25, 35, scoped=False),
                                 job(603, 201, "suite 2 of 8", 40, 50), job(603, 202, "fixed", 60, 80)])
    names = [f"suite {shard} of 8" for shard in range(1, 9)] + ["fixed"]
    sequence = 0
    for entry in (sweep["attempts"][0], sweep["attempts"][2]):
        run_id = entry["run"]["id"]
        entry["run"]["conclusion"] = "success"
        next(row for row in sweep["runs"]["workflow_runs"] if row["id"] == run_id)["conclusion"] = "success"
        jobs = entry["jobs"]["jobs"]
        observed = {row["name"] for row in jobs}
        for name in names:
            if f"shadow / {name}" not in observed:
                start = 90 + 4 * sequence
                jobs.append(job(run_id, 400 + sequence, name, start, start + 2))
                sequence += 1
        entry["jobs"]["total_count"] = len(jobs)
    return deepcopy(policy), deepcopy(sweep)


def write(path, lines):
    path.write_text("".join(f"{at(100)} {line}\n" for line in lines), encoding="utf-8")


def suite(shard, module, *, worker=1):
    modules = [module, "test_fictional_other"]
    if worker == 2:
        modules.reverse()
    return [*(f"suite: job {shard} of 8, process {w} of 2: 1 modules: {name}" for w, name in enumerate(modules, 1)),
            *(f"[{worker}] {line}" for worker in (1, 2) for line in ("-" * 70, "Ran 1 test in 0.001s", "OK")),
            *(f"ROAD-SECONDS\t{name}\t0.0\t1" for name in modules),
            f"ROAD-SUITE job={shard}/8 processes=2 modules=2 tests=2 seconds=0 exits=0,0 ok"]


class SlotRecords(unittest.TestCase):
    def invoke(self, policy, early, late=None, mutate_logs=lambda _: None):
        if late is None:
            late = deepcopy(early)
            late.update(observed_from=at(210), observed_to=at(215))
        with TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            for name, value in (("policy", policy), ("early", early), ("late", late)):
                (tmp / f"{name}.json").write_text(json.dumps(value), encoding="utf-8")
            for target in policy["targets"]:
                ident = target["job_id"]
                write(tmp / f"{ident}-{CHECKOUT_STEP}.txt", [FIXTURE])
                write(tmp / f"{ident}-{SUITE_STEP}.txt", suite(1 if ident == 101 else 2, "test_slot_marker"))
            mutate_logs(tmp)
            return subprocess.run([sys.executable, "-I", str(ENTRY), "--reader", str(READER), str(tmp / "policy.json"),
                                  str(tmp / "early.json"), str(tmp / "late.json"), str(tmp)],
                                  env={}, capture_output=True, text=True, timeout=HANG)

    def accept(self, policy, sweep):
        result = self.invoke(policy, sweep)
        self.assertEqual(result.returncode, 0, result.stderr)
        value = json.loads(result.stdout)
        self.assertEqual([item["job_id"] for item in value["pair"]], [101, 201])
        self.assertEqual(value["runner_jobs_in_window"], 18)
        self.assertEqual(value["pair"][0]["checkout"], FIXTURE)
        self.assertEqual([item["worker"] for item in value["pair"]], [1, 1])
        self.assertEqual(value["scope"], "recorded adjacency under independently verified trial scope")

    def refused(self, reason, policy, sweep, **kwargs):
        result = self.invoke(policy, sweep, **kwargs)
        self.assertEqual(result.returncode, 1, result)
        self.assertIn(reason, result.stderr)
        self.assertFalse(result.stdout)

    def test_consecutive_on_one_slot_with_unrelated_hosted_overlap(self):
        policy, sweep = fixture()
        self.assertNotEqual(sweep["attempts"][0]["run"]["head_sha"], policy["fixture"]["checkout"])
        self.accept(policy, sweep)

    def test_refuses_any_intervening_on_slot_including_other_run_rerun_cancelled_or_fixed(self):
        cases = [
            ("suite 4 of 8", "cancelled", 1, 604),
            ("suite 4 of 8", "failure", 1, 604),
            ("suite 4 of 8", "success", 2, 601),
            ("fixed", "success", 1, 604),
        ]
        for role, conclusion, attempt, run_id in cases:
            with self.subTest(role=role, conclusion=conclusion, attempt=attempt):
                policy, sweep = fixture()
                add_attempt(sweep, run_id, attempt, [job(run_id, 300, role, 21, 36, attempt=attempt, conclusion=conclusion)])
                self.refused("not consecutive", policy, sweep)

    def test_missing_or_unstable_inventory_is_unverified(self):
        policy, sweep = fixture()
        late = deepcopy(sweep)
        late.update(observed_from=at(210), observed_to=at(213))
        late["attempts"][-1]["jobs"]["jobs"][-1]["completed_at"] = at(181)
        self.refused("inventory changed", policy, sweep, late=late)
        policy, sweep = fixture()
        sweep["attempts"].pop(1)
        self.refused("missing or extra attempt", policy, sweep)
        policy, sweep = fixture()
        sweep["runs"]["total_count"] += 1
        self.refused("incomplete or over one page", policy, sweep)
        policy, sweep = fixture()
        sweep["attempts"][0]["jobs"]["total_count"] += 1
        self.refused("incomplete or over one page", policy, sweep)
        policy, sweep = fixture()
        sweep["attempts"][0]["run"]["conclusion"] = "failure"
        self.refused("latest run and exact attempt disagree", policy, sweep)
        sweep["attempts"][0]["run"]["conclusion"] = "success"
        sweep["attempts"][0]["jobs"]["jobs"].pop()
        sweep["attempts"][0]["jobs"]["total_count"] -= 1
        self.refused("full admitted job graph", policy, sweep)
        policy, sweep = fixture()
        sweep["attempts"][1]["jobs"]["jobs"][0]["id"] = 101
        self.refused("job identity does not bind", policy, sweep)
        later = deepcopy(sweep)
        self.refused("two separate post-window sweeps", policy, sweep, late=later)

    def test_open_or_unorderable_slot_jobs_are_not_ignored(self):
        for ending in (at(40), at(41), None):
            with self.subTest(ending=ending):
                policy, sweep = fixture()
                sweep["attempts"][0]["jobs"]["jobs"][1]["completed_at"] = ending
                self.refused("timestamps", policy, sweep)
        policy, sweep = fixture()
        sweep["attempts"][0]["jobs"]["jobs"][1]["status"] = "in_progress"
        self.refused("nonterminal", policy, sweep)

    def test_checkout_wrong_or_unverified_fixture_module_refuses(self):
        policy, sweep = fixture()
        self.refused("checkout SHA differs", policy, sweep,
                     mutate_logs=lambda folder: write(folder / f"101-{CHECKOUT_STEP}.txt", [BRANCH_SHA]))
        self.refused("fixture module", policy, sweep,
                     mutate_logs=lambda folder: write(folder / f"101-{SUITE_STEP}.txt", suite(1, "test_other_fixture")))
        policy["fixture"]["tests"] = 2
        self.refused("fixture module", policy, sweep)
        policy["fixture"]["tests"] = 1
        policy["targets"][0]["shard"] = 3
        self.refused("specified successful suite job", policy, sweep)

    def test_other_runner_in_pinned_group_is_inconsistent_with_single_slot(self):
        policy, sweep = fixture()
        sweep["attempts"][1]["jobs"]["jobs"][0]["runner_group_id"] = 23
        self.refused("other runner in the one-slot group", policy, sweep)

    def test_missing_attribution_for_potentially_executed_job_refuses(self):
        policy, sweep = fixture()
        pending = job(602, 154, "fixed", 30, 32)
        pending.update(runner_id=0, runner_name=None, conclusion="cancelled")
        sweep["attempts"][1]["jobs"]["jobs"].append(pending)
        sweep["attempts"][1]["jobs"]["total_count"] += 1
        self.refused("unassigned job has possible execution", policy, sweep)
        pending["started_at"] = None
        self.accept(policy, sweep)

    def test_attempt_without_successful_hosted_admission_cannot_qualify_target_job(self):
        policy, sweep = fixture()
        sweep["attempts"][0]["jobs"]["jobs"][0]["conclusion"] = "failure"
        self.refused("hosted admission", policy, sweep)

    def test_target_requires_successful_ordered_staging_and_teardown(self):
        for name, conclusion in ((STAGE, None), (TEARDOWN, None), (TEARDOWN, "skipped"), (TEARDOWN, "failure")):
            with self.subTest(step=name, conclusion=conclusion):
                policy, sweep = fixture()
                steps = sweep["attempts"][2]["jobs"]["jobs"][1]["steps"]
                step = next(step for step in steps if step["name"] == name)
                if conclusion is None:
                    steps.remove(step)
                else:
                    step["conclusion"] = conclusion
                self.refused(name, policy, sweep)
        policy, sweep = fixture()
        steps = sweep["attempts"][0]["jobs"]["jobs"][1]["steps"]
        steps[0]["number"], steps[-1]["number"] = steps[-1]["number"], steps[0]["number"]
        self.refused("target steps are out of order", policy, sweep)
        policy, sweep = fixture()
        steps = sweep["attempts"][0]["jobs"]["jobs"][1]["steps"]
        steps.append(dict(steps[-1], number=5))
        self.refused(TEARDOWN, policy, sweep)

    def test_marker_on_worker_two_is_not_the_trial_witness(self):
        policy, sweep = fixture()
        self.refused("worker 1", policy, sweep, mutate_logs=lambda folder: write(
            folder / f"201-{SUITE_STEP}.txt", suite(2, "test_slot_marker", worker=2),
        ))

    def test_empty_historical_attempt_and_later_exact_rerun_are_recorded(self):
        policy, sweep = fixture()
        add_attempt(sweep, 608, 1, [])
        sweep["attempts"][-1]["run"]["conclusion"] = "action_required"
        add_attempt(sweep, 608, 2, [job(608, 320, "admission", 81, 89, attempt=2, scoped=False)])
        self.accept(policy, sweep)

    def test_export_replays_exact_gets_and_refuses_a_next_page(self):
        _, sweep = fixture()
        # A fictional transport records requests independently of the collector.
        with TemporaryDirectory() as tmp:
            app = Path(tmp) / "fictional-app"
            app.write_text(f"#!{sys.executable}\n" + '''from datetime import datetime, timedelta, timezone
from email.utils import format_datetime
import json, pathlib, sys
assert sys.argv[1:7] == ['api', '--method', 'GET', '--include', '--header', 'Cache-Control: no-cache']
assert sys.argv[8] == '--jq'
here = pathlib.Path(__file__).parent
seen = here / 'seen'
index = len(seen.read_text().splitlines()) if seen.exists() else 0
with seen.open('a') as trace:
    print(sys.argv[7], file=trace)
if (here / 'failed').exists():
    print('FICTIONAL_TRANSPORT_DETAIL', file=sys.stderr)
    sys.exit(4)
print('HTTP/2.0 403 Forbidden' if (here / 'error').exists() else 'HTTP/2.0 200 OK')
offset = -1 if (here / 'stale').exists() and '/attempts/' in sys.argv[7] else index
stamp = datetime(2026, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=106 + offset)
print('Date:', format_datetime(stamp, usegmt=True))
if (here / 'paginate').exists():
    print('Link: <https://api.github.com/page>; rel="next"')
print()
print(json.loads((here / 'responses').read_text())[sys.argv[7]])
''', encoding="utf-8")
            app.chmod(0o700)
            prefix = "repos/librationhq/platform/actions"
            list_route = prefix + "/workflows/311/runs?per_page=100&page=1"
            responses = {list_route: sweep["runs"]}
            for entry in sweep["attempts"]:
                run = entry["run"]
                attempt = f"{prefix}/runs/{run['id']}/attempts/{run['run_attempt']}"
                responses[attempt] = entry["run"]
                responses[f"{attempt}/jobs?per_page=100&page=1"] = entry["jobs"]
            response_file = Path(tmp) / "responses"

            def save_responses():
                response_file.write_text(json.dumps({key: json.dumps(value) for key, value in responses.items()}),
                                         encoding="utf-8")

            save_responses()
            command = [sys.executable, "-I", str(EXPORT), "--gh-app", str(app), "--workflow-id", "311"]
            def capture():
                return subprocess.run(command, env={}, capture_output=True, text=True, timeout=HANG)

            def refuse():
                got = capture()
                self.assertEqual(got.returncode, 1)
                self.assertFalse(got.stdout)
                self.assertEqual(got.stderr, "slot export: screened cohort could not be collected completely\n")

            captured = capture()
            self.assertEqual(captured.returncode, 0, captured.stderr)
            data = json.loads(captured.stdout)
            self.assertEqual(data["attempts"], sweep["attempts"])
            self.assertEqual((data["observed_from"], data["observed_to"]), (at(106), at(106 + len(responses))))
            self.assertEqual((Path(tmp) / "seen").read_text().splitlines(), [*responses, list_route])
            for cause in ("paginate", "error", "failed", "stale"):
                with self.subTest(cause=cause):
                    marker = Path(tmp) / cause
                    marker.touch()
                    try:
                        refuse()
                    finally:
                        marker.unlink()
            next(value for key, value in responses.items() if "/jobs?" in key)["total_count"] += 1
            save_responses()
            refuse()

    def test_read_only_projected_pair_replays_through_packaged_checker(self):
        module = "test_runner_657_slot_fixture"
        with TemporaryDirectory() as temp:
            folder = Path(temp)
            writer = folder / "writer.txt"
            reader = folder / "reader.txt"
            checkout1 = folder / "writer-sha.txt"
            checkout2 = folder / "reader-sha.txt"
            for path, shard in ((writer, 1), (reader, 2)):
                path.write_bytes(("\n".join(suite(shard, module)) + "\n").encode())
            for path in (checkout1, checkout2):
                path.write_bytes((FIXTURE + "\n").encode())
            args = [sys.executable, "-I", str(Path(__file__).resolve()), "--replay", "--reader", str(READER),
                    "--checkout", FIXTURE, "--writer-suite", str(writer), "--reader-suite", str(reader),
                    "--writer-checkout", str(checkout1), "--reader-checkout", str(checkout2)]

            def call(*extra):
                return subprocess.run([*args, *extra], env={}, capture_output=True, text=True, timeout=2 * HANG)

            def refuse(reason, *extra):
                result = call(*extra)
                self.assertEqual(result.returncode, 1, result)
                self.assertFalse(result.stdout)
                self.assertIn(reason, result.stderr)

            original_writer, original_reader = writer.read_bytes(), reader.read_bytes()
            positive_sample = call()
            self.assertEqual(positive_sample.returncode, 0, positive_sample.stderr)
            value = json.loads(positive_sample.stdout)
            self.assertEqual(value["evidence"], "fictional job records and timestamps")
            self.assertEqual([row["shard"] for row in value["replay"]["pair"]], [1, 2])
            self.assertEqual([row["worker"] for row in value["replay"]["pair"]], [1, 1])
            self.assertEqual(writer.read_bytes(), original_writer)
            self.assertEqual(reader.read_bytes(), original_reader)
            refuse("not consecutive", "--intervening-job")
            checkout1.write_bytes((BRANCH_SHA + "\n").encode())
            refuse("checkout SHA differs")
            checkout1.write_bytes((FIXTURE + "\n").encode())
            writer.write_bytes(original_writer.replace(f"ROAD-SECONDS\t{module}\t0.0\t1\n".encode(), b""))
            refuse("module counts missing")
            writer.write_bytes(original_writer.replace(f"{module}\t0.0\t1".encode(), f"{module}\t0.0\t2".encode())
                               .replace(b"[1] Ran 1 test", b"[1] Ran 2 tests").replace(b" tests=2 ", b" tests=3 "))
            refuse("fixture module")


def timestamped(source, seconds):
    if source.is_symlink() or not source.is_file():
        raise ValueError("expected one regular projected step file")
    with source.open("rb") as stream:
        raw = stream.read(524_289)
    if not raw or len(raw) > 524_288 or b"\r" in raw or b"\0" in raw:
        raise ValueError("expected bounded, nonempty LF step output")
    prefix = (at(seconds) + " ").encode("ascii")
    return b"".join(prefix + line for line in raw.splitlines(keepends=True))


def replay_projected(argv):
    parser = argparse.ArgumentParser(description="Run a fictional slot ledger over two supplied projected suites.")
    parser.add_argument("--reader", type=Path, required=True)
    parser.add_argument("--checkout", required=True, help="independently pinned full fixture checkout SHA")
    parser.add_argument("--intervening-job", action="store_true", help="add a fictional fixed job to demonstrate refusal")
    for role in ("writer", "reader"):
        for step in ("suite", "checkout"):
            parser.add_argument(f"--{role}-{step}", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        if args.writer_suite.samefile(args.reader_suite):
            raise ValueError("expected two separate projected suite files")
        policy, first = fixture()
        policy["fixture"] = {"checkout": args.checkout, "module": "test_runner_657_slot_fixture", "tests": 1}
        if args.intervening_job:
            add_attempt(first, 604, 1, [job(604, 300, "fixed", 21, 36)])
        second = deepcopy(first)
        second.update(observed_from=at(210), observed_to=at(215))
        with TemporaryDirectory() as temp:
            directory = Path(temp)
            for name, evidence in (("policy", policy), ("first", first), ("second", second)):
                (directory / f"{name}.json").write_text(json.dumps(evidence), encoding="utf-8")
            for target, checkout, suite_file, seconds in (
                (101, args.writer_checkout, args.writer_suite, 11),
                (201, args.reader_checkout, args.reader_suite, 41),
            ):
                (directory / f"{target}-{CHECKOUT_STEP}.txt").write_bytes(timestamped(checkout, seconds))
                (directory / f"{target}-{SUITE_STEP}.txt").write_bytes(timestamped(suite_file, seconds + 1))
            command = [sys.executable, "-I", str(ENTRY), "--reader", str(args.reader), str(directory / "policy.json"),
                       str(directory / "first.json"), str(directory / "second.json"), str(directory)]
            result = subprocess.run(command, env={}, capture_output=True, text=True, timeout=HANG)
    except (OSError, ValueError):
        print("slot replay: the supplied projected step files could not be read", file=sys.stderr)
        return 1
    if result.returncode:
        sys.stderr.write(result.stderr)
        return result.returncode
    print(json.dumps({"evidence": "fictional job records and timestamps", "replay": json.loads(result.stdout)}, indent=2))
    return 0


if __name__ == "__main__":
    if sys.argv[1:2] == ["--replay"]:
        sys.exit(replay_projected(sys.argv[2:]))
    unittest.main()
