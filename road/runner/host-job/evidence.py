"""Read the approved input and guest frames, then project the narrow #880 grammar."""
import hashlib
import json
import os
import re
import stat
import struct
import sys
import tarfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from scan import KEYS

MAGIC = b"LIBRATION-WORKLOAD-1\n"
MAX_PAYLOAD = 8 * 1024**2 - len(b"LIBRATION-VM-1\n") - 5
MAX_EVIDENCE = 512 * 1024
SHA = r"[0-9a-f]{40}"
NUM = r"[0-9]{1,9}"
MODULE = r"test[A-Za-z0-9_]{0,120}"
WORD = r"[A-Za-z0-9_]{1,120}"
CASE = rf"packages\.spine\.tests\.{MODULE}\.{WORD}(?:\.{WORD}){{1,4}}"
DETAIL = rf"(?:failures|errors|skipped|expected failures|unexpected successes)={NUM}"
COLOR = re.compile(r"\x1b\[[0-9;]*m")
VITEST_FIELDS = {
    "Test Files": "passed|failed|skipped|todo",
    "Tests": "passed|failed|expected fail|skipped|todo",
}


class Refusal(Exception):
    """A fixed diagnostic for an incomplete or unsafe host job."""


def require(value, message):
    if not value:
        raise Refusal(message)


def archive_sha(path, digest, intended, job, group):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as source:
        info = os.fstat(source.fileno())
        require(stat.S_ISREG(info.st_mode) and info.st_uid == os.geteuid() and info.st_nlink == 1
                and stat.S_IMODE(info.st_mode) == 0o444 and 0 < info.st_size <= 2 * 1024**3
                and info.st_size % 512 == 0, "input disk is not sealed")
        require(hashlib.file_digest(source, "sha256").hexdigest() == digest, "input disk digest differs")
        source.seek(0)
        header = source.read(tarfile.BLOCKSIZE)
        first = tarfile.TarInfo.frombuf(header, "utf-8", "strict")
        canonical = tarfile.TarInfo("manifest.json")
        canonical.mode, canonical.size = 0o444, first.size
        require(0 < first.size <= 512 and canonical.tobuf(format=tarfile.USTAR_FORMAT) == header,
                "input disk manifest missing")
        raw = source.read(first.size)
        metadata = json.loads(raw)
        expected = {"schema": "libration-job-input-1", "sha": intended, "job": job, "group": group}
        require(raw == json.dumps(expected, separators=(",", ":")).encode("ascii") + b"\n" and metadata == expected,
                "input disk manifest differs from request")
        return metadata["sha"]


def unpack(payload, checkout, job, vm_status):
    require(vm_status in (0, 1) and len(payload) <= MAX_PAYLOAD and payload.startswith(MAGIC),
            "guest did not return a framed test result")
    at = len(MAGIC) + 41
    actual = payload[len(MAGIC):at - 1].decode("ascii", errors="replace")
    require(re.fullmatch(SHA, actual) and actual == checkout and payload[at - 1:at] == b"\n",
            "guest result checkout differs from verified input")
    phases = []
    expected = [(1, "suite")] if job == "suite" else [(2, "oracle"), (3, "vitest")]
    for expected_id, name in expected:
        require(at + 6 <= len(payload), "guest phase header is missing")
        phase_id, status, size = struct.unpack_from(">BBI", payload, at)
        start, end = at + 6, at + 6 + size
        require(phase_id == expected_id and end <= len(payload), "guest phase is wrong or truncated")
        skipped = name == "vitest" and phases[0][1] == 1
        require((status == 2 and size == 0) if skipped else (status in (0, 1) and size > 0),
                "guest phase status or size is invalid")
        phases.append((name, status, payload[start:end]))
        at = end
    require(at == len(payload) and vm_status == int(any(status == 1 for _, status, _ in phases)),
            "guest phase statuses do not reconcile with the launcher")
    return actual, phases


class SuiteObservation:
    def __init__(self, status, lines):
        self.conclusion = "success" if status == 0 else "failure"
        self.lines = lines

    def step(self, _name):
        return {"conclusion": self.conclusion, "number": 2}

    def log(self, _step):
        return self.lines


