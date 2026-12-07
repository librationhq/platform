#!/usr/bin/env python3
"""Capture one off-runner availability observation through explicitly authorized read-only wrappers."""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys

# Isolated Python omits the script directory. Load only the installed operator checkout.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import runner_availability as reader
from runner_slot_records.collect import PAGE, REPO, get, rows


JOB_FIELDS = (
    "id run_id run_attempt head_sha name status conclusion created_at started_at completed_at "
    "labels runner_id runner_name runner_group_id runner_group_name"
).split()
RUN_FIELDS = (
    "id run_attempt workflow_id path event head_branch head_sha status conclusion created_at "
    "repository head_repository referenced_workflows"
).split()


def fields(names):
    # Keep missing fields absent, in particular nullable runner identities in queued job records.
    return f"with_entries(select(.key as $key | {json.dumps(names)} | index($key) != null))"


JOBS = "{total_count,jobs:(.jobs | map(" + fields(JOB_FIELDS) + "))}"
RUN = (
    fields(RUN_FIELDS)
    + " | (.repository,.head_repository) |= "
    + fields(["id", "full_name"])
    + ' | if (.referenced_workflows | type) == "array" then .referenced_workflows |= map('
    + fields(["path", "sha"])
    + ') elif .referenced_workflows == null then . else error("invalid reusable workflows") end'
)
RUNNERS = (
    "{total_count,runners:(.runners | map("
    + fields(["id", "name", "status", "busy", "labels"])
    + " | .labels |= map("
    + fields(["name", "type"])
    + ")))}"
)
ERRORS = (
    OSError,
    subprocess.SubprocessError,
    TypeError,
    KeyError,
    ValueError,
    AttributeError,
    OverflowError,
    RecursionError,
)


def inventory(app, policy):
    if app is None:
        return None
    group = policy["runner_group"]["id"]
    endpoint = f"orgs/{REPO.split('/')[0]}/actions/runner-groups/{group}/runners"
    try:
        at, body = get(app, endpoint + PAGE, RUNNERS)
        members = rows(body, "runners")
        pin = policy["runner"]
        if (
            len(members) == 1
            and isinstance(members[0], dict)
            and reader.same_id(members[0]["id"], pin["id"])
            and members[0]["name"] == pin["name"]
        ):
            return {"endpoint": "/" + endpoint, "at": at, "body": body}
    except ERRORS:
        pass  # The independently authenticated queue remains usable with unknown inventory.
    return None


def queue(app, run_id, attempt):
    endpoint = f"repos/{REPO}/actions/runs/{run_id}"
    at, jobs = get(app, f"{endpoint}/attempts/{attempt}/jobs{PAGE}", JOBS)
    records = rows(jobs, "jobs")
    required = set(JOB_FIELDS)
    reader.require(
        all(
            isinstance(row, dict)
            and row.keys() == required
            and reader.same_id(row["run_id"], run_id)
            and reader.same_id(row["run_attempt"], attempt)
            for row in records
        ),
        "incomplete jobs or wrong attempt",
    )
    latest_at, run = get(app, endpoint, RUN)
    reader.require(
        isinstance(run, dict)
        and set(RUN_FIELDS) - {"referenced_workflows"} <= run.keys()
        and reader.same_id(run["id"], run_id),
        "incomplete or unrelated run",
    )
    return {"at": at, "body": jobs}, {"at": latest_at, "body": run}


def collect(app, inventory_app, policy, run_id, attempt):
    reader.validate_policy(policy)
    reader.require(
        policy["repository"]["full_name"] == REPO
        and reader.positive_id(run_id)
        and reader.positive_id(attempt),
        "invalid repository or attempt pin",
    )
    reader.require(
        app.is_absolute() and (inventory_app is None or inventory_app.is_absolute()),
        "expected an absolute authorized wrapper path",
    )
    group = inventory(inventory_app, policy)
    jobs, latest = queue(app, run_id, attempt)
    now = datetime.now(timezone.utc).replace(microsecond=0)
    jobs_at = reader.timestamp(jobs["at"])
    reader.require(
        now - reader.FRESH <= jobs_at <= reader.timestamp(latest["at"]) <= now,
        "stale or unordered queue response",
    )
    if group and not now - reader.FRESH <= reader.timestamp(group["at"]) <= jobs_at:
        group = None
    evidence = {
        "inventory": group,
        "jobs": jobs,
        "latest": latest,
        "evaluated_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    reader.diagnostic(policy, evidence, run_id, attempt, now)
    return evidence


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--gh-app", type=Path, required=True, help="authorized repository Actions read wrapper"
    )
    parser.add_argument(
        "--inventory-app", type=Path, help="existing authorized organization runner read wrapper"
    )
    parser.add_argument("--policy", type=Path, required=True)
    parser.add_argument("--run-id", type=int, required=True)
    parser.add_argument("--attempt", type=int, required=True)
    args = parser.parse_args()
    try:
        evidence = collect(
            args.gh_app, args.inventory_app, reader.read_json(args.policy), args.run_id, args.attempt
        )
        output = json.dumps(evidence, separators=(",", ":"))
        reader.require(len(output.encode("utf-8")) + 1 <= 65536, "screened observation is too large")
    except ERRORS:
        print("Runner availability evidence could not be collected.", file=sys.stderr)
        return 2
    print(output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
