"""Carry hosted unittest receipts in a job's native Checks API annotations.

Publish from its own runner step, with the scheduler's selected modules and a
trusted checkout index for the tested commit. Read the selected job's paginated
Checks annotations, either as one array or as pages (gh api --paginate --slurp).
The receipt describes observations, and the job's own conclusion is its verdict.
"""
import argparse
import base64
import binascii
from contextlib import ExitStack
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import time
import zlib

try:
    from . import tier, unittest_receipt
except ImportError:
    import tier
    import unittest_receipt


TRANSPORT_TITLE = "Road suite receipt v1"
FAILURE_TITLE = "Road suite failure"
CHECKPOINT_TITLE = "Road suite progress checkpoint"
# The job permits 50 annotations. This dedicated step uses at most 10 notices
# (one header and nine chunks) and 10 errors. The runner limits an issue's
# message to 4,096 characters. Wire messages are ASCII, including their labels.
CHUNK_SIZE = 4000
MAX_CHUNKS = 9
MAX_RECEIPT = 2 * 1024 * 1024
MAX_API_INPUT = 1024 * 1024
MAX_EVENT = unittest_receipt.MAX_EVENT
MAX_SPOOL = unittest_receipt.MAX_SPOOL
MAX_PLAN = unittest_receipt.MAX_PLAN
MAX_WORKERS = unittest_receipt.MAX_WORKERS
MAX_NUMBER = 2**31 - 1
SHA = re.compile(r"[0-9a-f]{40}")
SOURCE = re.compile(r"[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*[.]py")
MODULE = re.compile(r"packages[.]spine[.]tests[.]test[A-Za-z0-9_]*")
PHASES = {"load", "module_setup", "class_setup", "test", "class_teardown", "module_teardown"}
KINDS = {"assertion", "error", "unexpected_success"}
STATES = {"missing", "interrupted", "no_result", "invalid", "completed"}
PROGRESS_STATES = (STATES - {"interrupted"}) | {"unfinished"}


def json_bytes(data):
    return json.dumps(data, ensure_ascii=True, separators=(",", ":"), sort_keys=True).encode("ascii")


def require(condition):
    if not condition:
        raise ValueError("invalid receipt data")


def matches(pattern, value, limit=512):
    return isinstance(value, str) and len(value) <= limit and bool(pattern.fullmatch(value))


def qualified_name(value):
    return (isinstance(value, str) and 0 < len(value) <= 512 and "." in value
            and all(part.isidentifier() for part in value.split(".")))


def number(value, low=0, high=MAX_NUMBER):
    return type(value) is int and low <= value <= high


def source_name(value):
    return matches(SOURCE, value) and not {".", "..", ".git"} & set(value.lower().split("/"))


def coordinate(value):
    return (type(value) is dict and set(value) == {"path", "line"}
            and source_name(value["path"]) and number(value["line"], 1))


def sources(tree, commit):
    """Read Git metadata only. A skipped, untracked or link path is ineligible."""
    git = ["git", "-C", str(tree)]
    head = subprocess.run([*git, "rev-parse", "HEAD"], capture_output=True, check=True)
    require(head.stdout.strip() == commit.encode("ascii"))
    indexed = subprocess.run([*git, "ls-files", "-t", "-z", "--", "*.py"], capture_output=True, check=True)
    checked_out = {entry[2:] for entry in indexed.stdout.split(b"\0") if entry.startswith(b"H ")}
    listed = subprocess.run([*git, "ls-tree", "-r", "-z", "--full-tree", commit], capture_output=True, check=True)
    path_map = tier.load_map()
    allowed = set()
    for entry in listed.stdout.split(b"\0"):
        meta, _, value = entry.partition(b"\t")
        fields = meta.split()
        if value not in checked_out or len(fields) != 3 or fields[0] not in {b"100644", b"100755"}:
            continue
        name = os.fsdecode(value)
        if source_name(name) and tier.classify(name, path_map)[0] != "WALL-FOUNDER":
            allowed.add(name)
    return allowed


