#!/usr/bin/env python3
"""Evaluate a read-only GitHub snapshot for the #657 ten-minute diagnostic."""

import argparse
from datetime import datetime, timedelta
import json
import os
from pathlib import Path
import re
import stat
import sys

TEN_MINUTES = timedelta(minutes=10)
FRESH = timedelta(minutes=1)
SUITES = {f"shadow / suite {number} of 8" for number in range(1, 9)}
ADMISSION = "shadow / admission"
JOB_NAMES = SUITES | {ADMISSION, "shadow / fixed"}
WAITING = {"queued", "requested", "waiting", "pending"}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def timestamp(value):
    require(
        isinstance(value, str) and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z", value),
        "expected a UTC record timestamp",
    )
    return datetime.fromisoformat(value)


def positive_id(value):
    return type(value) is int and value > 0


def same_id(actual, expected):
    return positive_id(actual) and actual == expected


def empty_id(value):
    return value is None or (type(value) is int and value == 0)


def validate_policy(policy):
    repo = policy["repository"]
    require(positive_id(repo["id"]) and re.fullmatch(r"[a-zA-Z0-9_.-]+/[a-zA-Z0-9_.-]+", repo["full_name"]),
            "invalid repository pin")
    workflow = r"\.github/workflows/[a-zA-Z0-9_.-]+\.ya?ml"
    require(positive_id(policy["workflow_id"]) and re.fullmatch(workflow, policy["workflow_path"]),
            "invalid caller pin")
    require(re.fullmatch(re.escape(repo["full_name"]) + "/" + workflow + r"@[0-9a-f]{40}", policy["callee_path"]),
            "invalid pinned reusable workflow")
    for identity in (policy["runner_group"], policy["runner"]):
        require(positive_id(identity["id"]) and isinstance(identity["name"], str) and identity["name"],
                "invalid runner identity pin")
    label = policy["runner"]["label"]
    require(isinstance(label, str) and label, "invalid runner label pin")


def validate_run(policy, run, run_id):
    repo = policy["repository"]
    for field in ("repository", "head_repository"):
        require(same_id(run[field]["id"], repo["id"]) and run[field]["full_name"] == repo["full_name"],
                "run repository does not match")
    require(same_id(run["id"], run_id) and positive_id(run["run_attempt"]), "run identity does not match")
    require(same_id(run["workflow_id"], policy["workflow_id"])
            and run["path"].split("@", 1)[0] == policy["workflow_path"], "caller workflow does not match")
    require(run["event"] == "pull_request" or (run["event"] == "push" and run["head_branch"] == "main"),
            "run event is outside the trial")
    require(re.fullmatch(r"[0-9a-f]{40}", run["head_sha"]), "invalid run head")


def assigned(job, policy):
    runner = policy["runner"]
    group = policy["runner_group"]
    require(empty_id(job["runner_group_id"]) or same_id(job["runner_group_id"], group["id"]),
            "job group ID does not match")
    require(job["runner_group_name"] in (None, "", group["name"]), "job group name does not match")
    if empty_id(job["runner_id"]):
        require(job["runner_name"] in (None, ""), "job runner fields disagree")
        require(job["status"] != "in_progress", "running job lacks runner identity")
        if job["status"] == "completed":
            require(job["conclusion"] in {"cancelled", "skipped"}, "completed job lacks runner identity")
        return False
    require(same_id(job["runner_id"], runner["id"]) and job["runner_name"] == runner["name"],
            "job runner does not match")
    if job["status"] in {"in_progress", "completed"}:
        require(same_id(job["runner_group_id"], group["id"]) and job["runner_group_name"] == group["name"],
                "started job lacks the scoped group")
    return True


