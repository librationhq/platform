#!/usr/bin/env python3
"""Read GitHub Actions evidence for the #657 shadow comparison."""
import argparse
from dataclasses import dataclass
from datetime import datetime
import json
import os
from pathlib import Path
import re
import subprocess
import sys

# This contract uses the jobs and output formats found at 233a48c59029865668dcfa63bdfe19bc134cd05a.
REPOSITORY = "librationhq/platform"
HOSTED_WORKFLOW = ".github/workflows/checks.yml"
HOSTED_SUPPLEMENT = ".github/workflows/runner-shadow-hosted.yml"
SHADOW_WORKFLOW = ".github/workflows/runner-shadow.yml"
PLATFORM_ID = 1315624832
CHECKS_WORKFLOW_ID = 422382547
SUPPLEMENT_ADMISSION = "hosted supplement admission"
SUPPLEMENT_STEP = "Record skipped hosted attempt"
SKIPPED_HEAVY = {"suite ${{ matrix.group }} of 8", "fixed"}
CHECKOUT = "Run actions/checkout@11d5960a326750d5838078e36cf38b85af677262"
RECORD_SHA = "Record checked-out commit"
SUITE = "One job of the suite"
ORACLE = "The oracle's rows that need a database, once"
VITEST = "The console's witnesses"
GROUPS, WORKERS = 8, 2
SUITE_JOBS = tuple(f"suite {number} of {GROUPS}" for number in range(1, GROUPS + 1))
CHECK_JOBS = {"tier", "fast", "checks"}
TEST_JOBS = {*SUITE_JOBS, "fixed"}
SHA = r"[0-9a-f]{40}"
MODULE = r"test\w*"
CASE = rf"packages\.spine\.tests\.({MODULE})\.(\w+(?:\.\w+)+)"
STAMP = re.compile(r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?Z ")
COLOR = re.compile(r"\x1b\[[0-9;]*m")


class EvidenceError(Exception):
    """An observation is incomplete or disagrees with the comparison rule."""


def require(condition, reason):
    if not condition:
        raise EvidenceError(reason)


def positive(value):
    return type(value) is int and value > 0


def read_json(path):
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, ValueError):
        raise EvidenceError(f"cannot read {path.name}") from None
    require(isinstance(value, dict), f"invalid {path.name}")
    return value


def found_once(lines, pattern, reason):
    matches = [match for line in lines if (match := re.fullmatch(pattern, line))]
    require(len(matches) == 1, reason)
    return matches[0]


def timestamp(value):
    require(isinstance(value, str) and value.endswith("Z"), "job timestamps missing")
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        raise EvidenceError("invalid job timestamp") from None


@dataclass
class Job:
    folder: Path
    record: dict
    role: str

    @property
    def conclusion(self):
        return self.record["conclusion"]

    def step(self, *names):
        steps = [step for step in self.record["steps"] if step["name"] in names]
        require(len(steps) == 1, "job step missing or ambiguous")
        step = steps[0]
        require(step["status"] == "completed" and step["conclusion"] in {"success", "failure"},
                "job step did not complete with a test verdict")
        return step

    def log(self, step):
        path = self.folder / f"{self.record['id']}-{step['number']}.txt"
        try:
            # GitHub's archive keeps a timestamp on every emitted line. Some step logs also have blank lines.
            raw = path.read_text(encoding="utf-8").split("\n")
        except (OSError, UnicodeError):
            raise EvidenceError(f"cannot read step log {path.name}") from None
        return [COLOR.sub("", match.string[match.end():]) for line in raw if (match := STAMP.match(line))]

    def checkout(self, sha):
        step = self.step(CHECKOUT, RECORD_SHA)
        require(step["conclusion"] == "success", "checkout step failed")
        lines = self.log(step)
        if step["name"] == CHECKOUT:
            command = found_once(lines, r"\[command\](?:[^\r\n]+/)?git log -1 --format=%H",
                                 "checkout SHA command missing or ambiguous")
            after = lines.index(command[0]) + 1
            actual = lines[after] if after < len(lines) else None
        else:
            actual = found_once(lines, SHA, "checkout SHA missing or ambiguous")[0]
        require(actual == sha, "checkout SHA differs from requested commit")
        return step["number"]

    def timing(self):
        created, started, completed = (timestamp(self.record[key]) for key in
                                       ("created_at", "started_at", "completed_at"))
        require(created <= started <= completed, "job timestamps out of order")
        return {"job_id": self.record["id"], "runner_id": self.record["runner_id"],
                "queue_seconds": (started - created).total_seconds(),
                "elapsed_seconds": (completed - started).total_seconds()}


