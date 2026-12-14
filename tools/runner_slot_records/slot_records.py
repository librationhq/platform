#!/usr/bin/env python3
"""Check recorded one-slot job adjacency under separately verified trial scope."""

import argparse
import errno
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import re
import stat
import sys
from types import ModuleType

REPO = "librationhq/platform"
CALLER = ".github/workflows/runner-shadow.yml"
CALLEE = f"{REPO}/.github/workflows/runner-guest-jobs.yml"
PREFIX = "shadow / "
READER_HASH = "ac9221653d262f1a2e10b4f8f9f1d51a2f3f4ecd635d61f5863b6bd561a2bf8c"
TERMINAL = {"action_required", "cancelled", "failure", "neutral", "skipped", "stale", "success", "timed_out",
            "startup_failure"}


class Refusal(Exception):
    pass


def require(condition, reason):
    if not condition:
        raise Refusal(reason)


def positive(value):
    return type(value) is int and value > 0


def no_identity(value):
    return value is None or (type(value) is int and value == 0)


_SYMLINK_OPEN_ERRNOS = frozenset({
    errno.ELOOP,
    errno.ENOTDIR,
    getattr(errno, "EMLINK", errno.ELOOP),
})


def _open_parent_dir_fd(path):
    raw_str = os.fspath(path)
    require(bool(raw_str), "empty evidence path")
    raw = Path(raw_str)
    is_abs = raw.is_absolute()
    parts = list(raw.parts[1:] if is_abs else raw.parts)
    require(bool(parts), "empty evidence path")
    basename = parts[-1]
    require(basename not in ("", ".", ".."), "evidence path must name a file")
    parent_parts = parts[:-1]

    dir_access = getattr(os, "O_SEARCH", getattr(os, "O_PATH", os.O_RDONLY))
    dir_flags = dir_access | getattr(os, "O_DIRECTORY", 0) | getattr(os, "O_NOFOLLOW", 0)
    try:
        cur_fd = os.open("/" if is_abs else ".", dir_access | getattr(os, "O_DIRECTORY", 0))
    except OSError as exc:
        raise Refusal("evidence directory could not be opened safely") from exc
    try:
        for idx, part in enumerate(parent_parts):
            if part == ".":
                continue
            try:
                next_fd = os.open(part, dir_flags, dir_fd=cur_fd)
            except OSError as exc:
                if (
                    exc.errno in _SYMLINK_OPEN_ERRNOS
                    and sys.platform == "darwin"
                    and is_abs
                    and idx == 0
                    and part in {"var", "tmp", "etc"}
                ):
                    try:
                        link_target = os.readlink(part, dir_fd=cur_fd)
                    except OSError:
                        link_target = ""
                    if link_target == f"private/{part}":
                        try:
                            priv_fd = os.open("private", dir_flags, dir_fd=cur_fd)
                            try:
                                next_fd = os.open(part, dir_flags, dir_fd=priv_fd)
                            finally:
                                os.close(priv_fd)
                        except OSError as inner:
                            raise Refusal("symlinked evidence path is not allowed") from inner
                    else:
                        raise Refusal("symlinked evidence path is not allowed") from exc
                elif exc.errno in _SYMLINK_OPEN_ERRNOS:
                    raise Refusal("symlinked evidence path is not allowed") from exc
                else:
                    raise Refusal("evidence path could not be opened safely") from exc
            if not stat.S_ISDIR(os.fstat(next_fd).st_mode):
                os.close(next_fd)
                raise Refusal("symlinked evidence path is not allowed")
            os.close(cur_fd)
            cur_fd = next_fd
        return cur_fd, basename
    except BaseException:
        os.close(cur_fd)
        raise