def job_records(policy, run, body, jobs_at):
    jobs = body["jobs"]
    require(isinstance(jobs, list) and type(body["total_count"]) is int and body["total_count"] == len(jobs),
            "incomplete exact-attempt job list")
    seen_ids = set()
    records = {}
    run_created = timestamp(run["created_at"])
    for job in jobs:
        name = job["name"]
        require(name in JOB_NAMES and name not in records and positive_id(job["id"]) and job["id"] not in seen_ids,
                "unexpected or duplicate job")
        require(same_id(job["run_id"], run["id"]) and same_id(job["run_attempt"], run["run_attempt"])
                and job["head_sha"] == run["head_sha"], "job belongs to a different run, attempt or head")
        seen_ids.add(job["id"])
        created = timestamp(job["created_at"])
        require(run_created <= created <= jobs_at, "job creation outside the observation")
        status = job["status"]
        completed = None
        if status == "completed":
            completed = timestamp(job["completed_at"])
            require(isinstance(job["conclusion"], str) and job["conclusion"] and created <= completed <= jobs_at,
                    "inconsistent completed job")
        else:
            require(status in WAITING | {"in_progress"} and job["conclusion"] is None and job["completed_at"] is None,
                    "inconsistent unfinished job")
        if job["started_at"] is not None:
            # Queued records may carry a placeholder here. Status and assigned identity establish progress.
            started = timestamp(job["started_at"])
            require(created <= started <= (completed or jobs_at), "job start outside the observation")
        is_assigned = False
        if name != ADMISSION:
            require(job["labels"] == [policy["runner"]["label"]], "job label does not match")
            is_assigned = assigned(job, policy)
        elif status == "completed" and job["conclusion"] == "success":
            runner_id = job["runner_id"]
            require(positive_id(runner_id) and job["runner_name"] == f"GitHub Actions {runner_id}"
                    and type(job["runner_group_id"]) is int and job["runner_group_id"] == 0
                    and job["runner_group_name"] == "GitHub Actions" and job["labels"] == ["ubuntu-latest"],
                    "admission did not use the expected GitHub-hosted runner")
        records[name] = (status, job["conclusion"], created, completed, is_assigned)
    return records


def runner_state(policy, inventory, deadline, jobs_at, evaluated_at):
    """Inventory may be unavailable without invalidating the separately observed queue."""
    try:
        expected_endpoint = ("/orgs/" + policy["repository"]["full_name"].split("/")[0]
                             + f"/actions/runner-groups/{policy['runner_group']['id']}/runners")
        at = timestamp(inventory["at"])
        require(inventory["endpoint"] == expected_endpoint and deadline <= at <= jobs_at
                and evaluated_at - at <= FRESH, "inventory is outside the observation")
        body = inventory["body"]
        require(same_id(body["total_count"], 1) and isinstance(body["runners"], list)
                and len(body["runners"]) == 1, "inventory is not the one-slot group")
        runner = body["runners"][0]
        pin = policy["runner"]
        require(same_id(runner["id"], pin["id"]) and runner["name"] == pin["name"]
                and any(label["name"] == pin["label"] and label["type"] == "custom" for label in runner["labels"]),
                "inventory does not match the scoped runner")
        require(type(runner["busy"]) is bool, "inventory busy flag is missing")
        if runner["status"] == "online":
            return "GitHub reported the scoped runner online and " + ("busy" if runner["busy"] else "idle")
        if runner["status"] == "offline":
            return "GitHub reported the scoped runner offline"
    except (KeyError, TypeError, ValueError):
        pass
    return "the GitHub runner state was unknown"


