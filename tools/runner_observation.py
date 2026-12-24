#!/usr/bin/env python3
"""Calculate #657's consecutive observation window from offline evidence."""
import argparse
from collections import Counter
from contextlib import ExitStack
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import zipfile

from runner_shadow import (CHECK_JOBS, CHECKOUT, HOSTED_WORKFLOW, MODULE, ORACLE, RECORD_SHA, REPOSITORY, SHA,
                           SUITE, SUITE_JOBS, TEST_JOBS, VITEST, EvidenceError, hosted_identity, job_records,
                           module_inventory, positive, read_json, require, select_jobs, timestamp)

SHADOW = ".github/workflows/runner-shadow.yml"
SUPPLEMENT = ".github/workflows/runner-shadow-hosted.yml"
CALLEE = f"{REPOSITORY}/.github/workflows/runner-guest-jobs.yml"
REPO_ID = 1315624832
CHECKS_ID = 422382547
UNSCHEDULED_SUITE_NAMES = frozenset({"suite ${{ matrix.group }} of 8", "suite ${{ matrix.group }} of 16"})
UNSCHEDULED = {"suite ${{ matrix.group }} of 16", "fixed"}
UNSCHEDULED_SETS = tuple(frozenset({s, "fixed"}) for s in sorted(UNSCHEDULED_SUITE_NAMES))
UNSCHEDULED_ALL = frozenset().union(*UNSCHEDULED_SETS)
SUPPLEMENT_ADMISSION = "hosted supplement admission"
LANDINGS = 20
SPAN = 168 * 3600
HEX_DIGEST = r"[0-9a-f]{64}"
BASIS = ("GitHub protected ref activity measures the push when separately supplied and consistent. "
         "Otherwise the deciding workflow's creation time is a substitute for the push timestamp.")