def read(path):
    def unique(pairs):
        fields = dict(pairs)
        require(len(fields) == len(pairs), "duplicate JSON field")
        return fields

    def reject_constant(token):
        raise Refusal(f"non-standard JSON constant: {token}")

    def parse_finite_float(token):
        value = float(token)
        require(math.isfinite(value), f"non-finite JSON float: {token}")
        return value

    parent_fd, basename = _open_parent_dir_fd(Path(path))
    try:
        flags = (
            os.O_RDONLY
            | getattr(os, "O_NOFOLLOW", 0)
            | getattr(os, "O_NONBLOCK", 0)
        )
        try:
            fd = os.open(basename, flags, dir_fd=parent_fd)
        except OSError as exc:
            if exc.errno in _SYMLINK_OPEN_ERRNOS:
                raise Refusal("symlinked evidence path is not allowed") from exc
            raise Refusal("evidence path could not be opened safely") from exc
        try:
            require(stat.S_ISREG(os.fstat(fd).st_mode), "evidence path must be a regular file")
            with os.fdopen(fd, "rb") as file:
                fd = -1
                data = file.read(4_194_305)
        finally:
            if fd >= 0:
                os.close(fd)
    finally:
        os.close(parent_fd)
    require(len(data) <= 4_194_304, "receipt exceeds the controlled cohort size")
    return json.loads(
        data,
        object_pairs_hook=unique,
        parse_constant=reject_constant,
        parse_float=parse_finite_float,
    )


def load_reader(path):
    code = path.read_bytes()
    require(sha256(code).hexdigest() == READER_HASH, "checkout reader does not match approved #880")
    module = ModuleType("runner_shadow")
    sys.modules[module.__name__] = module
    exec(compile(code, str(path), "exec"), module.__dict__)
    return module


def page(body, field):
    rows = body[field]
    count = body["total_count"]
    require(type(count) is int and isinstance(rows, list) and count == len(rows) < 100,
            "inventory incomplete or over one page")
    return rows


def run_key(run, policy):
    require(positive(run["workflow_id"]) and run["workflow_id"] == policy["workflow_id"] and
            run["path"].split("@", 1)[0] == CALLER and run["repository"]["full_name"] == REPO,
            "run outside the pinned repository or caller workflow")
    require(positive(run["id"]) and positive(run["run_attempt"]), "invalid run or attempt ID")
    require(run["status"] == "completed" and run["conclusion"] in TERMINAL, "run or attempt is nonterminal")
    return run["id"], run["run_attempt"]


def inventory(sweep, policy):
    latest = {}
    for run in page(sweep["runs"], "workflow_runs"):
        run_id, attempt = run_key(run, policy)
        require(run_id not in latest, "duplicate listed run")
        latest[run_id] = (attempt, run)
    seen_attempts, jobs = set(), {}
    require(sum(attempt for attempt, _ in latest.values()) <= 999, "too many attempts for the controlled cohort")
    expected = {(run_id, attempt) for run_id, (latest_attempt, _) in latest.items()
                for attempt in range(1, latest_attempt + 1)}
    for entry in sweep["attempts"]:
        run = entry["run"]
        key = run_key(run, policy)
        require(key in expected and key not in seen_attempts, "missing or extra attempt")
        latest_attempt, latest_run = latest[key[0]]
        if key[1] == latest_attempt:
            require(run == latest_run, "latest run and exact attempt disagree")
        seen_attempts.add(key)
        roles = set()
        admission_succeeded = False
        for job in page(entry["jobs"], "jobs"):
            require(all(map(positive, (job["run_id"], job["run_attempt"], job["id"])))
                    and (job["run_id"], job["run_attempt"]) == key and job["id"] not in jobs,
                    "job identity does not bind to one exact attempt")
            require(job["name"] not in roles, "duplicate job name in attempt")
            require(job["status"] == "completed" and job["conclusion"] in TERMINAL, "job is nonterminal")
            # The exact attempt pathname is the provenance of these job records.
            roles.add(job["name"])
            if job["name"] == PREFIX + "admission":
                admission_succeeded = job["conclusion"] == "success"
            jobs[job["id"]] = (run, job)
        if key[1] == 1 and run["conclusion"] == "success" and admission_succeeded:
            expected_roles = {PREFIX + f"suite {shard} of 8" for shard in range(1, 9)}
            expected_roles.update({PREFIX + "admission", PREFIX + "fixed"})
            require(roles == expected_roles, "successful first attempt is missing the full admitted job graph")
    require(seen_attempts == expected, "missing or extra attempt")
    return jobs, len(latest), len(expected)