def diagnostic(policy, evidence, run_id, attempt, evaluated_at):
    validate_policy(policy)
    latest = evidence["latest"]
    run = latest["body"]
    latest_at = timestamp(latest["at"])
    require(timedelta(0) <= evaluated_at - latest_at <= FRESH, "latest run read is stale or in the future")
    validate_run(policy, run, run_id)
    require(run["run_attempt"] >= attempt, "latest run does not match the requested attempt")
    if run["run_attempt"] > attempt or run["status"] == "completed":
        return None
    require(run["status"] in WAITING | {"in_progress"} and run["conclusion"] is None,
            "inconsistent unfinished attempt")
    references = run.get("referenced_workflows")
    if run["status"] in WAITING and references in (None, []):
        return None  # The hosted admission may not have materialized yet.
    callee = policy["callee_path"]
    require(isinstance(references, list) and len(references) == 1 and references[0]["path"] == callee
            and references[0]["sha"] == callee.rsplit("@", 1)[1], "pinned reusable workflow was not observed")
    jobs = evidence["jobs"]
    jobs_at = timestamp(jobs["at"])
    require(jobs_at <= latest_at and evaluated_at - jobs_at <= FRESH, "exact-attempt job read is stale or unordered")
    records = job_records(policy, run, jobs["body"], jobs_at)
    admission = records.pop(ADMISSION, None)
    if admission is None or admission[:2] != ("completed", "success"):
        return None
    if any(status in {"in_progress", "completed"} or claimed for status, _, _, _, claimed in records.values()):
        return None  # This attempt has an assignment, progress or a terminal job, including cancellation.
    require(records.keys() == JOB_NAMES - {ADMISSION}, "waiting job list lacks trial roles")
    if any(record[0] != "queued" for record in records.values()):
        return None
    deadline = max(admission[3], min(records[suite][2] for suite in SUITES)) + TEN_MINUTES
    if jobs_at < deadline:
        return None
    state = runner_state(policy, evidence.get("inventory"), deadline, jobs_at, evaluated_at)
    return f"No runner had taken the suite at the observation after at least ten minutes, and {state}."


def _is_darwin_root_compat_symlink(ancestor):
    if sys.platform != "darwin":
        return False
    if ancestor.parent != Path("/") or ancestor.name not in {"var", "tmp", "etc"}:
        return False
    try:
        target = os.readlink(ancestor)
    except OSError:
        return False
    return target == f"private/{ancestor.name}"


def _reject_symlinks(path):
    raw_str = os.fspath(path)
    require(bool(raw_str), "empty evidence path")
    raw = Path(raw_str)
    full = raw if raw.is_absolute() else Path(os.getcwd()) / raw
    parts = full.parts
    require(bool(parts), "empty evidence path")
    cur = Path(parts[0])
    last_idx = len(parts) - 1
    for idx in range(1, len(parts)):
        part = parts[idx]
        if part == ".":
            continue
        if part == "..":
            require(cur.is_dir(), "invalid parent traversal in evidence path")
            cur = cur.parent
            continue
        cur = cur / part
        if cur.is_symlink():
            if idx < last_idx and _is_darwin_root_compat_symlink(cur):
                cur = Path("/") / "private" / part
                continue
            raise ValueError("symlinked evidence path is not allowed")
    return cur


def read_json(path):
    def unique_fields(pairs):
        fields = dict(pairs)
        require(len(fields) == len(pairs), "duplicate JSON field")
        return fields

    def reject_constant(token):
        raise ValueError(f"non-standard JSON constant: {token}")

    safe_path = _reject_symlinks(Path(path))
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(safe_path, flags)
    try:
        require(stat.S_ISREG(os.fstat(fd).st_mode), "screened record must be a regular file")
        with os.fdopen(fd, "r", encoding="utf-8") as stream:
            fd = -1
            raw = stream.read(65_537)
    finally:
        if fd >= 0:
            os.close(fd)
    require(len(raw) <= 65_536, "screened record is too large")
    return json.loads(raw, object_pairs_hook=unique_fields, parse_constant=reject_constant)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--policy", required=True, type=Path, help="independently pinned trial policy JSON")
    parser.add_argument("--run-id", required=True, type=int)
    parser.add_argument("--attempt", required=True, type=int)
    parser.add_argument("--evaluated-at", required=True, help="trusted evaluator time in UTC (YYYY-MM-DDTHH:MM:SSZ)")
    parser.add_argument("evidence", type=Path, help="screened read-only GitHub snapshot JSON")
    args = parser.parse_args()
    try:
        require(positive_id(args.run_id) and positive_id(args.attempt), "invalid requested run or attempt")
        alert = diagnostic(read_json(args.policy), read_json(args.evidence),
                           args.run_id, args.attempt, timestamp(args.evaluated_at))
    except (AttributeError, KeyError, TypeError, OSError, ValueError, RecursionError):
        print("Runner availability evidence could not be verified.", file=sys.stderr)
        return 2
    if alert:
        print(alert)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