def lane_catalog(entries, allowed):
    require(type(entries) is list and 1 <= len(entries) <= MAX_WORKERS)
    lanes = {}
    for entry in entries:
        require(isinstance(entry, str))
        worker, _, names = entry.partition(":")
        require(worker.isascii() and worker.isdecimal() and len(worker) <= 2)
        worker = int(worker)
        modules = names.split(",")
        require(number(worker, 1, MAX_WORKERS) and worker not in lanes and len(modules) == len(set(modules)))
        require(all(matches(MODULE, name) and name.replace(".", "/") + ".py" in allowed for name in modules))
        lanes[worker] = modules
    return lanes


def snapshot(stack, path, *, dir_fd=None):
    # Open every expected worker and freeze its length before replay. A child
    # surviving a stopped supervisor can then append without changing this read.
    try:
        stream = stack.enter_context(unittest_receipt.open_regular(path, "rb", dir_fd=dir_fd))
    except FileNotFoundError:
        return None, 0
    metadata = os.fstat(stream.fileno())
    require(stat.S_ISREG(metadata.st_mode))
    return stream, metadata.st_size


def events(stream, size):
    remaining = size
    while remaining:
        line = stream.readline(min(remaining, MAX_EVENT + 1))
        require(0 < len(line) <= MAX_EVENT)
        remaining -= len(line)
        if not line.endswith(b"\n"):
            # A partial last write was never observed as a complete event.
            yield None
            return
        event = json.loads(line)
        require(type(event) is dict)
        yield event


def observed_module(value, allowed):
    # Imported tests and the unittest loader can appear outside the assigned
    # list. Retain only names tied to a known source path in the checked tree.
    if qualified_name(value):
        stem = value.replace(".", "/")
        if stem + ".py" in allowed or stem + "/__init__.py" in allowed:
            return value
    return None


def test_module(name, active):
    # The worker records the class's actual module when the test starts.
    # A tracked package prefix is not evidence that a descendant was tracked.
    if active and active["phase"] == "test" and qualified_name(name):
        module = active["module"]
        if module and name.startswith(module + ".") and "." in name[len(module) + 1:]:
            return module
    return None


def observe_failure(event, active, allowed):
    raw = event["test"]
    module = test_module(raw, active)
    test = raw if module else None
    if raw is None and active and active["module"] and active["phase"] not in {"load", "test"}:
        scope, module = "fixture", active["module"]
    else:
        scope = "test" if test else "unknown"
        if raw is None:
            module = observed_module(event.get("module"), allowed)
    kind, site = event["kind"], event["assertion"]
    require(isinstance(kind, str) and kind in KINDS)
    if kind != "assertion" or not coordinate(site) or site["path"] not in allowed:
        site = None
    return dict(test=test, module=module, scope=scope, kind=kind, assertion=site)


def observe_lane(worker, modules, stream, size, allowed):
    lane = dict(worker=worker, state="missing", activity=None, failures=[], result=None, exit=None)
    if stream is None:
        return lane

    lane["state"] = "interrupted"
    active, last, seen = [], None, {}
    try:
        require(size <= MAX_SPOOL)
        records = events(stream, size)
        start = next(records, None)
        if start is None:
            return lane
        require(start["event"] == "start" and number(start["worker"], 1, MAX_WORKERS)
                and start["worker"] == worker and start["modules"] == modules)
        for event in records:
            require(lane["exit"] is None)
            if event is None:
                break
            kind = event["event"]
            if kind == "exit":
                code = event["code"]
                require(number(code, -MAX_NUMBER))
                lane["exit"] = code
                if code < 0:
                    lane["state"] = "interrupted"
                elif lane["result"] is None:
                    lane["state"] = "no_result"
                else:
                    require(code != 0 or lane["result"]["success"])
                    lane["state"] = "completed"
                continue

            require(lane["result"] is None)
            if kind == "result":
                tests, success = event["tests"], event["success"]
                require(number(tests) and type(success) is bool and success == (not lane["failures"]))
                lane["result"] = dict(tests=tests, success=success)
                active.clear()
            elif kind in ("module", "module_end"):
                raw, phase = event["module"], event["phase"]
                require(isinstance(phase, str) and phase in PHASES)
                module = observed_module(raw, allowed)
                last = dict(module=module, phase=phase, open=kind == "module")
                if kind == "module":
                    active.append((raw, last))
                else:
                    require(active and active[-1][0] == raw and active[-1][1]["phase"] == phase)
                    active.pop()
            elif kind == "failure":
                row = observe_failure(event, active[-1][1] if active else None, allowed)
                test = row["test"]
                if test is None or test not in seen:
                    if test is not None:
                        seen[test] = len(lane["failures"])
                    lane["failures"].append(row)
                elif row["assertion"] is not None and lane["failures"][seen[test]]["assertion"] is None:
                    lane["failures"][seen[test]] = row
            else:
                require(False)
    except (OSError, KeyError, TypeError, ValueError, RecursionError):
        lane["state"] = "invalid"

    if lane["state"] != "completed" and lane["result"] is None:
        lane["activity"] = active[-1][1] if active else last
    return lane


