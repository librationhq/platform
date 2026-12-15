#!/usr/bin/env python3
"""Observe the original scoped shadow run from a separate protected PR-target job."""

import argparse
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import stat
import sys
import time
from urllib.parse import urlencode

sys.path.insert(0, str(Path(__file__).resolve().parent))
import runner_availability_collect as collector
from runner_availability_collect import reader
from runner_slot_records.collect import REPO, get, response, rows

PREFIX = f"repos/{REPO}"
CALLER = ".github/workflows/runner-shadow.yml"
# Queries return only the identity needed by this process. No PR body, title, artifacts or logs.
SIDES = "head:(.head|{sha,ref,repo_id:.repo.id}),base:(.base|{ref,repo_id:.repo.id})"
PR = "{id,number,state,updated_at," + SIDES + "}"
ASSOCIATION = "{id,number," + SIDES + "}"
RUN_LIST = ("{total_count,workflow_runs:[.workflow_runs[] | if .display_title == MARKER then "
            "{id,run_attempt,workflow_id,path,event,head_branch,head_sha,created_at,"
            "repository:(.repository|{id,full_name}),head_repository:(.head_repository|{id,full_name}),"
            "pull_requests:(.pull_requests | map(" + ASSOCIATION + "))} else null end]}")
ACTIVITIES = ("opened", "synchronize", "reopened")
MARKER_RE = re.compile(
    r"availability-v1 [1-9][0-9]* (?:opened|synchronize|reopened) "
    r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z [0-9a-f]{40}"
)
POS_INT_RE = re.compile(r"[1-9][0-9]*")
MAX_CALLER_BYTES = 1024 * 1024
LIFECYCLE = """
query Lifecycle($number:Int!) {
  repository(owner:"librationhq",name:"platform") {
    databaseId nameWithOwner pullRequest(number:$number) {
      number fullDatabaseId timelineItems(last:2,itemTypes:[
        CLOSED_EVENT,REOPENED_EVENT,MERGED_EVENT,HEAD_REF_FORCE_PUSHED_EVENT,HEAD_REF_DELETED_EVENT,HEAD_REF_RESTORED_EVENT
      ]) { nodes { __typename
        ... on ClosedEvent {createdAt} ... on ReopenedEvent {createdAt} ... on MergedEvent {createdAt}
        ... on HeadRefForcePushedEvent {createdAt} ... on HeadRefDeletedEvent {createdAt}
        ... on HeadRefRestoredEvent {createdAt}
      } }
    }
  }
}"""


def now():
    return datetime.now(timezone.utc).replace(microsecond=0)


def _parse_positive_int(raw, reason):
    reader.require(isinstance(raw, str) and POS_INT_RE.fullmatch(raw), reason)
    return int(raw)


def _escape_annotation(text):
    reader.require(isinstance(text, str) and bool(text), "invalid workflow annotation")
    cleaned = text.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
    cleaned = "".join(" " if ord(ch) < 0x20 or ord(ch) == 0x7F else ch for ch in cleaned)
    while "::" in cleaned:
        cleaned = cleaned.replace("::", ": :")
    while "##[" in cleaned:
        cleaned = cleaned.replace("##[", "# #[")
    return cleaned


def _require_safe_line(text, reason):
    reader.require(
        isinstance(text, str)
        and bool(text)
        and all(0x20 <= ord(ch) <= 0x7E for ch in text)
        and "::" not in text
        and "##[" not in text
        and "`" not in text,
        reason,
    )
    return text


def _append_step_summary(summary_env, alert_text, timing_line):
    summary_path = Path(summary_env)
    reader.require(summary_path.is_absolute() and not summary_path.is_symlink(), "unsafe step summary path")
    flags = (
        os.O_WRONLY
        | os.O_APPEND
        | os.O_CREAT
        | getattr(os, "O_NOFOLLOW", 0)
        | getattr(os, "O_NONBLOCK", 0)
    )
    fd = os.open(str(summary_path), flags, 0o600)
    try:
        info = os.fstat(fd)
        reader.require(stat.S_ISREG(info.st_mode), "step summary must be a regular file")
        with os.fdopen(fd, "a", encoding="utf-8") as out:
            fd = None
            safe_summary_alert = alert_text.replace("`", "'")
            print(safe_summary_alert, "\n\n`" + timing_line + "`", file=out)
    finally:
        if fd is not None:
            os.close(fd)