def slot_jobs(jobs, policy, stamp, window):
    pin = policy["runner"]
    slotted = []
    for run, job in jobs.values():
        runner, group = job["runner_id"], job["runner_group_id"]
        if no_identity(runner):
            require(job["runner_name"] in (None, "") and job["conclusion"] in {"cancelled", "skipped"}
                    and job["started_at"] is None, "unassigned job has possible execution")
            continue
        require(positive(runner) and isinstance(job["runner_name"], str) and bool(job["runner_name"]),
                "job runner attribution is incomplete")
        if runner != pin["id"]:
            require(group != pin["group_id"] and job["runner_name"] != pin["name"], "other runner in the one-slot group")
            require(no_identity(group) or positive(group), "job group attribution is incomplete")
            continue
        require(group == pin["group_id"] and job["runner_name"] == pin["name"]
                and job["runner_group_name"] == pin["group_name"] and job["labels"] == [pin["label"]],
                "assigned job differs from the pinned slot identity")
        role = re.fullmatch(r"shadow / (suite [1-8] of 8|fixed)", job["name"])
        require(role, "unexpected job on the scoped slot")
        require(run["event"] == "pull_request" or (run["event"] == "push" and run["head_branch"] == "main"),
                "slot run has an event outside the approved caller scope")
        callee = policy["callee"]
        require(run["referenced_workflows"] == [{"path": callee, "sha": callee.rsplit("@", 1)[1]}],
                "slot job lacks the pinned callee reference")
        created, started, completed = (stamp(job[name]) for name in ("created_at", "started_at", "completed_at"))
        require(created <= started < completed and window[0] <= started and completed <= window[1],
                "slot job timestamps do not prove a positive interval inside the registration window")
        slotted.append((started, completed, job, role[1]))
    slotted.sort(key=lambda item: item[0])
    require(all(a[1] < b[0] for a, b in zip(slotted, slotted[1:])),
            "slot job timestamps touch or overlap, so strict order is unproved")
    return slotted


def target_evidence(target, role, job, fixture, jobs, log_dir, reader):
    key = target["run_id"], target["attempt"]
    shard = target["shard"]
    require(all(map(positive, (*key, target["job_id"]))) and (job["run_id"], job["run_attempt"]) == key
            and job["id"] == target["job_id"] and job["conclusion"] == "success"
            and positive(shard) and role == f"suite {shard} of 8",
            "target is not the specified successful suite job")
    admission = [row for _, row in jobs.values() if (row["run_id"], row["run_attempt"]) == key
                 and row["name"] == PREFIX + "admission"]
    require(len(admission) == 1 and admission[0]["conclusion"] == "success"
            and positive(admission[0]["runner_id"]) and reader.hosted_identity(admission[0]),
            "required successful hosted admission is missing")
    require(reader.timestamp(admission[0]["completed_at"]) < reader.timestamp(job["started_at"]),
            "hosted admission does not precede the target")
    observed = reader.Job(log_dir, job, role)
    numbers = [step["number"] for step in job["steps"]]
    require(all(map(positive, numbers)) and len(numbers) == len(set(numbers)), "invalid or duplicate target step number")
    steps = []
    for name in ("Stage the approved source", reader.RECORD_SHA, reader.SUITE, "Tear down the guest"):
        diagnostic = f"target step did not complete successfully: {name}"
        try:
            step = observed.step(name)
        except reader.EvidenceError:
            raise Refusal(diagnostic) from None
        require(step["conclusion"] == "success", diagnostic)
        steps.append(step)
    stage, checkout_step, suite_step, teardown = steps
    require(stage["number"] < checkout_step["number"] < suite_step["number"] < teardown["number"],
            "target steps are out of order")
    for step in (checkout_step, suite_step):
        path = log_dir / f"{job['id']}-{step['number']}.txt"
        require(path.is_file() and not path.is_symlink() and path.stat().st_size <= 524_288,
                "target step export is missing or outside the screened format")
    checkout = observed.checkout(fixture["checkout"])  # No actions/checkout fallback for this witness.
    _, workers, failures = reader.suite_result(observed, shard, checkout)
    module = fixture["module"]
    require(not failures and workers[0]["modules"].get(module) == {"tests": fixture["tests"], "verdict": "success"},
            "fixture module on worker 1 does not have the expected exact successful test count")
    return dict(target, checkout=fixture["checkout"], module=module, worker=1, tests=fixture["tests"],
                started_at=job["started_at"], completed_at=job["completed_at"])


