#!/usr/bin/env python3
"""Compare a separately approved hosted supplement with the Mac shadow for one fast-only landing."""

import argparse
from contextlib import ExitStack
from dataclasses import dataclass
from datetime import datetime
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import zipfile

import runner_shadow as base
from runner_observation import (CHECKS_ID, REPO_ID, SHADOW, SUPPLEMENT, SUPPLEMENT_ADMISSION,
                                UNSCHEDULED_ALL, UNSCHEDULED_SETS)

require = base.require
MiB = 1024**2
UTC = r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,7})?Z"
LOG_LINE = re.compile(f"({UTC}) (.*)")
PROOF_STEP = "Record skipped hosted attempt"


def moment(value):
    require(isinstance(value, str) and re.fullmatch(UTC, value), "invalid UTC timestamp")
    return datetime.fromisoformat(value)


def regular(folder, name, limit):
    try:
        directory = os.open(folder, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
        finally:
            os.close(directory)
    except OSError:
        raise base.EvidenceError(f"missing or non-regular evidence file {name}") from None
    stream = os.fdopen(fd, "rb")
    info = os.fstat(fd)
    if not stat.S_ISREG(info.st_mode) or not 0 < info.st_size <= limit:
        stream.close()
        raise base.EvidenceError(f"invalid regular file or evidence extent: {name}")
    return stream


def metadata(folder, name):
    def unique(items):
        fields = dict(items)
        require(len(fields) == len(items), "duplicate metadata field")
        return fields

    with regular(folder, name, 8 * MiB) as stream:
        raw = stream.read(8 * MiB + 1)
        require(len(raw) <= 8 * MiB, "excessive JSON metadata")
        value = json.loads(raw.decode("utf-8"), object_pairs_hook=unique)
    require(isinstance(value, dict), "metadata must be an object")
    return value


def job_folder(name):
    # Exact-attempt ZIPs substitute an underscore for the slash in reusable-workflow job names.
    require(
        isinstance(name, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 ._()/\-]*", name),
        "unsupported GitHub archive job name",
    )
    return name.replace("/", "_")


class AttemptLogs:
    def __init__(self, stack, folder, run, records):
        name = f"logs-{run['id']}-{run['run_attempt']}.zip"
        stream = stack.enter_context(regular(folder, name, 256 * MiB))
        self.archive = stack.enter_context(zipfile.ZipFile(stream))
        entries = self.archive.infolist()
        require(
            0 < len(entries) <= 10000 and len({e.filename for e in entries}) == len(entries),
            "empty, excessive or duplicate archive members",
        )
        self.members = {}
        self.remaining = 256 * MiB
        folders = [job_folder(j["name"]) for j in records if j["conclusion"] != "skipped"]
        require(len(set(folders)) == len(folders), "ambiguous archive job folders")
        summaries = set()
        for entry in entries:
            # The aggregate ordinal is unrelated to the REST job ID. Only a unique job stem
            # in a complete archive identifies the directory containing its numbered steps.
            directory, sep, child = entry.filename.partition("/")
            if not sep:
                item = re.fullmatch(r"[0-9]+_(.+)\.txt", directory)
                require(
                    item and item[1] in folders and item[1] not in summaries,
                    "unknown or ambiguous archive job inventory",
                )
                require(
                    stat.S_IFMT(entry.external_attr >> 16) in (0, stat.S_IFREG),
                    "non-regular archive job summary",
                )
                summaries.add(item[1])
                continue
            require(directory in folders and "/" not in child, "unexpected archive job directory")
            if child in ("", "system.txt"):
                continue
            step = re.fullmatch(r"([1-9]\d*)_[^/\r\n]+\.txt", child)
            require(step, "unsupported step log member")
            key = directory, int(step[1])
            require(key not in self.members, "duplicate numbered step log")
            self.members[key] = entry
        require(summaries == set(folders), "incomplete archive job inventory")

    def lines(self, job, step):
        key = job_folder(job["name"]), step["number"]
        require(key in self.members, "missing numbered step log")
        entry = self.members[key]
        require(
            stat.S_IFMT(entry.external_attr >> 16) in (0, stat.S_IFREG)
            and 0 < entry.file_size <= min(64 * MiB, self.remaining),
            "invalid step file type or extent",
        )
        self.remaining -= entry.file_size
        with self.archive.open(entry) as stream:
            data = stream.read(entry.file_size + 1)
        require(len(data) == entry.file_size and data.endswith(b"\n"), "incomplete step log line ending")
        text = data.decode("utf-8-sig").replace("\r\n", "\n")
        require(
            not any(
                c in text
                for c in ("\r", "\0", "\v", "\f", "\x1c", "\x1d", "\x1e", "\x85", "\u2028", "\u2029")
            ),
            "unsupported step log line ending or control",
        )
        start, end = moment(step["started_at"]), moment(step["completed_at"])
        lines = []
        for line in text[:-1].split("\n"):
            parsed = LOG_LINE.fullmatch(line)
            if parsed is None:
                # GitHub can print a multi-line input with just one outer timestamp. Preserve
                # the physical slot so a checkout command and its SHA must still be adjacent.
                lines.append("")
                continue
            # REST bounds are whole seconds. ZIP timestamps can have seven fractional digits.
            at = moment(parsed[1]).replace(microsecond=0)
            require(
                start.replace(microsecond=0) <= at <= end.replace(microsecond=0),
                "step log timestamp outside its REST step",
            )
            lines.append(base.COLOR.sub("", parsed[2]))
        require(any(lines), "empty step log")
        return lines


@dataclass
class ArchiveJob(base.Job):
    archive: AttemptLogs

    def log(self, step):
        return self.archive.lines(self.record, step)


def git(tree, *args):
    done = subprocess.run(
        ["git", "--no-replace-objects", "-C", str(tree), *args],
        capture_output=True,
        env={
            "PATH": os.defpath,
            "GIT_NO_LAZY_FETCH": "1",
            "GIT_TERMINAL_PROMPT": "0",
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull,
        },
    )
    require(done.returncode == 0, "required local Git metadata unavailable")
    return done.stdout


def first_parent(tree, older, newer):
    if older != newer:
        chain = git(tree, "rev-list", "--first-parent", "--parents", f"{older}..{newer}").splitlines()
        require(
            chain and chain[-1].split()[1:2] == [older.encode()], "not on the protected first-parent chain"
        )


def attempt(folder, pin, event, workflow, sha=None):
    run = metadata(folder, "run.json")
    require(
        all(base.positive(run[k]) for k in ("id", "run_attempt", "workflow_id"))
        and (run["id"], run["run_attempt"]) == pin,
        "wrong workflow run or attempt",
    )
    require(
        run["path"] == workflow
        and run["event"] == event
        and run["head_branch"] == "main"
        and run["status"] == "completed"
        and run["conclusion"] == "success"
        and re.fullmatch(base.SHA, run["head_sha"])
        and (sha is None or run["head_sha"] == sha)
        and all(
            r["full_name"] == base.REPOSITORY
            and r["private"] is True
            and base.positive(r["id"])
            and r["id"] == REPO_ID
            for r in (run["repository"], run["head_repository"])
        ),
        "wrong repository, workflow or checkout",
    )
    created, started, updated = (moment(run[k]) for k in ("created_at", "run_started_at", "updated_at"))
    require(created <= started <= updated, "run timestamps out of order")
    data = metadata(folder, "jobs.json")
    rows = data["jobs"]
    require(
        isinstance(rows, list)
        and base.positive(data["total_count"])
        and len(rows) == data["total_count"] <= 100,
        "incomplete or excessive job records",
    )
    for j in rows:
        require(
            base.positive(j["id"])
            and base.positive(j["run_id"])
            and base.positive(j["run_attempt"])
            and (j["run_id"], j["run_attempt"]) == pin,
            "invalid job identity or attempt",
        )
        require(
            j["status"] == "completed"
            and j["head_branch"] == "main"
            and j["head_sha"] == run["head_sha"]
            and isinstance(j["steps"], list),
            "wrong job head or incomplete job",
        )
        if j["conclusion"] == "skipped":
            continue
        require(
            j["conclusion"] == "success"
            and base.positive(j["runner_id"])
            and type(j["runner_group_id"]) is int
            and isinstance(j["runner_name"], str)
            and isinstance(j["runner_group_name"], str)
            and isinstance(j["labels"], list)
            and all(isinstance(x, str) for x in j["labels"]),
            "invalid job identity",
        )
        queued, began, done = (moment(j[k]) for k in ("created_at", "started_at", "completed_at"))
        require(
            created <= queued <= began <= done <= updated and started <= began, "job timestamps outside run"
        )
        previous, number = began, 0
        for step in j["steps"]:
            require(
                base.positive(step["number"])
                and number < step["number"]
                and step["status"] == "completed"
                and isinstance(step["name"], str),
                "incomplete or duplicate job steps",
            )
            number = step["number"]
            require(
                step["conclusion"] in {"success", "skipped"}, "unexpected step conclusion in successful job"
            )
            if step["conclusion"] == "skipped":
                continue
            before, after = moment(step["started_at"]), moment(step["completed_at"])
            require(previous <= before <= after <= done, "step timestamps outside job or out of order")
            previous = after
    return run, rows


def select(stack, folder, run, records, names, identity):
    selected = base.select_jobs(folder, records, names, identity)
    archive = AttemptLogs(stack, folder, run, records)
    return {k: ArchiveJob(folder, j.record, k, archive) for k, j in selected.items()}


def completed(job):
    return moment(job.record["completed_at"])


def begins(job):
    return moment(job.record["started_at"])


def deciding_controls(folder, decisions):
    # GitHub's exact normal push/attempt and its successful named control steps establish its verdict.
    # Log bodies are required for the supplemental admission and the heavy comparisons below.
    skipped = [j for j in decisions if j["name"] in UNSCHEDULED_ALL]
    require(
        len(skipped) == 2
        and frozenset(j["name"] for j in skipped) in UNSCHEDULED_SETS
        and all(
            j["conclusion"] == "skipped"
            and j["labels"] == ["ubuntu-latest"]
            and j["steps"] == []
            and all(
                j[k] is None for k in ("runner_id", "runner_name", "runner_group_id", "runner_group_name")
            )
            for j in skipped
        ),
        "normal heavy jobs were not unscheduled",
    )
    controls = base.select_jobs(
        folder,
        [j for j in decisions if j["name"] not in UNSCHEDULED_ALL],
        {k: k for k in base.CHECK_JOBS},
        base.hosted_identity,
    )
    require(
        all(j.conclusion == "success" for j in controls.values()), "normal controls did not all succeed"
    )
    decision = controls["checks"]
    require(
        completed(controls["tier"]) <= begins(controls["fast"])
        and completed(controls["fast"]) <= begins(decision),
        "deciding jobs out of order",
    )
    checkout = decision.step(base.CHECKOUT)
    step = decision.step("Did every needed job pass?")
    require(
        checkout["number"] < step["number"] and checkout["conclusion"] == step["conclusion"] == "success",
        "incomplete deciding step",
    )
    return controls


def admitted_hosted(stack, folder, repo_tree, sha, protected_tip, workflow_blob, deciding_pin, hosted_pin,
                    *, workflow_id=None):
    """Read the exact original deciding and supplemental attempts and verify the admission step."""
    require(folder.is_dir() and not folder.is_symlink(), "expected a real evidence directory")
    normal, decisions = attempt(folder / "deciding", deciding_pin, "push", base.HOSTED_WORKFLOW, sha)
    hosted, tests = attempt(folder / "hosted", hosted_pin, "workflow_run", SUPPLEMENT)
    require(normal["workflow_id"] == CHECKS_ID, "wrong deciding workflow")
    require(workflow_id is None or hosted["workflow_id"] == workflow_id, "unapproved supplement workflow ID")
    caller = hosted["head_sha"]
    git(repo_tree, "cat-file", "-e", protected_tip + "^{commit}")
    first_parent(repo_tree, sha, caller)
    first_parent(repo_tree, caller, protected_tip)
    require(
        git(repo_tree, "ls-tree", "-z", caller + "^{commit}", "--", SUPPLEMENT)
        == f"100644 blob {workflow_blob}\t{SUPPLEMENT}\0".encode(),
        "unapproved supplement workflow blob",
    )
    controls = deciding_controls(folder / "deciding", decisions)
    require(
        moment(normal["updated_at"]) <= moment(hosted["created_at"]),
        "supplement predates completed deciding attempt",
    )
    jobs = select(
        stack,
        folder / "hosted",
        hosted,
        tests,
        {k: k for k in base.TEST_JOBS | {SUPPLEMENT_ADMISSION}},
        base.hosted_identity,
    )
    admit = jobs[SUPPLEMENT_ADMISSION]
    proof = admit.step(PROOF_STEP)
    expected = f"RUNNER-SHADOW-HOSTED source_run_id={normal['id']} source_attempt={normal['run_attempt']} sha={sha}"
    require(
        proof["conclusion"] == "success"
        and [s for s in admit.log(proof) if s.startswith("RUNNER-SHADOW-HOSTED ")] == [expected],
        "admission did not bind the deciding attempt and checkout",
    )
    require(
        all(completed(admit) <= begins(jobs[k]) for k in base.TEST_JOBS),
        "heavy job predates hosted admission",
    )
    return (normal, decisions, controls), (hosted, tests, jobs)


def compare(args, stack):
    (normal, decisions, _), (hosted, tests, jobs) = admitted_hosted(
        stack, args.evidence, args.repo_tree, args.sha, args.protected_tip, args.supplement_workflow_blob,
        args.deciding, args.hosted,
    )
    shadow, mac = attempt(args.evidence / "shadow", args.shadow, "push", SHADOW, args.sha)
    require(len({normal["id"], hosted["id"], shadow["id"]}) == 3, "overlapping runs")
    ids = [j["id"] for rows in (decisions, tests, mac) for j in rows]
    require(len(ids) == len(set(ids)), "duplicate job IDs")
    names = {args.shadow_prefix + k: k for k in base.TEST_JOBS}
    if args.shadow_admission_job:
        require(args.shadow_admission_job not in names, "ambiguous shadow admission name")
        names[args.shadow_admission_job] = "admission"

    def identity(j):
        if j["name"] == args.shadow_admission_job:
            return base.hosted_identity(j)
        return (
            j["runner_group_id"] == args.shadow_group
            and j["runner_group_name"] != "GitHub Actions"
            and args.shadow_runner.get(j["runner_id"]) == j["runner_name"]
            and args.shadow_label in j["labels"]
        )

    local = select(stack, args.evidence / "shadow", shadow, mac, names, identity)
    if "admission" in local:
        require(
            all(completed(local["admission"]) <= begins(local[k]) for k in base.TEST_JOBS),
            "heavy job predates Mac admission",
        )
    # The separately pinned observation reader needs only the admission functions.
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "road/runner/host-job"))
    try:
        from shadow_compare import observe
    except ImportError:
        raise base.EvidenceError("current protected fixed-result reader is unavailable") from None
    inventory = base.module_inventory(args.repo_tree, args.sha)
    suite, fixed, host_times = observe(jobs, args.sha, inventory, None)
    other_suite, other_fixed, mac_times = observe(local, args.sha, inventory, None)
    require(
        suite == other_suite and fixed == other_fixed,
        "suite or fixed counts, selections or verdicts differ",
    )
    if "admission" in local:
        mac_times["admission"] = local["admission"].timing()
    return {
        "result": "matched",
        "checkout_sha": args.sha,
        "deciding": {"run_id": normal["id"], "attempt": normal["run_attempt"]},
        "hosted": {"run_id": hosted["id"], "attempt": hosted["run_attempt"], "jobs": host_times},
        "shadow": {"run_id": shadow["id"], "attempt": shadow["run_attempt"], "jobs": mac_times},
        "suite": suite,
        "fixed": fixed,
    }