def hosted_identity(job):
    return (job["runner_group_id"] == 0 and job["runner_group_name"] == "GitHub Actions" and
            job["labels"] == ["ubuntu-latest"] and job["runner_name"] == f"GitHub Actions {job['runner_id']}")


def job_records(folder, workflow):
    run = read_json(folder / "run.json")
    require(run["repository"]["full_name"] == REPOSITORY and run["path"] == workflow,
            "unexpected repository or workflow path")
    require(positive(run["id"]) and positive(run["run_attempt"]), "invalid run or attempt")
    require(run["status"] == "completed" and run["conclusion"] in {"success", "failure"},
            "run did not complete with a test verdict")
    data = read_json(folder / "jobs.json")
    records = data["jobs"]
    require(isinstance(records, list) and len(records) == data["total_count"], "job list incomplete")
    ids = set()
    for record in records:
        require(record["run_id"] == run["id"] and record["run_attempt"] == run["run_attempt"],
                "job belongs to a different run or attempt")
        require(positive(record["id"]) and record["id"] not in ids, "invalid or duplicate job ID")
        ids.add(record["id"])
    return run, records


def select_jobs(folder, records, names, identity):
    selected = {}
    for record in records:
        name = record["name"]
        require(name in names, "unexpected job in workflow attempt")
        role = names[name]
        require(role not in selected, f"duplicate job name for {role}")
        selected[role] = Job(folder, record, role)
        conclusion = record["conclusion"]
        if role == "fast" and conclusion == "skipped" and record["runner_id"] is None:
            require(record["status"] == "completed", "fast job status is incomplete")
            continue
        require(record["status"] == "completed" and conclusion in {"success", "failure"},
                f"{role}: incomplete job conclusion")
        require(positive(record["runner_id"]) and identity(record), f"{role}: wrong runner identity")
        require(isinstance(record["steps"], list), "invalid job steps")
        numbers = [step["number"] for step in record["steps"]]
        require(all(map(positive, numbers)) and len(numbers) == len(set(numbers)), "invalid job step numbers")
    require(selected.keys() == set(names.values()), "missing job in workflow attempt")
    return selected


def process_results(lines, worker, modules, counts, exit_code):
    prefix = f"[{worker}] "
    local = [line.removeprefix(prefix) for line in lines if line.startswith(prefix) and line != prefix]
    # Test code can print nested unittest reports. The worker's final trailer is the outer verdict.
    require(len(local) >= 3 and local[-3] == "-" * 70, "unittest trailer missing")
    counted = re.fullmatch(r"Ran (\d+) tests? in [\d.]+s", local[-2])
    verdict = re.fullmatch(r"(OK|FAILED)(?: \(([^)]*)\))?", local[-1])
    require(counted and verdict, "unittest trailer missing test total or verdict")
    total = int(counted[1])
    require(sum(counts[module] for module in modules) == total and total > 0,
            "module counts do not reconcile with the unittest total")
    require((verdict[1], exit_code) in {("OK", 0), ("FAILED", 1)}, "unittest verdict and exit disagree")
    categories = {}
    for field in verdict[2].split(", ") if verdict[2] else []:
        parsed = re.fullmatch(r"(failures|errors|skipped|expected failures|unexpected successes)=([1-9]\d*)", field)
        require(parsed and parsed[1] not in categories, "unrecognized unittest verdict detail")
        categories[parsed[1]] = int(parsed[2])
    require(sum(categories.values()) <= total and not (categories.keys() & {"errors", "unexpected successes"}),
            "unittest result includes counts or error types outside the comparison")
    failures = []
    if exit_code:
        require(categories.get("failures") == 1, "expected one ordinary failure in a red unittest process")
        headings = [heading for before, heading, after in zip(local, local[1:], local[2:])
                    if before == "=" * 70 and after == "-" * 70 and heading.startswith(("FAIL: ", "ERROR: "))]
        match = headings and re.fullmatch(rf"FAIL: \w+ \(({CASE})\)", headings[-1])
        require(match and match[2] in modules, "cannot attribute the ordinary failure to a suite module")
        failures.append(("FAIL", match[1], match[2]))
    else:
        require("failures" not in categories, "unittest result includes failures in a successful process")
    failed = {failure[2] for failure in failures}
    return {"modules": {module: {"tests": counts[module], "verdict": "failure" if module in failed else "success"}
                        for module in modules}, "unittest": categories}, [(kind, case) for kind, case, _ in failures]