def verify(policy, first, second, log_dir, reader):
    pin = policy["runner"]
    fixture = policy["fixture"]
    require(positive(policy["workflow_id"]) and positive(pin["id"]) and positive(pin["group_id"])
            and all(isinstance(pin[key], str) and pin[key] for key in ("name", "group_name", "label")),
            "invalid installation pin")
    require(re.fullmatch(re.escape(CALLEE) + "@" + reader.SHA, policy["callee"]), "invalid callee pin")
    require(re.fullmatch(reader.SHA, fixture["checkout"]) and re.fullmatch(reader.MODULE, fixture["module"])
            and positive(fixture["tests"]), "invalid fixture pin")
    require(isinstance(policy["targets"], list) and len(policy["targets"]) == 2, "expected exactly two targets")
    stamp = reader.timestamp
    window = tuple(stamp(policy["window"][key]) for key in ("start", "end"))
    times = [stamp(sweep[key]) for sweep in (first, second) for key in ("observed_from", "observed_to")]
    require(window[0] < window[1] <= times[0] <= times[1] < times[2] <= times[3],
            "capture times do not prove two separate post-window sweeps")
    require(first["runs"] == second["runs"] and first["attempts"] == second["attempts"],
            "inventory changed between sweeps")
    jobs, run_count, attempt_count = inventory(first, policy)
    ordered = slot_jobs(jobs, policy, stamp, window)
    positions = {job["id"]: index for index, (_, _, job, _) in enumerate(ordered)}
    ids = [target["job_id"] for target in policy["targets"]]
    require(all(positive(job_id) and job_id in positions for job_id in ids), "target job is absent from the scoped slot")
    require(positions[ids[1]] == positions[ids[0]] + 1, "target jobs are not consecutive in the recorded slot order")
    checked = []
    for target, job_id in zip(policy["targets"], ids):
        _, _, job, role = ordered[positions[job_id]]
        checked.append(target_evidence(target, role, job, fixture, jobs, log_dir, reader))
    return {"scope": "recorded adjacency under independently verified trial scope", "runner_id": pin["id"],
            "runner_group_id": pin["group_id"], "runs": run_count, "attempts": attempt_count,
            "jobs": len(jobs), "runner_jobs_in_window": len(ordered), "pair": checked}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reader", type=Path, required=True)
    for name in ("policy", "first", "second", "logs"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    try:
        reader = load_reader(args.reader)
        try:
            result = verify(read(args.policy), read(args.first), read(args.second), args.logs, reader)
        except reader.EvidenceError as exc:
            raise Refusal(str(exc)) from None
    except Refusal as exc:
        print(f"slot records: {exc}", file=sys.stderr)
        return 1
    except (OSError, ValueError, KeyError, TypeError, AttributeError, RecursionError):
        print("slot records: incomplete or malformed screened evidence", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