def git(tree, *args):
    result = subprocess.run(["git", "-C", str(tree), "--no-replace-objects", *args], capture_output=True,
                            env=dict(os.environ, GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0"))
    require(result.returncode == 0, "required local Git metadata unavailable")
    return result.stdout


def history(args):
    chain = [line.split() for line in git(args.repo_tree, "rev-list", "--first-parent", "--reverse", "--parents",
                                         f"{args.base}..{args.tip}").decode("ascii").splitlines()]
    previous = args.base
    for sha, *parents in chain:
        require(parents and parents[0] == previous, "base is not on the protected tip's first-parent history")
        previous = sha
    require(previous == args.tip, "protected Git history did not reach the requested tip")
    return chain


def repo_id(repo):
    return repo["id"] == REPO_ID and repo["full_name"] == REPOSITORY


def squash(pr, sha, parents):
    require(len(parents) == 1 and pr["merged"] is True and pr["state"] == "closed"
            and pr["merge_commit_sha"] == sha and positive(pr["number"]) and pr["base"]["ref"] == "main"
            and repo_id(pr["base"]["repo"]) and repo_id(pr["head"]["repo"])
            and re.fullmatch(SHA, pr["head"]["sha"]), "merged pull request does not identify this main squash")
    return timestamp(pr["merged_at"])


def pins(args, sha):
    caller = git(args.repo_tree, "show", f"{sha}:{SHADOW}")
    require(hashlib.sha256(caller).hexdigest() == args.caller_sha256, "protected caller differs from the approved pin")
    lines = caller.decode("utf-8").splitlines()
    config_key = r"""(?:installation_config_sha256|'installation_config_sha256'|"installation_config_sha256")"""
    values = [match[1] for line in lines if (match := re.fullmatch(rf"\s*{config_key}\s*:\s*(.*?)\s*", line))]
    digest = args.installation_config_sha256
    require(sum(line.strip() == f"uses: {CALLEE}@{args.callee_sha}" for line in lines) == 1
            and len(values) == 1 and values[0] in {digest, f"'{digest}'", f'"{digest}"'},
            "protected caller does not contain the approved callee and installation pins")


def attempt(pin):
    key = pin["run_id"], pin["attempt"]
    require(all(map(positive, key)), "invalid comparison run or attempt ID")
    return key


def attempt_data(folder, workflow, event, pin, sha, merged):
    run, jobs = job_records(folder, workflow)
    require((run["id"], run["run_attempt"]) == attempt(pin), "comparison and GitHub run attempts differ")
    require(run["event"] == event and run["head_branch"] == "main" and run["conclusion"] == "success"
            and all(repo_id(run[key]) and run[key]["private"] is True for key in ("repository", "head_repository"))
            and run["head_sha"] == sha
            and (workflow != HOSTED_WORKFLOW or run["workflow_id"] == CHECKS_ID),
            "run is not the successful protected main attempt for this landing")
    require(all(job["head_branch"] == "main" and job["head_sha"] == run["head_sha"] for job in jobs),
            "job head differs from its GitHub run")
    created, started, updated = [timestamp(run[key]) for key in ("created_at", "run_started_at", "updated_at")]
    require(merged <= created <= started <= updated, "run timestamps conflict with the landing")
    return run, jobs


def use_jobs(folder, jobs, names, identity):
    selected = select_jobs(folder, jobs, names, identity)
    require(all(job.conclusion == "success" for job in selected.values()), "required job is not successful")
    return selected


def by_role(roles):
    return {name: name for name in roles}


def phase_steps(jobs):
    for name in TEST_JOBS:
        job = jobs[name]
        phases = (SUITE,) if name != "fixed" else (ORACLE, VITEST)
        steps = [job.step(CHECKOUT, RECORD_SHA), *(job.step(phase) for phase in phases)]
        numbers = [step["number"] for step in steps]
        require(numbers == sorted(numbers) and all(step["conclusion"] == "success" for step in steps),
                "required observation steps were skipped, reordered or failed")


def test_results(pair, repo_tree, sha):
    suite = pair["suite"]
    require(suite.keys() == set(SUITE_JOBS), "comparison suite inventory is incomplete")
    seen = set()
    for role in SUITE_JOBS:
        workers = suite[role]
        require(isinstance(workers, list) and len(workers) == 2, "comparison does not contain two workers")
        for worker in workers:
            modules, order, detail = worker["modules"], worker["order"], worker["unittest"]
            require(order and len(order) == len(set(order)) and set(order) == modules.keys() and not seen.intersection(order),
                    "comparison worker module inventory is inconsistent")
            require(all(re.fullmatch(MODULE, name) and positive(result["tests"]) and result["verdict"] == "success"
                        for name, result in modules.items()), "comparison lacks successful per-module test counts")
            require(detail.keys() <= {"skipped", "expected failures"} and all(map(positive, detail.values()))
                    and sum(detail.values()) <= sum(result["tests"] for result in modules.values()),
                    "comparison worker verdict is inconsistent")
            seen.update(order)
    require(seen == module_inventory(repo_tree, sha), "comparison modules differ from the tested Git tree")
    fixed = pair["fixed"]
    require(fixed["oracle"] == {"db-apply": "success"} and fixed["Vitest"].keys() == {"Test Files", "Tests"},
            "comparison fixed test results are incomplete")
    successful = {"passed", "skipped", "todo"}
    by_label = {"Test Files": successful, "Tests": successful | {"expected fail"}}
    require(all(counts.keys() <= by_label[label] and all(map(positive, counts.values()))
                and positive(counts.get("passed")) for label, counts in fixed["Vitest"].items()),
            "comparison Vitest test counts are incomplete")


def seconds(start, end):
    return (end - start).total_seconds()


def run_metrics(run, jobs, timings=None):
    created, started, updated = [timestamp(run[key]) for key in ("created_at", "run_started_at", "updated_at")]
    complete = []
    measured = {}
    for name, job in jobs.items():
        began, done = timestamp(job.record["started_at"]), timestamp(job.record["completed_at"])
        require(created <= timestamp(job.record["created_at"]) and started <= began <= done <= updated,
                "job timestamps conflict with GitHub run bounds")
        complete.append(done)
        measured[name] = job.timing()
    heavy = {name: measured[name] for name in TEST_JOBS if name in measured}
    if timings is not None:
        expected = dict(heavy)
        if "admission" in measured:
            expected["admission"] = measured["admission"]
        require(timings == expected, "comparison job IDs, runners or timings differ from GitHub")
    completed = max(complete)
    return {"run_id": run["id"], "attempt": run["run_attempt"], "run_created_at": created.isoformat(),
            "run_started_at": started.isoformat(), "last_job_completed_at": completed.isoformat(),
            "run_started_to_last_job_seconds": seconds(started, completed),
            "job_queue_seconds": sum(job["queue_seconds"] for job in heavy.values()),
            "heavy_elapsed_seconds": sum(job["elapsed_seconds"] for job in heavy.values()), "heavy_jobs": heavy}


def ref_update(folder, sha, parent, earliest_run):
    path = folder / "activity.json"
    if not os.path.lexists(path):
        return None
    activity = read_json(path)
    require(positive(activity.get("id")) and activity.get("activity_type") == "pr_merge"
            and activity.get("ref") == "refs/heads/main" and activity.get("before") == parent
            and activity.get("after") == sha, "GitHub ref update does not match this protected squash")
    pushed = timestamp(activity["timestamp"])
    require(pushed <= earliest_run, "GitHub ref update timestamps conflict with the push runs")
    return activity, pushed


def count_pair(args, folder, sha, parents, pair, pr):
    merged = squash(pr, sha, parents)
    pins(args, sha)
    require(pair["result"] == "matched" and pair["checkout_sha"] == sha,
            "comparison is not a green match for this squash")
    test_results(pair, args.repo_tree, sha)
    supplemental = "deciding" in pair
    shadow, shadow_records = attempt_data(folder / "shadow", SHADOW, "push", pair["shadow"], sha, merged)
    if supplemental:
        workflow_id = getattr(args, "supplement_workflow_id", None)
        workflow_blob = getattr(args, "supplement_workflow_blob", None)
        require(positive(workflow_id) and isinstance(workflow_blob, str) and re.fullmatch(SHA, workflow_blob),
                "supplemental workflow ID and reviewed blob are required")
        protected_tip = getattr(args, "supplement_protected_tip", None) or args.tip
        try:
            from runner_shadow_supplement import admitted_hosted, first_parent
        except ImportError:
            raise EvidenceError("matching supplemental admission reader is unavailable") from None
        first_parent(args.repo_tree, args.tip, protected_tip)
        with ExitStack() as stack:
            (normal, normal_records, deciding), (hosted, hosted_records, hosted_jobs) = admitted_hosted(
                stack, folder, args.repo_tree, sha, protected_tip, workflow_blob, attempt(pair["deciding"]),
                attempt(pair["hosted"]), workflow_id=workflow_id,
            )
        require(merged <= timestamp(normal["created_at"]), "deciding attempt predates the landing")
    else:
        normal, normal_records = attempt_data(folder / "hosted", HOSTED_WORKFLOW, "push", pair["hosted"], sha, merged)
        hosted, hosted_records = normal, []
        deciding = hosted_jobs = use_jobs(folder / "hosted", normal_records, by_role(TEST_JOBS | CHECK_JOBS), hosted_identity)
    require(deciding["checks"].step("Did every needed job pass?")["conclusion"] == "success",
            "protected deciding step did not succeed")
    ids = [job["id"] for job in (*normal_records, *hosted_records, *shadow_records)]
    require(len(ids) == len(set(ids)), "job IDs are reused across attempts")
    names = {args.shadow_prefix + name: name for name in TEST_JOBS}
    if args.shadow_admission_job:
        require(args.shadow_admission_job not in names, "shadow admission job name overlaps a test job")
        names[args.shadow_admission_job] = "admission"

    def identity(record):
        if record["name"] == args.shadow_admission_job:
            return hosted_identity(record)
        return (record["runner_id"] in args.shadow_runner and args.shadow_runner[record["runner_id"]] == record["runner_name"]
                and record["runner_group_id"] == args.shadow_group and record["runner_group_name"] != "GitHub Actions"
                and isinstance(record["labels"], list) and args.shadow_label in record["labels"])

    shadow_jobs = use_jobs(folder / "shadow", shadow_records, names, identity)
    phase_steps(hosted_jobs)
    phase_steps(shadow_jobs)
    official = run_metrics(normal, deciding)
    reference = run_metrics(hosted, hosted_jobs, pair["hosted"]["jobs"])
    if supplemental:
        reference.update(workflow_id=workflow_id, workflow_blob=workflow_blob, caller_sha=hosted["head_sha"],
                         protected_tip=protected_tip)
    mac = run_metrics(shadow, shadow_jobs, pair["shadow"]["jobs"])
    verdict_at = timestamp(deciding["checks"].record["completed_at"])
    require(all(timestamp(job.record["completed_at"]) <= verdict_at for job in deciding.values()),
            "deciding result predates a required hosted job")
    shadow_at = max(timestamp(job.record["completed_at"]) for job in shadow_jobs.values())
    normal_created = timestamp(normal["created_at"])
    update = ref_update(folder, sha, parents[0], min(normal_created, timestamp(shadow["created_at"])))
    report = {"sha": sha, "merged_at": pr["merged_at"], "pr_number": pr["number"],
              "matched": True, "supplemental": supplemental, "deciding": dict(official, checks_completed_at=verdict_at.isoformat()),
              "hosted_comparison": reference, "shadow": mac,
              "merged_to_deciding_seconds": seconds(merged, verdict_at), "merged_to_shadow_seconds": seconds(merged, shadow_at)}
    if update:
        activity, pushed = update
        report.update(push_activity_id=activity["id"], push_at=activity["timestamp"],
                      push_to_deciding_seconds=seconds(pushed, verdict_at), push_to_shadow_seconds=seconds(pushed, shadow_at))
    else:
        report.update(push_substitute_at=normal["created_at"], push_substitute_to_deciding_seconds=seconds(normal_created, verdict_at),
                      push_substitute_to_shadow_seconds=None if shadow_at < normal_created else seconds(normal_created, shadow_at))
    return report


def input_pair(folder):
    try:
        pair = read_json(folder / "comparison.json")
        keys = [attempt(pair[role]) for role in ("hosted", "shadow", "deciding") if role in pair]
        require(len(keys) in (2, 3) and "hosted" in pair and "shadow" in pair, "comparison attempts are incomplete")
        return pair, keys
    except (EvidenceError, KeyError, TypeError, ValueError):
        return None, []


def observation(args):
    chain = history(args)
    pairs = [input_pair(args.evidence / row[0]) for row in chain]
    used = Counter(run_id for _, keys in pairs for run_id, _attempt in keys)
    pr_records = []
    for sha, *_parents in chain:
        try:
            pr = read_json(args.evidence / sha / "pr.json")
            require(positive(pr.get("number")), "pull request number missing")
            pr_records.append(pr)
        except EvidenceError:
            pr_records.append(None)
    pr_numbers = Counter(pr["number"] for pr in pr_records if pr is not None)
    reports, streak = [], []
    for (sha, *parents), (pair, keys), pr in zip(chain, pairs, pr_records):
        try:
            require(pair is not None and pr is not None, "comparison or merged pull request evidence is missing")
            require(all(used[run_id] == 1 for run_id, _attempt in keys), "GitHub run or attempt reused across evidence records")
            require(pr_numbers[pr["number"]] == 1, "merged pull request reused across evidence records")
            report = count_pair(args, args.evidence / sha, sha, parents, pair, pr)
            require(not streak or timestamp(streak[-1]["merged_at"]) <= timestamp(report["merged_at"]),
                    "merge times go backwards in protected history")
        except (EvidenceError, KeyError, TypeError, ValueError, OSError, zipfile.BadZipFile, RuntimeError, OverflowError) as error:
            reason = str(error) if isinstance(error, EvidenceError) else "malformed or unreadable evidence"
            reports.append({"sha": sha, "matched": False, "reason": reason})
            streak = []
        else:
            reports.append(report)
            streak.append(report)
    potential = sum(item["hosted_comparison"]["heavy_elapsed_seconds"] for item in streak)
    supplemental = sum(item["hosted_comparison"]["heavy_elapsed_seconds"] for item in streak if item["supplemental"])
    span = seconds(timestamp(streak[0]["merged_at"]), timestamp(streak[-1]["merged_at"])) if streak else 0
    return {"eligible": len(streak) >= LANDINGS and span >= SPAN,
            "criteria": {"minimum_consecutive_landings": LANDINGS, "minimum_span_seconds": SPAN},
            "base": args.base, "tip": args.tip, "timing_basis": BASIS, "landings": reports,
            "approved_pins": {"caller_sha256": args.caller_sha256, "callee_sha": args.callee_sha,
                              "installation_config_sha256": args.installation_config_sha256,
                              "shadow_runner_group": args.shadow_group, "shadow_runner_ids": sorted(args.shadow_runner)},
            "current_streak": {"landings": len(streak), "span_seconds": span,
                               "first_sha": streak[0]["sha"] if streak else None,
                               "last_sha": streak[-1]["sha"] if streak else None,
                               "potential_hosted_heavy_seconds": potential, "potential_hosted_heavy_minutes": potential / 60,
                               "supplemental_hosted_heavy_seconds": supplemental,
                               "supplemental_hosted_heavy_minutes": supplemental / 60,
                               "normal_hosted_heavy_seconds": potential - supplemental,
                               "normal_hosted_heavy_minutes": (potential - supplemental) / 60,
                               "hosted_queue_seconds": sum(item["hosted_comparison"]["job_queue_seconds"] for item in streak),
                               "shadow_queue_seconds": sum(item["shadow"]["job_queue_seconds"] for item in streak),
                               "shadow_heavy_elapsed_seconds": sum(item["shadow"]["heavy_elapsed_seconds"] for item in streak),
                               "actual_hosted_seconds_displaced_during_shadow": 0,
                               "actual_hosted_minutes_displaced_during_shadow": 0}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence", type=Path)
    parser.add_argument("--repo-tree", type=Path, default=Path.cwd())
    parser.add_argument("--base", required=True, help="exclusive protected main SHA")
    parser.add_argument("--tip", required=True, help="inclusive protected main SHA")
    parser.add_argument("--caller-sha256", required=True, help="approved protected caller workflow file digest")
    parser.add_argument("--callee-sha", required=True, help="approved protected reusable workflow commit")
    parser.add_argument("--installation-config-sha256", required=True, help="approved installation config digest")
    parser.add_argument("--shadow-runner", action="append", required=True, metavar="ID:NAME")
    parser.add_argument("--shadow-group", type=int, required=True)
    parser.add_argument("--shadow-label", required=True)
    parser.add_argument("--shadow-prefix", default="")
    parser.add_argument("--shadow-admission-job")
    parser.add_argument("--supplement-workflow-id", type=int, help="published hosted supplement workflow ID")
    parser.add_argument("--supplement-workflow-blob", help="reviewed hosted supplement Git blob SHA")
    parser.add_argument("--supplement-protected-tip", help="later protected main SHA if the caller postdates --tip")
    args = parser.parse_args()
    if (not all(re.fullmatch(SHA, value) for value in (args.base, args.tip, args.callee_sha))
            or not all(re.fullmatch(HEX_DIGEST, value) for value in (args.caller_sha256, args.installation_config_sha256))
            or (args.supplement_protected_tip is not None and not re.fullmatch(SHA, args.supplement_protected_tip))
            or (args.supplement_workflow_blob is not None and not re.fullmatch(SHA, args.supplement_workflow_blob))
            or (args.supplement_workflow_id is not None and not positive(args.supplement_workflow_id))
            or not positive(args.shadow_group) or not args.shadow_label):
        parser.error("use the approved full SHAs, installation digests, runner group and label")
    runners = {}
    for runner in args.shadow_runner:
        match = re.fullmatch(r"([1-9]\d*):([A-Za-z0-9_.-]+)", runner)
        if not match or int(match[1]) in runners:
            parser.error("use unique ID:NAME values for the approved runners")
        runners[int(match[1])] = match[2]
    args.shadow_runner = runners
    try:
        print(json.dumps(observation(args), indent=2))
    except (EvidenceError, OSError, ValueError) as error:
        print(f"runner observation: {error if isinstance(error, EvidenceError) else 'unreadable evidence'}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