def read_plan(folder, *, pinned=None):
    with ExitStack() as stack:
        if pinned is None:
            pinned = stack.enter_context(unittest_receipt.pin_directory(folder))
        stream, size = snapshot(stack, "lanes.json", dir_fd=pinned.dir_fd)
        if stream is None:
            raise FileNotFoundError
        require(size <= MAX_PLAN)
        plan = json.loads(stream.read(size))
        pinned.verify()
    require(type(plan) is dict and set(plan) == {"started_at", "lanes"}
            and number(plan["started_at"], 1, 2**53 - 1))
    return plan


def collect(tree, folder, commit, entries):
    allowed = sources(tree, commit)
    lanes = []
    with ExitStack() as stack:
        pinned = stack.enter_context(unittest_receipt.pin_directory(folder))
        expected = lane_catalog(
            read_plan(folder, pinned=pinned)["lanes"] if entries is None else entries,
            allowed,
        )
        snapshots = {}
        for worker in sorted(expected):
            try:
                snapshots[worker] = snapshot(stack, f"worker-{worker}.jsonl", dir_fd=pinned.dir_fd)
            except (OSError, ValueError):
                snapshots[worker] = None
        pinned.verify()
        observed_at = int(time.time())
        for worker, view in snapshots.items():
            if view is None:
                lanes.append(dict(worker=worker, state="invalid", activity=None, failures=[], result=None, exit=None))
            else:
                stream, size = view
                lanes.append(observe_lane(worker, expected[worker], stream, size, allowed))
    return dict(commit=commit, lanes=lanes, version=1), observed_at


def command(level, title, message, site=None):
    escaped = message.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
    fields = f"title={title}"
    if site:
        # The eligible source alphabet excludes runner command separators.
        fields += f",file={site['path']},line={site['line']}"
    return f"::{level} {fields}::{escaped}"


def publish(receipt):
    raw = json_bytes(receipt)
    commit = receipt["commit"]
    wire, encoding = raw, "json"
    if len(raw) <= MAX_RECEIPT and len(wire) > MAX_CHUNKS * CHUNK_SIZE:
        wire, encoding = base64.urlsafe_b64encode(zlib.compress(raw)), "zlib"
    if len(raw) > MAX_RECEIPT or len(wire) > MAX_CHUNKS * CHUNK_SIZE:
        yield command("notice", TRANSPORT_TITLE, f"header {commit} capacity")
        return
    chunks = [wire[i:i + CHUNK_SIZE].decode("ascii") for i in range(0, len(wire), CHUNK_SIZE)]
    digest = hashlib.sha256(raw).hexdigest()
    yield command("notice", TRANSPORT_TITLE, f"header {commit} {encoding} {len(chunks)} {len(raw)} {digest}")
    for i, chunk in enumerate(chunks, 1):
        yield command("notice", TRANSPORT_TITLE, f"chunk {i} {chunk}")

    failures = [(lane["worker"], row) for lane in receipt["lanes"] for row in lane["failures"]]
    post_result_failures = [
        lane for lane in receipt["lanes"]
        if lane["state"] == "completed" and lane["result"] is not None
        and lane["result"]["success"]
        and ((lane["exit"] is not None and lane["exit"] > 0) or lane["result"]["tests"] == 0)
    ]
    if len(failures) + len(post_result_failures) <= 10:
        for worker, row in failures:
            name = row["test"] or row["module"] or "unknown"
            site = row["assertion"]
            location = f"{site['path']}:{site['line']}" if site else "assertion location unavailable"
            scope = "module" if row["scope"] == "unknown" and row["module"] else row["scope"]
            message = f"Worker {worker} {scope} {row['kind']}: {name} ({location})"
            yield command("error", FAILURE_TITLE, message, site)
        for lane in post_result_failures:
            worker = lane["worker"]
            exit_code = lane["exit"]
            tests = lane["result"]["tests"]
            if tests == 0:
                message = f"Worker {worker} exited with code {exit_code} after running 0 tests"
            else:
                message = f"Worker {worker} exited with code {exit_code} after {tests} passing tests (post-result failure)"
            yield command("error", FAILURE_TITLE, message, None)