def suite_result(job, number, checkout):
    step = job.step(SUITE)
    require(checkout < step["number"] and step["conclusion"] == job.conclusion,
            "suite did not follow checkout or disagrees with the job verdict")
    lines = job.log(step)
    plan = []
    for worker in range(1, WORKERS + 1):
        declared = found_once(lines, rf"suite: job {number} of {GROUPS}, process {worker} of {WORKERS}: "
                                    rf"(\d+) modules: ({MODULE}(?: {MODULE})*)", "suite worker plan missing or ambiguous")
        modules = declared[2].split()
        require(len(modules) == int(declared[1]), "suite worker module declaration count differs")
        plan.append(modules)
    flat = [module for modules in plan for module in modules]
    require(len(flat) == len(set(flat)), "same module assigned to more than one worker")
    counts = {}
    for line in lines:
        if line.startswith("ROAD-SECONDS"):
            match = re.fullmatch(rf"ROAD-SECONDS\t({MODULE})\t\d+\.\d+\t([1-9]\d*)", line)
            require(match and match[1] not in counts, "invalid or duplicate module count")
            counts[match[1]] = int(match[2])
    require(counts.keys() == set(flat), "module counts missing or undeclared")
    summary = found_once(lines, rf"ROAD-SUITE job={number}/{GROUPS} processes={WORKERS} modules=(\d+) "
                               r"tests=(\d+) seconds=\d+ exits=([01]),([01]) (ok|FAIL)",
                         "suite summary missing or ambiguous")
    require(int(summary[1]) == len(flat) and int(summary[2]) == sum(counts.values()),
            "module counts do not reconcile with the suite summary")
    exits = (int(summary[3]), int(summary[4]))
    expected = ("FAIL", "failure") if any(exits) else ("ok", "success")
    require((summary[5], job.conclusion) == expected, "suite summary and job verdict disagree")
    reports, failures = [], []
    for worker, modules in enumerate(plan, 1):
        report, bad = process_results(lines, worker, modules, counts, exits[worker - 1])
        # Order is part of the deal, including when fixtures can influence the next test in a worker.
        reports.append(dict(report, order=modules))
        failures.extend(bad)
    return flat, reports, failures


def vitest_counts(lines, label):
    summary = found_once(lines, rf"\s*{label}\s+(.+?) \(([1-9]\d*)\)\s*", f"Vitest {label} summary missing or ambiguous")
    counts = {}
    for field in summary[1].split(" | "):
        item = re.fullmatch(r"([1-9]\d*) (passed|failed|skipped|todo)", field)
        require(item and item[2] not in counts, f"invalid Vitest {label} count")
        counts[item[2]] = int(item[1])
    require(sum(counts.values()) == int(summary[2]) and counts.get("passed", 0) > 0 and "failed" not in counts,
            f"Vitest {label} counts do not reconcile with a successful step")
    return counts


def fixed_result(job, checkout):
    oracle, vitest = job.step(ORACLE), job.step(VITEST)
    require(checkout < oracle["number"] < vitest["number"], "fixed steps did not follow checkout in order")
    require(job.conclusion == oracle["conclusion"] == vitest["conclusion"] == "success",
            "fixed jobs require successful oracle and Vitest steps")
    lines = job.log(oracle)
    rows = [line for line in lines if re.fullmatch(r"(?:ok {3}|FAIL )\S+: \$ .+: exit .+", line)]
    require(len(rows) == 1, "db-apply result missing, or other fixed oracle rows present")
    found_once(rows, r"ok {3}db-apply: \$ python3 db/apply_harness\.py: exit 0, [\d.]+s",
               "fixed oracle did not report a successful db-apply")
    require(sum(line.startswith("db-apply: GREEN — ") for line in lines) == 1, "db-apply completion missing or ambiguous")
    lines = job.log(vitest)
    return {"oracle": {"db-apply": "success"},
            "Vitest": {label: vitest_counts(lines, label) for label in ("Test Files", "Tests")}}