def fresh(app, path, query):
    at, body = get(app, path, query)
    reader.require(timedelta(0) <= now() - reader.timestamp(at) <= reader.FRESH, "stale metadata")
    return body


def event_context(policy, caller):
    env = os.environ
    repo = policy["repository"]
    reader.validate_policy(policy)
    caller_sha = policy["caller_sha256"]
    reader.require(isinstance(caller_sha, str) and re.fullmatch(r"[0-9a-f]{64}", caller_sha), "wrong caller")
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    fd = os.open(str(caller), flags)
    try:
        info = os.fstat(fd)
        reader.require(stat.S_ISREG(info.st_mode), "wrong caller")
        with os.fdopen(fd, "rb") as stream:
            fd = None
            caller_bytes = stream.read(MAX_CALLER_BYTES + 1)
    finally:
        if fd is not None:
            os.close(fd)
    reader.require(len(caller_bytes) <= MAX_CALLER_BYTES, "wrong caller")
    reader.require(policy["workflow_path"] == CALLER
                   and sha256(caller_bytes).hexdigest() == caller_sha, "wrong caller")
    reader.require(env["GITHUB_EVENT_NAME"] == "pull_request_target" and env["GITHUB_REF"] == "refs/heads/main"
                   and env["GITHUB_REPOSITORY"] == repo["full_name"] == REPO
                   and env["GITHUB_REPOSITORY_ID"] == env["PR_HEAD_REPO_ID"] == env["PR_BASE_REPO_ID"] == str(repo["id"])
                   and env["GITHUB_BASE_REF"] == "main",
                   "wrong observer or checkout")
    number = _parse_positive_int(env["PR_NUMBER"], "wrong event")
    pr_id = _parse_positive_int(env["PR_ID"], "wrong event")
    action, stamp = env["PR_ACTION"], env["PR_UPDATED_AT"]
    head = env["PR_HEAD_SHA"]
    head_ref = env["GITHUB_HEAD_REF"]
    reader.require(
        isinstance(head_ref, str)
        and 1 <= len(head_ref) <= 256
        and all(0x20 <= ord(ch) <= 0x7E for ch in head_ref)
        and "::" not in head_ref
        and "##[" not in head_ref,
        "wrong event",
    )
    reader.require(reader.positive_id(number) and reader.positive_id(pr_id) and action in ACTIVITIES
                   and reader.timestamp(stamp) <= now(), "wrong event")
    for sha in (head, env["GITHUB_SHA"], env["OPERATOR_SHA"]):
        reader.require(re.fullmatch(r"[a-f0-9]{40}", sha) and sha != "0" * 40, "missing checkout identity")
    expected = dict(id=pr_id, number=number, state="open", updated_at=stamp,
                    base=dict(ref="main", repo_id=repo["id"]),
                    head=dict(sha=head, ref=head_ref, repo_id=repo["id"]))
    marker = f"availability-v1 {number} {action} {stamp} {head}"
    reader.require(MARKER_RE.fullmatch(marker), "invalid occurrence marker")
    return expected, action, marker


def selected(app, policy, pr, marker):
    reader.require(isinstance(marker, str) and MARKER_RE.fullmatch(marker), "invalid occurrence marker")
    query = urlencode(dict(per_page=100, page=1, event="pull_request", head_sha=pr["head"]["sha"]))
    path = f"{PREFIX}/actions/workflows/{policy['workflow_id']}/runs?{query}"
    projection = RUN_LIST.replace("MARKER", json.dumps(marker))
    matches = [run for run in rows(fresh(app, path, projection), "workflow_runs") if run is not None]
    reader.require(len(matches) <= 1, "ambiguous occurrence")
    if not matches:
        return None
    run = matches[0]
    reader.require(isinstance(run, dict), "wrong source")
    reader.validate_run(policy, run, run["id"])
    reader.require(run["event"] == "pull_request" and run["path"] == CALLER
                   and run["head_branch"] == pr["head"]["ref"] and run["head_sha"] == pr["head"]["sha"]
                   and reader.timestamp(pr["updated_at"]) <= reader.timestamp(run["created_at"]) <= now(),
                   "wrong source")
    association = {key: pr[key] for key in ("id", "number", "head", "base")}
    reader.require(run["pull_requests"] in ([], [association]), "contradictory PR association")
    return run