def checkpoint(tree, folder, commit, after, after_plan):
    if after_plan is not None:
        # The oracle may run other gates before creating its shard plan.
        while True:
            try:
                started_at = read_plan(folder)["started_at"]
                break
            except FileNotFoundError:
                time.sleep(1)
        after = max(0, started_at + after_plan - time.time())
    time.sleep(after)
    receipt, observed_at = collect(tree, folder, commit, None)
    lanes = []
    for lane in receipt["lanes"]:
        state = "unfinished" if lane["state"] == "interrupted" else lane["state"]
        lanes.append(dict(worker=lane["worker"], state=state, activity=lane["activity"]))
    message = json_bytes(dict(commit=commit, observed_at=observed_at, lanes=lanes))
    require(len(message) <= 4000)
    print(command("notice", CHECKPOINT_TITLE, message.decode("ascii")), flush=True)


def check_activity(active):
    if active is not None:
        require(type(active) is dict and set(active) == {"module", "phase", "open"} and active["phase"] in PHASES
                and type(active["open"]) is bool and (active["module"] is None or qualified_name(active["module"])))


def read_checkpoint(annotations, commit):
    rows = [row.get("message") for row in annotations
            if type(row) is dict and row.get("title") == CHECKPOINT_TITLE and row.get("annotation_level") == "notice"]
    if len(rows) != 1 or not isinstance(rows[0], str) or len(rows[0]) > 4000:
        return None
    try:
        data = json.loads(rows[0])
        require(type(data) is dict and set(data) == {"commit", "observed_at", "lanes"} and data["commit"] == commit)
        require(number(data["observed_at"], 1, 2**53 - 1) and type(data["lanes"]) is list
                and 1 <= len(data["lanes"]) <= MAX_WORKERS)
        previous = 0
        for lane in data["lanes"]:
            require(type(lane) is dict and set(lane) == {"worker", "state", "activity"}
                    and number(lane["worker"], previous + 1, MAX_WORKERS) and lane["state"] in PROGRESS_STATES)
            previous = lane["worker"]
            check_activity(lane["activity"])
        return data
    except (ValueError, TypeError, RecursionError):
        return None


def report_shape(receipt, commit):
    """Check the wire projection before returning data to the caller."""
    require(type(receipt) is dict and set(receipt) == {"commit", "lanes", "version"}
            and receipt["commit"] == commit and type(receipt["version"]) is int and receipt["version"] == 1)
    lanes = receipt["lanes"]
    require(type(lanes) is list and 1 <= len(lanes) <= MAX_WORKERS)
    previous = 0
    for lane in lanes:
        require(set(lane) == {"worker", "state", "activity", "result", "exit", "failures"}
                and number(lane["worker"], previous + 1, MAX_WORKERS) and lane["state"] in STATES)
        previous = lane["worker"]
        active, result = lane["activity"], lane["result"]
        require(lane["exit"] is None or number(lane["exit"], -MAX_NUMBER))
        check_activity(active)
        if result is not None:
            require(set(result) == {"tests", "success"} and number(result["tests"]) and type(result["success"]) is bool)
        require(type(lane["failures"]) is list)
        for row in lane["failures"]:
            require(set(row) == {"test", "module", "scope", "kind", "assertion"}
                    and (row["test"] is None or qualified_name(row["test"]))
                    and (row["module"] is None or qualified_name(row["module"]))
                    and row["scope"] in {"test", "fixture", "unknown"}
                    and row["kind"] in KINDS and (row["assertion"] is None or coordinate(row["assertion"])))


