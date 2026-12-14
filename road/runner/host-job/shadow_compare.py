"""Compare a normal hosted and Mac pair with the current fixed-result grammar."""

import argparse
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from evidence import Refusal, vitest_counts

sys.path.insert(0, str(HERE.parents[2] / "tools"))
import runner_shadow as base


def fixed_result(job, checkout):
    oracle, vitest = job.step(base.ORACLE), job.step(base.VITEST)
    base.require(checkout < oracle["number"] < vitest["number"], "fixed steps did not follow checkout in order")
    base.require(job.conclusion == oracle["conclusion"] == vitest["conclusion"] == "success",
                 "fixed jobs require successful oracle and Vitest steps")
    lines = job.log(oracle)
    rows = [line for line in lines if re.fullmatch(r"(?:ok {3}|FAIL )\S+: \$ .+: exit .+", line)]
    base.require(len(rows) == 1, "db-apply result missing, or other fixed oracle rows present")
    base.found_once(rows, r"ok {3}db-apply: \$ python3 db/apply_harness\.py: exit 0, [\d.]+s",
                    "fixed oracle did not report a successful db-apply")
    base.require(sum(line.startswith("db-apply: GREEN — ") for line in lines) == 1,
                 "db-apply completion missing or ambiguous")
    lines = job.log(vitest)
    try:
        counts = {label: vitest_counts(lines, label, 0) for label in ("Test Files", "Tests")}
    except Refusal as error:
        raise base.EvidenceError(str(error)) from None
    return {"oracle": {"db-apply": "success"}, "Vitest": counts}


def observe(jobs, sha, inventory, expected_failure):
    """Reuse the sealed suite reader and pair it with the approved fixed grammar."""
    shards, seen, failures, timings = {}, set(), [], {}
    for number, role in enumerate(base.SUITE_JOBS, 1):
        job = jobs[role]
        modules, shards[role], bad = base.suite_result(job, number, job.checkout(sha))
        base.require(not seen.intersection(modules), "module assigned to more than one suite job")
        seen.update(modules)
        failures.extend(bad)
        timings[role] = job.timing()
    base.require(seen == inventory, "suite does not match tested commit's module inventory")
    wanted = [("FAIL", expected_failure)] if expected_failure else []
    base.require(failures == wanted, "unexpected ordinary failure result")
    fixed = jobs["fixed"]
    timings["fixed"] = fixed.timing()
    return shards, fixed_result(fixed, fixed.checkout(sha)), timings


def compare(args):
    hosted_run, hosted_records = base.job_records(args.hosted, base.HOSTED_WORKFLOW)
    shadow_run, shadow_records = base.job_records(args.shadow, args.shadow_workflow)
    base.require(hosted_run["id"] != shadow_run["id"], "hosted and shadow must be distinct workflow runs")
    base.require(not {job["id"] for job in hosted_records}.intersection(job["id"] for job in shadow_records),
                 "hosted and shadow job records overlap")
    hosted = base.select_jobs(args.hosted, hosted_records, {role: role for role in base.TEST_JOBS | base.CHECK_JOBS},
                              base.hosted_identity)
    names = {args.shadow_prefix + role: role for role in base.TEST_JOBS}
    if args.shadow_admission_job:
        base.require(args.shadow_admission_job not in names, "admission job name overlaps a shadow suite job")
        names[args.shadow_admission_job] = "admission"

    def shadow_identity(record):
        if record["name"] == args.shadow_admission_job:
            return base.hosted_identity(record)
        runner = record["runner_id"]
        return (runner in args.shadow_runner and record["runner_name"] == args.shadow_runner[runner]
                and record["runner_group_id"] == args.shadow_group and record["runner_group_name"] != "GitHub Actions"
                and args.shadow_label in record["labels"])

    shadow = base.select_jobs(args.shadow, shadow_records, names, shadow_identity)
    admission = shadow.get("admission")
    if admission:
        base.require(admission.conclusion == "success", "hosted admission job did not complete successfully")
    base.require(hosted["tier"].conclusion == "success", "hosted tier did not complete successfully")
    if not args.expect_failure:
        base.require(hosted["fast"].conclusion in {"success", "skipped"}, "hosted fast did not complete successfully")
    inventory = base.module_inventory(args.repo_tree, args.sha)
    hosted_suite, hosted_fixed, hosted_timings = observe(hosted, args.sha, inventory, args.expect_failure)
    shadow_suite, shadow_fixed, shadow_timings = observe(shadow, args.sha, inventory, args.expect_failure)
    if admission:
        shadow_timings["admission"] = admission.timing()
    for role in base.SUITE_JOBS:
        base.require(hosted_suite[role] == shadow_suite[role], f"{role}: module deal, counts, or verdicts differ")
    base.require(hosted_fixed["oracle"] == shadow_fixed["oracle"], "fixed oracle differs")
    base.require(hosted_fixed["Vitest"] == shadow_fixed["Vitest"], "Vitest summary counts differ")
    expected = "failure" if args.expect_failure else "success"
    base.require(hosted["checks"].conclusion == hosted_run["conclusion"] == shadow_run["conclusion"] == expected,
                 "workflow or deciding check conclusion disagrees with the expected verdict")
    return {"result": "matched expected failure" if args.expect_failure else "matched", "checkout_sha": args.sha,
            "hosted": {"run_id": hosted_run["id"], "attempt": hosted_run["run_attempt"], "jobs": hosted_timings},
            "shadow": {"run_id": shadow_run["id"], "attempt": shadow_run["run_attempt"], "jobs": shadow_timings},
            "suite": hosted_suite, "fixed": hosted_fixed}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sha", required=True, help="exact commit both checkout logs must show")
    parser.add_argument("--repo-tree", type=Path, default=Path.cwd(), help="Git clone with the tested commit")
    parser.add_argument("--shadow-workflow", required=True)
    parser.add_argument("--shadow-prefix", default="")
    parser.add_argument("--shadow-admission-job")
    parser.add_argument("--shadow-group", type=int, required=True)
    parser.add_argument("--shadow-label", required=True)
    parser.add_argument("--shadow-runner", action="append", required=True, metavar="ID:NAME")
    parser.add_argument("--expect-failure", metavar="TEST_ID")
    parser.add_argument("hosted", type=Path)
    parser.add_argument("shadow", type=Path)
    args = parser.parse_args(argv)
    if not re.fullmatch(base.SHA, args.sha) or (args.expect_failure and not re.fullmatch(base.CASE, args.expect_failure)):
        parser.error("use a full lowercase SHA and, for failure evidence, a fully qualified Python test ID")
    if args.shadow_workflow == base.HOSTED_WORKFLOW or not base.positive(args.shadow_group) or not args.shadow_label:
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
    except base.EvidenceError as error:
        print(f"runner shadow: {error}", file=sys.stderr)
        return 1
    except (KeyError, TypeError, ValueError, OSError):
        print("runner shadow: malformed or unreadable evidence", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