def suite(lines, status, group, reader):
    plan = rf"suite: job {group} of 8, process [12] of 2: {NUM} modules: {MODULE}(?: {MODULE})*"
    count = rf"ROAD-SECONDS\t{MODULE}\t{NUM}\.[0-9]\t{NUM}"
    summary = rf"ROAD-SUITE job={group}/8 processes=2 modules={NUM} tests={NUM} seconds={NUM} exits=[01],[01] (?:ok|FAIL)"
    evidence = []
    for line in lines:
        if line.startswith(("suite: job ", "ROAD-SECONDS", "ROAD-SUITE")):
            require(len(line) <= 64 * 1024 and any(re.fullmatch(pattern, line) for pattern in (plan, count, summary)),
                    "suite evidence contains a malformed record")
            evidence.append(line)
    for worker in (1, 2):
        prefix = f"[{worker}] "
        raw = [line.removeprefix(prefix) for line in lines if line.startswith(prefix) and line != prefix]
        require(len(raw) >= 3 and raw[-3] == "-" * 70 and re.fullmatch(rf"Ran {NUM} tests? in {NUM}\.{NUM}s", raw[-2])
                and re.fullmatch(rf"(?:OK|FAILED)(?: \({DETAIL}(?:, {DETAIL}){{0,4}}\))?", raw[-1]),
                "suite worker's outer trailer is missing")
        if raw[-1].startswith("FAILED"):
            headings = [heading for before, heading, after in zip(raw, raw[1:], raw[2:])
                        if before == "=" * 70 and after == "-" * 70 and heading.startswith(("FAIL: ", "ERROR: "))]
            require(headings and re.fullmatch(rf"FAIL: {WORD} \({CASE}\)", headings[-1]),
                    "suite's ordinary failing test is unavailable")
            evidence.extend(prefix + line for line in ("=" * 70, headings[-1], "-" * 70))
        evidence.extend(prefix + line for line in raw[-3:])
    try:
        reader.suite_result(SuiteObservation(status, evidence), group, 1)
    except reader.EvidenceError:
        raise Refusal("suite evidence does not reconcile") from None
    return evidence


def vitest_counts(lines, label, status):
    """Parse one reporter row and reconcile it to the ordinary process exit."""
    number = r"[1-9][0-9]{0,8}"
    candidates = []
    for line in lines:
        row = line.strip()
        if not row.startswith(label):
            continue
        summary = row[len(label):]
        if not summary or not summary[0].isspace() or not summary.endswith(")"):
            continue
        fields, _, total = summary.lstrip()[:-1].rpartition(" (")
        if fields:
            candidates.append((fields, total))
    require(len(candidates) == 1, "Vitest result count is missing or ambiguous")
    fields, total = candidates[0]
    field = re.compile(rf"({number}) ({VITEST_FIELDS[label]})")
    counts = {}
    for item in fields.split(" | "):
        match = field.fullmatch(item)
        require(match and match[2] not in counts, f"invalid Vitest {label} count")
        counts[match[2]] = int(match[1])
    require(re.fullmatch(number, total) and sum(counts.values()) == int(total)
            and bool(counts.get("failed")) == bool(status) and (status == 1 or counts.get("passed", 0) > 0),
            "Vitest counts do not reconcile with its exit")
    return counts


def fixed(phase, status, lines):
    if phase == "oracle":
        label = "ok   " if status == 0 else "FAIL "
        rows = [line for line in lines if re.fullmatch(r"(?:ok {3}|FAIL )[^ ]+: \$ .+: exit .+", line)]
        require(len(rows) == 1 and re.fullmatch(
            rf"{label}db-apply: \$ python3 db/apply_harness\.py: exit {'0' if not status else '[1-9][0-9]{0,2}'}, {NUM}\.[0-9]s",
            rows[0]), "fixed oracle outcome is incomplete")
        if status == 0:
            require(sum(line.startswith("db-apply: GREEN — ") for line in lines) == 1,
                    "fixed oracle completion is missing or ambiguous")
            return ["db-apply: GREEN — command completed", rows[0]]
        return rows
    records = []
    for label in VITEST_FIELDS:
        counts = vitest_counts(lines, label, status)
        fields = " | ".join(f"{amount} {name}" for name, amount in counts.items())
        records.append(f" {label}  {fields} ({sum(counts.values())})")
    return records


def project(phase, status, data, group, reader):
    require(status in (0, 1) and len(data) <= MAX_PAYLOAD, "phase has no ordinary verdict")
    lines = [COLOR.sub("", line) for line in data.decode("utf-8", errors="replace").split("\n")]
    evidence = suite(lines, status, group, reader) if phase == "suite" else fixed(phase, status, lines)
    require(sum(len(line.encode("utf-8")) + 1 for line in evidence) <= MAX_EVIDENCE
            and not any(KEYS.search(line) for line in evidence), "phase evidence cannot be published")
    return evidence