def module_inventory(tree, sha):
    git = subprocess.run(["git", "-C", str(tree), "--no-replace-objects", "ls-tree", "--name-only", "-z",
                          f"{sha}:packages/spine/tests"], capture_output=True, text=True, encoding="utf-8",
                         env=dict(os.environ, GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0"))
    require(git.returncode == 0, "tested commit's module inventory unavailable in the local Git repository")
    return {name[:-3] for name in git.stdout.split("\0") if re.fullmatch(rf"{MODULE}\.py", name)}


def observe(jobs, sha, inventory, expected_failure):
    shards, seen, failures = {}, set(), []
    timings = {}
    for number, role in enumerate(SUITE_JOBS, 1):
        job = jobs[role]
        modules, shards[role], bad = suite_result(job, number, job.checkout(sha))
        require(not seen.intersection(modules), "module assigned to more than one suite job")
        seen.update(modules)
        failures.extend(bad)
        timings[role] = job.timing()
    require(seen == inventory, "suite does not match tested commit's module inventory")
    wanted = [("FAIL", expected_failure)] if expected_failure else []
    require(failures == wanted, "unexpected ordinary failure result")
    fixed = jobs["fixed"]
    timings["fixed"] = fixed.timing()
    return shards, fixed_result(fixed, fixed.checkout(sha)), timings


def platform_main(run, event):
    return (
        run["event"] == event and run["head_branch"] == "main" and
        all(repo["id"] == PLATFORM_ID and repo["private"] is True and repo["full_name"] == REPOSITORY
            for repo in (run["repository"], run["head_repository"]))
    )


def supplemental_jobs(args, source, source_records, shadow, shadow_records):
    require(not args.expect_failure and args.shadow_workflow == SHADOW_WORKFLOW,
            "the hosted supplement requires a green protected-main shadow comparison")
    require(platform_main(source, "push") and source["head_sha"] == args.sha and
            source["workflow_id"] == CHECKS_WORKFLOW_ID and source["conclusion"] == "success",
            "expected a successful normal protected-main checks attempt")
    require(platform_main(shadow, "push") and shadow["head_sha"] == args.sha,
            "expected the exact protected-main shadow push")
    deciding = {record["name"]: record for record in source_records}
    require(len(deciding) == len(source_records) and deciding.keys() == CHECK_JOBS | SKIPPED_HEAVY,
            "normal attempt does not show an unexpanded skipped suite and fixed job")
    require(all(record["head_sha"] == args.sha and record["head_branch"] == "main" and
                record["status"] == "completed" and record["labels"] == ["ubuntu-latest"]
                for record in source_records), "normal attempt has unclear exact-job metadata")
    controls = select_jobs(args.hosted, [deciding[name] for name in CHECK_JOBS],
                           {role: role for role in CHECK_JOBS}, hosted_identity)
    require(controls["checks"].step("Did every needed job pass?")["conclusion"] == "success",
            "normal deciding step did not succeed")
    require(all(deciding[name]["conclusion"] == "success" and positive(deciding[name]["runner_id"])
                for name in CHECK_JOBS), "normal deciding jobs did not all complete green")
    require(all(deciding[name]["conclusion"] == "skipped" and deciding[name]["steps"] == [] and
                all(deciding[name][key] is None for key in
                    ("runner_id", "runner_name", "runner_group_id", "runner_group_name"))
                for name in SKIPPED_HEAVY), "normal heavy jobs were not both unscheduled")

    supplement, records = job_records(args.hosted_supplement, HOSTED_SUPPLEMENT)
    require(platform_main(supplement, "workflow_run") and supplement["conclusion"] == "success",
            "expected the approved successful hosted supplement")
    caller = supplement["head_sha"]
    require(isinstance(caller, str) and re.fullmatch(SHA, caller), "invalid supplemental workflow revision")
    # workflow_run executes the caller at its default-branch revision. Its heavy jobs check out the landing.
    listed = subprocess.run(["git", "-C", str(args.repo_tree), "--no-replace-objects", "ls-tree", "-z",
                             f"{caller}^{{commit}}", "--", HOSTED_SUPPLEMENT], capture_output=True,
                            env=dict(os.environ, GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0"))
    expected = f"100644 blob {args.supplement_workflow_blob}\t{HOSTED_SUPPLEMENT}\0".encode("ascii")
    require(listed.returncode == 0 and listed.stdout == expected, "supplement differs from approved workflow blob")
    for run, jobs in ((supplement, records), (shadow, shadow_records)):
        require(all(job["head_sha"] == run["head_sha"] and job["head_branch"] == "main" for job in jobs),
                "job head differs from its workflow run")
    require(timestamp(supplement["created_at"]) >= max(timestamp(deciding[name]["completed_at"]) for name in CHECK_JOBS),
            "hosted supplement predates completion of the normal deciding attempt")
    require(len({source["id"], shadow["id"], supplement["id"]}) == 3,
            "deciding, supplemental and shadow runs must be distinct")
    ids = [record["id"] for record in (*source_records, *shadow_records, *records)]
    require(len(ids) == len(set(ids)), "deciding, supplemental or shadow job records overlap")
    names = {role: role for role in TEST_JOBS | {SUPPLEMENT_ADMISSION}}
    jobs = select_jobs(args.hosted_supplement, records, names, hosted_identity)
    admission = jobs[SUPPLEMENT_ADMISSION]
    step = admission.step(SUPPLEMENT_STEP)
    require(admission.conclusion == step["conclusion"] == "success", "hosted supplement admission failed")
    label = "RUNNER-SHADOW-HOSTED "
    lines = [line for line in admission.log(step) if line.startswith(label)]
    expected = f"{label}source_run_id={source['id']} source_attempt={source['run_attempt']} sha={args.sha}"
    require(lines == [expected], "hosted supplement proof did not bind the exact normal attempt")
    return supplement, jobs


def compare(args):
    inventory = module_inventory(args.repo_tree, args.sha)
    hosted_run, hosted_records = job_records(args.hosted, HOSTED_WORKFLOW)
    shadow_run, shadow_records = job_records(args.shadow, args.shadow_workflow)
    require(hosted_run["id"] != shadow_run["id"], "hosted and shadow must be distinct workflow runs")
    require(not {job["id"] for job in hosted_records}.intersection(job["id"] for job in shadow_records),
            "hosted and shadow job records overlap")
    deciding_run = hosted_run
    if args.hosted_supplement:
        hosted_run, hosted = supplemental_jobs(args, deciding_run, hosted_records, shadow_run, shadow_records)
    else:
        hosted = select_jobs(args.hosted, hosted_records, {role: role for role in TEST_JOBS | CHECK_JOBS}, hosted_identity)
        require(hosted["tier"].conclusion == "success", "hosted tier did not complete successfully")
        if not args.expect_failure:
            require(hosted["fast"].conclusion in {"success", "skipped"}, "hosted fast did not complete successfully")
    names = {args.shadow_prefix + role: role for role in TEST_JOBS}
    if args.shadow_admission_job:
        require(args.shadow_admission_job not in names, "admission job name overlaps a shadow suite job")
        names[args.shadow_admission_job] = "admission"

    def shadow_identity(record):
        if record["name"] == args.shadow_admission_job:
            return hosted_identity(record)
        runner = record["runner_id"]
        return (runner in args.shadow_runner and record["runner_name"] == args.shadow_runner[runner] and
                record["runner_group_id"] == args.shadow_group and record["runner_group_name"] != "GitHub Actions" and
                args.shadow_label in record["labels"])

    shadow = select_jobs(args.shadow, shadow_records, names, shadow_identity)
    admission = shadow.get("admission")
    if admission:
        require(admission.conclusion == "success", "hosted admission job did not complete successfully")
    hosted_suite, hosted_fixed, hosted_timings = observe(hosted, args.sha, inventory, args.expect_failure)
    shadow_suite, shadow_fixed, shadow_timings = observe(shadow, args.sha, inventory, args.expect_failure)
    if admission:
        shadow_timings["admission"] = admission.timing()
    for role in SUITE_JOBS:
        require(hosted_suite[role] == shadow_suite[role], f"{role}: module deal, counts, or verdicts differ")
    require(hosted_fixed["oracle"] == shadow_fixed["oracle"], "fixed oracle differs")
    require(hosted_fixed["Vitest"] == shadow_fixed["Vitest"], "Vitest summary counts differ")
    expected = "failure" if args.expect_failure else "success"
    deciding = deciding_run["conclusion"] if args.hosted_supplement else hosted["checks"].conclusion
    require(deciding == hosted_run["conclusion"] == shadow_run["conclusion"] == expected,
            "workflow or deciding check conclusion disagrees with the expected verdict")
    result = {"result": "matched expected failure" if args.expect_failure else "matched", "checkout_sha": args.sha,
            "hosted": {"run_id": hosted_run["id"], "attempt": hosted_run["run_attempt"], "jobs": hosted_timings},
            "shadow": {"run_id": shadow_run["id"], "attempt": shadow_run["run_attempt"], "jobs": shadow_timings},
            "suite": hosted_suite, "fixed": hosted_fixed}
    if args.hosted_supplement:
        result["deciding"] = {"run_id": deciding_run["id"], "attempt": deciding_run["run_attempt"]}
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sha", required=True, help="exact commit both checkout logs must show")
    parser.add_argument("--repo-tree", type=Path, default=Path.cwd(), help="Git clone with the tested commit")
    parser.add_argument("--shadow-workflow", required=True, help="exact path reported by the shadow run")
    parser.add_argument("--shadow-prefix", default="", help="literal reusable-workflow job name prefix")
    parser.add_argument("--shadow-admission-job", help="exact full job name for the required GitHub-hosted admission")
    parser.add_argument("--shadow-group", type=int, required=True, help="approved numeric runner group ID")
    parser.add_argument("--shadow-label", required=True, help="approved label used to request the runner")
    parser.add_argument("--shadow-runner", action="append", required=True, metavar="ID:NAME",
                        help="approved registered runner identity, repeatable")
    parser.add_argument("--expect-failure", metavar="TEST_ID", help="require exactly this ordinary Python test failure")
    parser.add_argument("--hosted-supplement", type=Path,
                        help="exact approved supplemental attempt for a skipped normal main-push suite")
    parser.add_argument("--supplement-workflow-blob",
                        help="independently approved Git blob of runner-shadow-hosted.yml at its execution revision")
    parser.add_argument("hosted", type=Path)
    parser.add_argument("shadow", type=Path)
    args = parser.parse_args(argv)
    if bool(args.hosted_supplement) != bool(args.supplement_workflow_blob) or (
            args.supplement_workflow_blob is not None and not re.fullmatch(SHA, args.supplement_workflow_blob)):
        parser.error("--hosted-supplement requires its matching --supplement-workflow-blob (40 lowercase hex)")
    if not re.fullmatch(SHA, args.sha) or (args.expect_failure and not re.fullmatch(CASE, args.expect_failure)):
        parser.error("use a full lowercase SHA and, for failure evidence, a fully qualified Python test ID")
    if args.shadow_workflow == HOSTED_WORKFLOW or not positive(args.shadow_group) or not args.shadow_label:
        parser.error("use a separate workflow and the approved runner group and label")
    runners = {}
    for runner in args.shadow_runner:
        match = re.fullmatch(r"([1-9]\d*):([A-Za-z0-9_.-]+)", runner)
        if not match or int(match[1]) in runners:
            parser.error("use unique ID:NAME values for the exact approved runners")
        runners[int(match[1])] = match[2]
    args.shadow_runner = runners
    try:
        print(json.dumps(compare(args), indent=2))
    except EvidenceError as error:
        print(f"runner shadow: {error}", file=sys.stderr)
        return 1
    except (KeyError, TypeError, ValueError, OSError):
        print("runner shadow: malformed or unreadable evidence", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