def run_pin(text):
    if not re.fullmatch(r"[1-9]\d*/[1-9]\d*", text):
        raise argparse.ArgumentTypeError("use RUN_ID/ATTEMPT")
    return tuple(map(int, text.split("/")))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("sha", "protected-tip", "supplement-workflow-blob", "shadow-label"):
        parser.add_argument("--" + key, required=True)
    parser.add_argument("--repo-tree", type=Path, required=True)
    parser.add_argument("--shadow-group", type=int, required=True)
    parser.add_argument("--shadow-runner", action="append", required=True, metavar="ID:NAME")
    parser.add_argument("--shadow-prefix", default="")
    parser.add_argument("--shadow-admission-job")
    for role in ("deciding", "hosted", "shadow"):
        parser.add_argument("--" + role, type=run_pin, required=True)
    parser.add_argument("evidence", type=Path)
    args = parser.parse_args()
    try:
        require(
            all(
                re.fullmatch(base.SHA, s)
                for s in (args.sha, args.protected_tip, args.supplement_workflow_blob)
            )
            and base.positive(args.shadow_group)
            and args.shadow_label,
            "invalid revision or runner group/label",
        )
        runners = {}
        for text in args.shadow_runner:
            ident, sep, name = text.partition(":")
            require(
                sep and re.fullmatch(r"[1-9]\d*", ident) and name and int(ident) not in runners,
                "invalid or duplicate runner ID",
            )
            runners[int(ident)] = name
        args.shadow_runner = runners
        with ExitStack() as stack:
            print(json.dumps(compare(args, stack), sort_keys=True))
        return 0
    except base.EvidenceError as exc:
        print(f"runner supplement: {exc}", file=sys.stderr)
    except (
        OSError,
        UnicodeError,
        ValueError,
        KeyError,
        TypeError,
        OverflowError,
        zipfile.BadZipFile,
        RuntimeError,
    ):
        print("runner supplement: malformed or unreadable evidence", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