def current(app, pr):
    observed = fresh(app, f"{PREFIX}/pulls/{pr['number']}", PR)
    reader.require(isinstance(observed, dict) and "updated_at" in observed, "stale PR record")
    updated = observed.pop("updated_at")
    updated_at = reader.timestamp(updated)
    reader.require(reader.timestamp(pr["updated_at"]) <= updated_at <= now(), "stale PR record")
    return observed == {k: v for k, v in pr.items() if k != "updated_at"}


def verify_lifecycle(app, pr, action):
    at, result = response([str(app), "api", "--method", "POST", "--include", "--header", "Cache-Control: no-cache",
                           "graphql", "-f", "query=" + LIFECYCLE, "-F", f"number={pr['number']}"])
    current_time = now()
    reader.require(isinstance(result, dict) and timedelta(0) <= current_time - reader.timestamp(at) <= reader.FRESH
                   and not result.get("errors"), "invalid lifecycle read")
    repo = result["data"]["repository"]
    target = repo["pullRequest"]
    full_id = target["fullDatabaseId"]
    reader.require(type(full_id) is not bool and isinstance(full_id, (int, str))
                   and POS_INT_RE.fullmatch(str(full_id)) and int(str(full_id)) == pr["id"],
                   "unrelated lifecycle")
    reader.require(repo["nameWithOwner"] == REPO and reader.same_id(repo["databaseId"], pr["base"]["repo_id"])
                   and reader.same_id(target["number"], pr["number"]),
                   "unrelated lifecycle")
    events = target["timelineItems"]["nodes"]
    reader.require(isinstance(events, list) and len(events) <= 2, "unbounded lifecycle")
    stamp = reader.timestamp(pr["updated_at"])
    since = []
    for event in events:
        reader.require(isinstance(event, dict) and isinstance(event.get("__typename"), str), "invalid lifecycle node")
        event_at = reader.timestamp(event["createdAt"])
        reader.require(event_at <= current_time, "future lifecycle event")
        if event_at >= stamp:
            since.append(event)
    expected = [{"__typename": "ReopenedEvent", "createdAt": pr["updated_at"]}] if action == "reopened" else []
    reader.require(since == expected, "ambiguous PR lifecycle")


def sample(app, inventory, policy, pr, run_id):
    evidence = collector.collect(app, inventory, policy, run_id, 1)
    run = evidence["latest"]["body"]
    reader.require(run["event"] == "pull_request" and run["path"] == CALLER
                   and run["head_sha"] == pr["head"]["sha"] and run["head_branch"] == pr["head"]["ref"],
                   "source identity changed")
    if run["run_attempt"] != 1:
        return "superseded", None, evidence
    if run["status"] == "completed":
        return "terminal", None, evidence
    alert = reader.diagnostic(policy, evidence, run_id, 1, reader.timestamp(evidence["evaluated_at"]))
    if alert:
        return "stalled", alert, evidence
    if run["status"] in reader.WAITING and not run.get("referenced_workflows"):
        return "waiting", None, evidence
    for job in evidence["jobs"]["body"]["jobs"]:
        if job["name"] == reader.ADMISSION:
            if job["status"] == "completed" and job["conclusion"] != "success":
                return "terminal", None, evidence
        elif job["status"] in {"in_progress", "completed"} or reader.positive_id(job["runner_id"]):
            return "progress", None, evidence
    return "waiting", None, evidence


def queue_origin(evidence):
    jobs = evidence["jobs"]["body"]["jobs"]
    admission = next((job for job in jobs if job["name"] == reader.ADMISSION and job["conclusion"] == "success"), None)
    suites = [reader.timestamp(job["created_at"]) for job in jobs if job["name"] in reader.SUITES]
    return max(reader.timestamp(admission["completed_at"]), min(suites)) if admission and suites else None


