#!/usr/bin/env python3
"""Finite PID1 toy supervisor; record consistency is not runtime qualification."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
from datetime import datetime

SCENARIOS = {
    "direct": "import time; time.sleep(0.05)",
    "nested": ("import os,time; p=os.fork(); "
               "os._exit(0) if p else None; os.setsid(); q=os.fork(); "
               "os._exit(0) if q else None; time.sleep(0.15)"),
    "fast-orphan": ("import os,time; p=os.fork(); "
                    "os._exit(0) if p else None; os.setsid(); time.sleep(0.2)"),
}
COMMON = {"seq", "kind", "attempt", "source_sha256"}
FIELDS = {"start": {"scenario", "namespace", "supervisor"},
          "leader": {"identity"}, "launching_closed": set(),
          "reaped": {"identity", "exit_code"},
          "empty": {"basis", "launching_closed"}, "complete": set()}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def strict_json(text):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, "duplicate JSON key")
            result[key] = value
        return result
    return json.loads(text, object_pairs_hook=unique)


def identity(value, *, init=False):
    require(isinstance(value, dict) and set(value) == {"pid", "start_ticks"},
            "process identity fields")
    require(type(value["pid"]) is int and type(value["start_ticks"]) is int,
            "process identity types")
    require((value["pid"] == 1 if init else value["pid"] > 1)
            and value["start_ticks"] > 0, "process identity range")
    return value["pid"], value["start_ticks"]


def source_digest():
    return hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


def validate_records(raw, receipt, binding):
    """Check externally bound records; hashes do not authenticate observations."""
    require(isinstance(binding, dict) and set(binding) == {
        "attempt", "source_sha256", "scenario", "namespace", "supervisor",
        "container_id", "created", "image_id", "container_state",
        "container_exit_code", "oom_killed"}, "outer binding fields")
    require(isinstance(binding["attempt"], str) and re.fullmatch(
        r"[A-Za-z0-9_-]{1,64}", binding["attempt"]), "attempt")
    for key, pattern in [("source_sha256", r"[0-9a-f]{64}"),
                         ("container_id", r"[0-9a-f]{64}"),
                         ("image_id", r"sha256:[0-9a-f]{64}"),
                         ("namespace", r"pid:\[[1-9][0-9]*\]")]:
        require(isinstance(binding[key], str) and re.fullmatch(pattern, binding[key]), key)
    require(isinstance(binding["scenario"], str) and binding["scenario"] in SCENARIOS, "scenario")
    require(binding["container_state"] == "exited"
            and type(binding["container_exit_code"]) is int
            and binding["container_exit_code"] == 0 and binding["oom_killed"] is False,
            "outer container did not exit normally")
    require(isinstance(binding["created"], str), "created type")
    created = datetime.fromisoformat(binding["created"])
    require(created.tzinfo is not None and created.utcoffset() is not None, "created timezone")
    _, supervisor_start = identity(binding["supervisor"], init=True)
    require(isinstance(receipt, dict) and set(receipt) == {
        "schema", "attempt", "source_sha256", "events_bytes", "events_sha256",
        "record_count", "outcome"}, "receipt fields")
    require(type(receipt["schema"]) is int and receipt["schema"] == 1, "schema")
    for key in ("attempt", "source_sha256"):
        require(receipt[key] == binding[key], "receipt binding")
    require(receipt["outcome"] == "complete", "unsuccessful receipt")
    require(type(receipt["events_bytes"]) is int and receipt["events_bytes"] == len(raw), "length")
    require(receipt["events_sha256"] == hashlib.sha256(raw).hexdigest(), "digest")
    require(raw and raw.endswith(b"\n"), "truncated history")
    rows = [strict_json(line) for line in raw.decode("utf-8").splitlines()]
    require(type(receipt["record_count"]) is int and receipt["record_count"] == len(rows), "count")
    state, leader, reaped, leader_done = "start", None, set(), False
    for index, row in enumerate(rows):
        require(isinstance(row, dict), "event object")
        kind = row.get("kind")
        require(isinstance(kind, str) and kind in FIELDS, "unknown event")
        require(set(row) == COMMON | FIELDS[kind], "event fields")
        require(type(row["seq"]) is int and row["seq"] == index, "event order")
        require(all(row[k] == binding[k] for k in ("attempt", "source_sha256")), "foreign event")
        if state == "start":
            require(kind == "start", "start first")
            require(all(row[k] == binding[k] for k in FIELDS[kind]), "start binding")
            state = "leader"
        elif state == "leader":
            require(kind == "leader", "leader next")
            leader = identity(row["identity"])
            require(leader[1] >= supervisor_start, "leader predates init")
            state = "close"
        elif state == "close":
            require(kind == "launching_closed", "close launches before waits")
            state = "wait"
        elif state == "wait":
            if kind == "reaped":
                who = identity(row["identity"])
                require(who not in reaped and who[1] >= supervisor_start, "duplicate/stale identity")
                require(type(row["exit_code"]) is int and row["exit_code"] == 0, "bad child exit")
                require(who[0] != leader[0] or who == leader, "leader identity changed")
                reaped.add(who)
                leader_done = leader_done or who == leader
            else:
                require(kind == "empty" and leader_done, "empty before leader reap")
                require(row["basis"] == "waitid-ECHILD" and row["launching_closed"] is True,
                        "terminal basis")
                state = "complete"
        elif state == "complete":
            require(kind == "complete", "terminal receipt required")
            state = "end"
        else:
            raise ValueError("event after completion")
    require(state == "end", "unfinished history")
    return {"bounded_record_consistent": True, "runtime_qualified": False,
            "ceremony_complete": False}


def validate_directory(root, binding):
    root = Path(root)
    return validate_records((root / "events.jsonl").read_bytes(),
                            strict_json((root / "receipt.json").read_bytes()), binding)


def require_namespace_init():
    require(sys.platform == "linux" and os.getpid() == 1,
            "actual supervisor requires Linux namespace PID1")
    require(Path('/.dockerenv').is_file(), "Docker qualification container required")
    require(Path('/proc/self/ns/pid').is_symlink(), "missing PID namespace identity")


def process_identity(pid):
    # stat field22 is starttime; comm may contain spaces or parentheses.
    fields = Path(f"/proc/{pid}/stat").read_text().rpartition(")")[2].split()
    return {"pid": pid, "start_ticks": int(fields[19])}


def supervise(output, attempt, scenario, timeout=5.0):
    """Only fixed finite toy children; never run a supplied command or clean Docker."""
    require_namespace_init()  # before output or child acquisition
    require(re.fullmatch(r"[A-Za-z0-9_-]{1,64}", attempt), "attempt")
    require(scenario in SCENARIOS and 0 < timeout <= 30, "bounded scenario/timeout")
    output = Path(output)
    output.mkdir(exist_ok=False)
    digest = source_digest()
    sequence, child, outcome = 0, None, "failed"
    with (output / "events.jsonl").open("xb") as stream:
        def emit(kind, **fields):
            nonlocal sequence
            row = {"seq": sequence, "kind": kind, "attempt": attempt,
                   "source_sha256": digest, **fields}
            stream.write((json.dumps(row, sort_keys=True) + "\n").encode())
            stream.flush(); os.fsync(stream.fileno()); sequence += 1
        try:
            emit("start", scenario=scenario, namespace=os.readlink('/proc/self/ns/pid'),
                 supervisor=process_identity(1))
            child = subprocess.Popen([sys.executable, "-I", "-c", SCENARIOS[scenario]])
            leader = process_identity(child.pid)
            emit("leader", identity=leader)
            emit("launching_closed")
            deadline, leader_done = time.monotonic() + timeout, False
            while True:
                require(time.monotonic() < deadline, "timeout")
                try:
                    info = os.waitid(os.P_ALL, 0, os.WEXITED | os.WNOHANG | os.WNOWAIT)
                except ChildProcessError:
                    require(leader_done, "ECHILD without leader status")
                    emit("empty", basis="waitid-ECHILD", launching_closed=True)
                    emit("complete"); outcome = "complete"; break
                if info is None:
                    time.sleep(.01); continue
                who = process_identity(info.si_pid)  # zombie retained by WNOWAIT
                pid, status = os.waitpid(info.si_pid, 0)
                code = os.waitstatus_to_exitcode(status)
                if pid == child.pid:
                    require(who == leader, "leader identity changed")
                    child.returncode = code; leader_done = True
                emit("reaped", identity=who, exit_code=code)
                require(code == 0, "bad child exit")
        except Exception as exc:
            # A broken journal may also refuse this write; no receipt then.
            emit("failure", reason=type(exc).__name__ + ": " + str(exc))
    raw = (output / "events.jsonl").read_bytes()
    receipt = {"schema": 1, "attempt": attempt, "source_sha256": digest,
               "events_bytes": len(raw), "events_sha256": hashlib.sha256(raw).hexdigest(),
               "record_count": sequence, "outcome": outcome}
    with (output / "receipt.json").open("x") as stream:
        json.dump(receipt, stream, sort_keys=True); stream.write("\n")
        stream.flush(); os.fsync(stream.fileno())
    # No numeric-PID kill: failure of namespace PID1 is containment teardown,
    # never a successful measurement. Outer owner must inspect/close its ID.
    return 0 if outcome == "complete" else 2


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="operation", required=True)
    run = sub.add_parser("supervise")
    run.add_argument("--output", required=True)
    run.add_argument("--attempt", required=True)
    run.add_argument("--scenario", choices=SCENARIOS, required=True)
    check = sub.add_parser("validate-records")
    check.add_argument("--output", required=True)
    check.add_argument("--binding", required=True)
    args = parser.parse_args(argv)
    try:
        if args.operation == "supervise":
            return supervise(args.output, args.attempt, args.scenario)
        binding = strict_json(Path(args.binding).read_bytes())
        require(binding.get("source_sha256") == source_digest(), "validator source binding")
        print(json.dumps(validate_directory(args.output, binding), sort_keys=True))
        return 0
    except (ValueError, OSError, KeyError, TypeError) as exc:
        print("namespace operation refused: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
