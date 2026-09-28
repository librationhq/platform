#!/usr/bin/env python3
"""Finite PID1 toy supervisor; record consistency is not runtime qualification."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import select
import stat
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
SCENARIOS["held"] = ("import os,sys; a=int(sys.argv[1]); r=int(sys.argv[2]); "
                     "os.write(a,b'READY\\n'); os.close(a); data=os.read(r,4); "
                     "os.close(r); sys.exit(0 if data==b'GO\\n' else 3)")

COMMON = {"seq", "kind", "attempt", "source_sha256"}
FIELDS = {"start": {"scenario", "namespace", "supervisor"},
          "leader": {"identity"}, "launching_closed": set(),
          "reaped": {"identity", "exit_code"},
          "empty": {"basis", "launching_closed"}, "complete": set(), "ready": {"marker"}, "release": {"marker"}}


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
        "container_exit_code", "oom_killed"} |
        ({"nonce"} if binding.get("scenario") == "held" else set()), "outer binding fields")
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
    held = binding["scenario"] == "held"
    if held:
        require(isinstance(binding["nonce"], str) and re.fullmatch(r"[0-9a-f]{32}", binding["nonce"]), "nonce")
    state, leader, reaped, leader_done = "start", None, set(), False
    ready = None
    for index, row in enumerate(rows):
        require(isinstance(row, dict), "event object")
        kind = row.get("kind")
        require(isinstance(kind, str) and kind in FIELDS, "unknown event")
        require(set(row) == COMMON | FIELDS[kind] | ({"nonce"} if kind == "start" and held else set()), "event fields")
        require(type(row["seq"]) is int and row["seq"] == index, "event order")
        require(all(row[k] == binding[k] for k in ("attempt", "source_sha256")), "foreign event")
        if state == "start":
            require(kind == "start", "start first")
            identity(row["supervisor"], init=True)
            require(all(row[k] == binding[k] for k in FIELDS[kind]), "start binding")
            if held:
                require(row["nonce"] == binding["nonce"], "start nonce")
            state = "leader"
        elif state == "leader":
            require(kind == "leader", "leader next")
            leader = identity(row["identity"])
            require(leader[1] >= supervisor_start, "leader predates init")
            state = "close"
        elif state == "close":
            require(kind == "launching_closed", "close launches before waits")
            state = "ready" if held else "wait"
        elif state == "ready":
            require(kind == "ready", "held readiness next")
            prefix = b"".join(raw.splitlines(keepends=True)[:index])
            ready = row["marker"]
            validate_ready(ready, binding, {"pid": leader[0], "start_ticks": leader[1]}, prefix)
            state = "release"
        elif state == "release":
            require(kind == "release", "held release next")
            validate_release(row["marker"], ready, marker_bytes(ready))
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
    raw, _ = read_owned(root / "events.jsonl")
    receipt_raw, _ = read_owned(root / "receipt.json")
    result = validate_records(raw, strict_json(receipt_raw), binding)
    if binding["scenario"] == "held":
        rows = [strict_json(line) for line in raw.splitlines()]
        for name, index in [("ready", 3), ("release", 4)]:
            marker_raw, _ = read_owned(root / (name + ".json"))
            require(marker_raw == marker_bytes(rows[index]["marker"]), "marker artifact changed")
    return result


def require_namespace_init():
    require(sys.platform == "linux" and os.getpid() == 1,
            "actual supervisor requires Linux namespace PID1")
    require(Path('/.dockerenv').is_file(), "Docker qualification container required")
    require(Path('/proc/self/ns/pid').is_symlink(), "missing PID namespace identity")


def process_identity(pid):
    # stat field22 is starttime; comm may contain spaces or parentheses.
    fields = Path(f"/proc/{pid}/stat").read_text().rpartition(")")[2].split()
    return {"pid": pid, "start_ticks": int(fields[19])}

def marker_bytes(value):
    return (json.dumps(value, sort_keys=True) + "\n").encode()


def exact(value, expected):
    require(type(value) is type(expected), "marker JSON type")
    if isinstance(expected, dict):
        require(set(value) == set(expected), "marker fields")
        for key in expected:
            exact(value[key], expected[key])
    else:
        require(value == expected, "marker binding")


def make_ready(context, leader, prefix):
    return {"schema": 1, **{k: context[k] for k in (
        "attempt", "nonce", "source_sha256", "scenario", "namespace", "supervisor")},
        "phase": "child-acknowledged-unreleased", "leader": leader,
        "prefix_bytes": len(prefix), "prefix_sha256": hashlib.sha256(prefix).hexdigest(),
        "prefix_records": len(prefix.splitlines())}


def ready_shape(marker):
    require(isinstance(marker, dict) and set(marker) == {
        "schema", "attempt", "nonce", "source_sha256", "scenario", "phase", "namespace",
        "supervisor", "leader", "prefix_bytes", "prefix_sha256", "prefix_records"}, "ready fields")
    identity(marker["supervisor"], init=True)
    identity(marker["leader"])
    require(type(marker["schema"]) is int and marker["schema"] == 1, "ready schema")
    require(type(marker["prefix_records"]) is int and marker["prefix_records"] == 3,
            "ready prefix position")
    require(type(marker["prefix_bytes"]) is int and marker["prefix_bytes"] > 0,
            "ready prefix size")
    for key, pattern in [("attempt", r"[A-Za-z0-9_-]{1,64}"), ("nonce", r"[0-9a-f]{32}"),
                         ("source_sha256", r"[0-9a-f]{64}"), ("prefix_sha256", r"[0-9a-f]{64}"),
                         ("namespace", r"pid:\[[1-9][0-9]*\]")]:
        require(isinstance(marker[key], str) and re.fullmatch(pattern, marker[key]), key)
    require(marker["scenario"] == "held" and marker["phase"] == "child-acknowledged-unreleased",
            "ready scenario/phase")


def validate_ready(marker, context, leader, prefix):
    ready_shape(marker)
    require(isinstance(context.get("nonce"), str) and re.fullmatch(
        r"[0-9a-f]{32}", context["nonce"]), "nonce")
    require(context["scenario"] == "held", "held profile")
    exact(marker, make_ready(context, leader, prefix))


def validate_release(marker, ready, ready_raw):
    ready_shape(ready)
    require(ready_raw == marker_bytes(ready), "noncanonical ready bytes")
    exact(marker, {**ready, "phase": "release-held-child",
                   "ready_sha256": hashlib.sha256(ready_raw).hexdigest()})


def file_identity(stat):
    return stat.st_dev, stat.st_ino


def check_path(path, owned):
    current = Path(path).lstat()
    require(stat.S_ISREG(current.st_mode) and file_identity(current) == owned,
            "owned path missing or replaced")


def read_owned(path):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    try:
        observed = os.fstat(fd)
        require(stat.S_ISREG(observed.st_mode), "owned path must be regular")
        owned = file_identity(observed)
        check_path(path, owned)
        with os.fdopen(fd, "rb", closefd=False) as stream:
            raw = stream.read()
        check_path(path, owned)
        return raw, owned
    finally:
        os.close(fd)


def publish_once(path, raw):
    """Same-directory no-replace publication; file+directory fsync, no host-loss promise."""
    path = Path(path)
    temporary = path.with_name('.' + path.name + '.' + secrets.token_hex(16))
    try:
        with temporary.open('xb') as stream:
            stream.write(raw); stream.flush(); os.fsync(stream.fileno())
        os.link(temporary, path, follow_symlinks=False)  # fails if destination exists
        temporary.unlink()
        directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        if temporary.exists():
            temporary.unlink()


def remaining(deadline, now):
    require(now < deadline, "handshake deadline")
    return deadline - now


def accept_ack(raw, live):
    require(raw == b"READY\n" and live is True, "child readiness/EOF/bytes")


def child_live(pid):
    return os.waitid(os.P_PID, pid, os.WEXITED | os.WNOHANG | os.WNOWAIT) is None


def await_ack(fd, child):
    deadline, raw = time.monotonic() + 3, b""
    while True:
        require(child_live(child.pid), "child died before ready")
        timeout = remaining(deadline, time.monotonic())
        readable, _, _ = select.select([fd], [], [], min(.05, timeout))
        if not readable:
            continue
        part = os.read(fd, 7)
        if not part:
            accept_ack(raw, child_live(child.pid)); return
        raw += part
        require(len(raw) <= 6, "invalid acknowledgement bytes")


def held_handshake(output, context, leader, child, ack_fd, release_fd, emit, prefix):
    await_ack(ack_fd, child)
    ready = make_ready(context, leader, prefix)
    ready_raw = marker_bytes(ready)
    release_path, ready_path = output / 'release.json', output / 'ready.json'
    require(not os.path.lexists(release_path), "preexisting release")
    require(child_live(child.pid), "child died before publication")
    publish_once(ready_path, ready_raw)
    _, ready_owned = read_owned(ready_path)
    ready_ctime = ready_path.lstat().st_ctime_ns
    emit('ready', marker=ready)
    deadline = time.monotonic() + 15
    while True:
        remaining(deadline, time.monotonic())
        require(child_live(child.pid), "held child died before release")
        check_path(ready_path, ready_owned)
        observed_ready, _ = read_owned(ready_path)
        require(observed_ready == ready_raw, "ready changed")
        if os.path.lexists(release_path):
            release_raw, release_owned = read_owned(release_path)
            require(release_path.lstat().st_ctime_ns > ready_ctime, "release predates ready")
            release = strict_json(release_raw)
            require(release_raw == marker_bytes(release), "noncanonical release bytes")
            validate_release(release, ready, ready_raw)
            check_path(release_path, release_owned)
            require(child_live(child.pid), "held child died at release")
            emit('release', marker=release)
            require(os.write(release_fd, b"GO\n") == 3, "short release pipe write")
            return {ready_path: (ready_owned, ready_raw),
                    release_path: (release_owned, release_raw)}
        time.sleep(.01)



def supervise(output, attempt, scenario, timeout=5.0):
    """Fixed toy commands; source deadlines are not blocking-I/O watchdogs."""
    require_namespace_init()
    require(re.fullmatch(r"[A-Za-z0-9_-]{1,64}", attempt), "attempt")
    require(scenario in SCENARIOS and 0 < timeout <= 30, "bounded scenario/timeout")
    output = Path(output)
    output.mkdir(exist_ok=False)
    digest = source_digest()
    sequence, child, outcome, pipes = 0, None, "failed", []
    markers = {}
    journal = output / "events.jsonl"
    with journal.open("xb") as stream:
        owned, written, hashed = file_identity(os.fstat(stream.fileno())), 0, hashlib.sha256()
        def emit(kind, **fields):
            nonlocal sequence, written
            check_path(journal, owned)
            row = {"seq": sequence, "kind": kind, "attempt": attempt,
                   "source_sha256": digest, **fields}
            data = marker_bytes(row)
            stream.write(data); stream.flush(); os.fsync(stream.fileno())
            hashed.update(data); written += len(data); sequence += 1
        def snapshot():
            check_path(journal, owned)
            data, observed = read_owned(journal)
            require(observed == owned and len(data) == written
                    and hashlib.sha256(data).hexdigest() == hashed.hexdigest(), "journal changed")
            return data
        try:
            context = {"attempt": attempt, "source_sha256": digest, "scenario": scenario,
                       "namespace": os.readlink('/proc/self/ns/pid'), "supervisor": process_identity(1)}
            if scenario == "held":
                context["nonce"] = secrets.token_hex(16)
            emit("start", **{k: v for k, v in context.items() if k not in ("attempt", "source_sha256")})
            if scenario == "held":
                ack_r, ack_w = os.pipe(); pipes.extend([ack_r, ack_w])
                release_r, release_w = os.pipe(); pipes.extend([release_r, release_w])
                child = subprocess.Popen([sys.executable, "-I", "-c", SCENARIOS[scenario],
                                          str(ack_w), str(release_r)], pass_fds=(ack_w, release_r))
                for fd in (ack_w, release_r):
                    os.close(fd); pipes.remove(fd)
            else:
                child = subprocess.Popen([sys.executable, "-I", "-c", SCENARIOS[scenario]])
            leader = process_identity(child.pid)
            emit("leader", identity=leader)
            emit("launching_closed")
            if scenario == "held":
                markers = held_handshake(output, context, leader, child, ack_r, release_w, emit, snapshot())
                for fd in (ack_r, release_w):
                    os.close(fd); pipes.remove(fd)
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
                who = process_identity(info.si_pid)
                pid, status = os.waitpid(info.si_pid, 0)
                code = os.waitstatus_to_exitcode(status)
                if pid == child.pid:
                    require(who == leader, "leader identity changed")
                    child.returncode = code; leader_done = True
                emit("reaped", identity=who, exit_code=code)
                require(code == 0, "bad child exit")
        except Exception as exc:
            emit("failure", reason=type(exc).__name__ + ": " + str(exc))
        finally:
            for fd in pipes:
                os.close(fd)
        raw = snapshot()
    receipt = {"schema": 1, "attempt": attempt, "source_sha256": digest,
               "events_bytes": len(raw), "events_sha256": hashlib.sha256(raw).hexdigest(),
               "record_count": sequence, "outcome": outcome}
    check_path(journal, owned)
    for path, (marker_owned, marker_raw) in markers.items():
        check_path(path, marker_owned)
        require(read_owned(path)[0] == marker_raw, "marker changed after release")
    publish_once(output / "receipt.json", marker_bytes(receipt))
    check_path(journal, owned)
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