def read_annotations(annotations, commit):
    progress = None

    def envelope(**fields):
        if progress is not None:
            fields["checkpoint"] = progress
        return fields

    def incomplete(reason):
        return envelope(transport="incomplete", reason=reason, receipt=None)

    try:
        require(type(annotations) is list)
        if annotations and all(type(page) is list for page in annotations):
            annotations = [row for page in annotations for row in page]
        progress = read_checkpoint(annotations, commit)
        headers, chunks = [], {}
        for row in annotations:
            require(type(row) is dict)
            if row.get("title") != TRANSPORT_TITLE or row.get("annotation_level") != "notice":
                continue
            message = row.get("message")
            require(isinstance(message, str) and message.isascii() and len(message) <= 4096)
            if message.startswith("header "):
                headers.append(message)
            else:
                match = re.fullmatch(r"chunk ([1-9]) (.+)", message)
                require(match is not None)
                index, content = int(match[1]), match[2]
                require(index not in chunks and len(content) <= CHUNK_SIZE)
                chunks[index] = content
        if not headers:
            return incomplete("missing")
        require(len(headers) == 1)
        if headers[0] == f"header {commit} capacity":
            require(not chunks)
            return incomplete("capacity")
        header = re.fullmatch(r"header ([0-9a-f]{40}) (json|zlib) ([1-9]) ([1-9][0-9]{0,6}) ([0-9a-f]{64})",
                              headers[0])
        require(header is not None and header[1] == commit)
        encoding, count, size = header[2], int(header[3]), int(header[4])
        if set(chunks) != set(range(1, count + 1)):
            return incomplete("missing_chunks")
        require(size <= MAX_RECEIPT)
        raw = "".join(chunks[i] for i in range(1, count + 1)).encode("ascii")
        if encoding == "zlib":
            decoded = base64.b64decode(raw, altchars=b"-_", validate=True)
            inflater = zlib.decompressobj()
            raw = inflater.decompress(decoded, MAX_RECEIPT + 1)
            require(inflater.eof and not inflater.unused_data and not inflater.unconsumed_tail)
        require(len(raw) == size and hashlib.sha256(raw).hexdigest() == header[5])
        receipt = json.loads(raw)
        report_shape(receipt, commit)
        return envelope(transport="complete", receipt=receipt)
    except (binascii.Error, KeyError, TypeError, ValueError, RecursionError, zlib.error):
        return incomplete("invalid")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    writer = commands.add_parser("publish", help="emit native runner annotation commands")
    reader = commands.add_parser("read", help="read Checks API JSON on stdin")
    watcher = commands.add_parser("checkpoint", help="emit one progress observation while the suite continues")
    for sub in (writer, reader, watcher):
        sub.add_argument("--commit", required=True, help="the tested commit from the job")
    for sub in (writer, watcher):
        sub.add_argument("--tree", required=True, type=Path, help="trusted index for the tested commit")
        sub.add_argument("--receipt-dir", required=True, type=Path)
    writer.add_argument("--lane", action="append", metavar="WORKER:MODULE[,MODULE...]")
    timing = watcher.add_mutually_exclusive_group(required=True)
    timing.add_argument("--after", type=int, help="seconds from this process's start")
    timing.add_argument("--after-plan", type=int, help="seconds from the suite supervisor's start")
    args = parser.parse_args()
    if not matches(SHA, args.commit):
        parser.error("--commit must be a full Git commit ID")
    if args.command == "checkpoint":
        if not number(args.after if args.after_plan is None else args.after_plan, 0, 1800):
            parser.error("checkpoint delay must be between 0 and 1,800 seconds")
        try:
            checkpoint(args.tree, args.receipt_dir, args.commit, args.after, args.after_plan)
        except (OSError, subprocess.CalledProcessError, ValueError, RecursionError):
            print("suite annotations: progress checkpoint unavailable", file=sys.stderr)
            return 2
        return 0
    if args.command == "publish":
        try:
            receipt, _ = collect(args.tree, args.receipt_dir, args.commit, args.lane)
        except (OSError, subprocess.CalledProcessError, ValueError, RecursionError):
            print("suite annotations: could not validate the publishing inputs", file=sys.stderr)
            return 2
        for line in publish(receipt):
            print(line, flush=True)
        return 0
    try:
        raw = sys.stdin.buffer.read(MAX_API_INPUT + 1)
        require(len(raw) <= MAX_API_INPUT)
        report = read_annotations(json.loads(raw), args.commit)
    except (OSError, ValueError, RecursionError):
        report = dict(transport="incomplete", reason="invalid", receipt=None)
    print(json_bytes(report).decode("ascii"))
    return 0 if report["transport"] == "complete" else 1


if __name__ == "__main__":
    raise SystemExit(main())