def deliver(policy, run_id, pr, evidence, alert):
    since = queue_origin(evidence)
    reader.require(since is not None, "missing queue origin")
    written = now()
    age = int((written - since).total_seconds())
    reader.require(age >= int(reader.TEN_MINUTES.total_seconds()), "queue age below diagnostic threshold")
    timing = (f"source={run_id}/1 pr={pr['number']} head={pr['head']['sha']} workflow_sha={os.environ['GITHUB_SHA']} "
              f"operator_sha={os.environ['OPERATOR_SHA']} "
              f"queue_since={since:%Y-%m-%dT%H:%M:%SZ} jobs_read={evidence['jobs']['at']} "
              f"run_read={evidence['latest']['at']} emitted_at={written:%Y-%m-%dT%H:%M:%SZ} queue_age_s={age}")
    inventory = evidence["inventory"]
    clocks = (since + reader.TEN_MINUTES, reader.timestamp(evidence["jobs"]["at"]),
              reader.timestamp(evidence["evaluated_at"]))
    if inventory and reader.runner_state(policy, inventory, *clocks) != reader.runner_state(policy, None, *clocks):
        runner = inventory["body"]["runners"][0]
        timing += (f" inventory_at={inventory['at']} group_id={policy['runner_group']['id']}"
                   f" runner_id={runner['id']} status={runner['status']} busy={str(runner['busy']).lower()}")
    else:
        timing += " inventory=unknown"
    timing = _require_safe_line(timing, "unsafe timing metadata")
    safe_alert = _escape_annotation(alert)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        _append_step_summary(os.environ["GITHUB_STEP_SUMMARY"], safe_alert, timing)
    print(timing)
    print(f"::error::{safe_alert}")
    return 1


def watch(app, inventory, policy, caller):
    reader.require(app.is_absolute() and (inventory is None or inventory.is_absolute()), "wrong wrapper")
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        summary_path = Path(os.environ["GITHUB_STEP_SUMMARY"])
        reader.require(summary_path.is_absolute(), "unsafe step summary path")
        try:
            info = os.lstat(summary_path)
        except FileNotFoundError:
            pass
        else:
            reader.require(stat.S_ISREG(info.st_mode), "unsafe step summary path")
    pr, action, marker = event_context(policy, caller)
    attempt = _parse_positive_int(os.environ["GITHUB_RUN_ATTEMPT"], "invalid observer attempt")
    reader.require(reader.positive_id(attempt), "invalid observer attempt")
    if attempt > 1:
        print("Observer rerun. The original occurrence owns its diagnostic.")
        return 0
    start = time.monotonic()
    bound = None
    bad_sample_since = None
    delay = 10
    while time.monotonic() - start < 18 * 60:
        if bound is None:
            if not current(app, pr):
                print("PR superseded or closed.")
                return 0
            run = selected(app, policy, pr, marker)
            if run is None:
                reader.require(time.monotonic() - start < 90, "source unavailable")
                time.sleep(10)
                continue
            if run["run_attempt"] != 1:
                print("Source superseded by a rerun.")
                return 0
            bound = run["id"]
        try:
            state, alert, evidence = sample(app, None, policy, pr, bound)
        except collector.ERRORS:
            # Admission and the ten job rows need not materialize atomically.
            if bad_sample_since is None:
                bad_sample_since = time.monotonic()
            if time.monotonic() - bad_sample_since >= 30:
                raise
            time.sleep(10)
            continue
        bad_sample_since = None
        if alert:
            if not current(app, pr):
                print("PR superseded or closed.")
                return 0
            try:
                verify_lifecycle(app, pr, action)
            except ValueError as err:
                if str(err) == "ambiguous PR lifecycle" and not current(app, pr):
                    print("PR superseded or closed.")
                    return 0
                raise
            if not current(app, pr):
                print("PR superseded or closed.")
                return 0
            confirmed = selected(app, policy, pr, marker)
            reader.require(confirmed is not None and confirmed["id"] == bound, "source disappeared")
            if confirmed["run_attempt"] != 1:
                print("Source superseded by a rerun.")
                return 0
            state, alert, evidence = sample(app, inventory, policy, pr, bound)
            if alert:
                return deliver(policy, bound, pr, evidence, alert)
        if state in {"superseded", "terminal", "progress"}:
            print("Source " + state + ".")
            return 0
        origin = queue_origin(evidence)
        wait = delay
        if origin:
            deadline = origin + reader.TEN_MINUTES
            if reader.timestamp(evidence["jobs"]["at"]) < deadline:
                wait = min(delay, max(1, (deadline - now()).total_seconds()))
        time.sleep(wait)
        delay = min(delay * 2, 90 if origin else 20)
    raise ValueError("observation window expired")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--gh-app", required=True, type=Path)
    cli.add_argument("--inventory-app", type=Path, help="optional separately authorized group GET wrapper")
    cli.add_argument("--policy", required=True, type=Path)
    cli.add_argument("--caller", required=True, type=Path, help="protected caller bytes from the event base")
    args = cli.parse_args()
    try:
        return watch(args.gh_app, args.inventory_app, reader.read_json(args.policy), args.caller)
    except collector.ERRORS:
        print("Runner availability observation could not be verified.", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
