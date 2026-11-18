#!/usr/bin/env python3
"""road/attack_status.py: record the attacking reviewer's verdict as the commit status `attack`.

    attack_status.py --repo OWNER/NAME --commit <40 hex> --findings FILE [--apply]

FILE is the reviewer's findings file. Its first line is the verdict; a finding is a line that begins `FINDING`.

    VERDICT: PASS              state success
    VERDICT: BLOCK             state failure, with the count of findings (a BLOCK with no finding is refused)
    VERDICT: CANNOT JUDGE      the first: state pending, "second reviewer owed"
                               the second (the commit's newest `attack` status is that pending one):
                               state success, "not judged: first in the sweeper's queue"

Whether a cannot-judge is the first or the second is read from the commit itself, so nothing is kept anywhere
else. The required workflow's `attack` job passes only on state success.

WHOSE status counts is road/attack_identity.toml's: when `creator` names a login only a status that login
created counts, here and in the workflow; when it is empty, any creator's counts if `unbound_allowed = true`
and NONE counts otherwise (the default, and what a missing or unreadable file means). The status that decides
is always the NEWEST one that counts on that very commit: a later failure overrides an earlier success.

It PRINTS the exact calls (`gh api ...`) and does nothing more: no call is made, GitHub is neither read nor
written, unless `--apply` is given. Exit 0; 2 when the file, the commit or the repository name cannot be read as
asked; with `--apply`, 1 when a call fails. Standard library only; runs on Python 3.12."""
import argparse, json, os, re, shlex, subprocess, sys, tomllib

CONTEXT = "attack"
OWED = "second reviewer owed"
NOT_JUDGED = "not judged: first in the sweeper's queue"
VERDICTS = ("PASS", "BLOCK", "CANNOT JUDGE")
_FINDING = re.compile(r"^FINDING\b", re.M)


def read_findings(text):
    """-> (verdict, number of findings); ValueError when the first line is not one of the three."""
    first = text.split("\n", 1)[0].strip()
    if not first.startswith("VERDICT: ") or first[9:] not in VERDICTS:
        raise ValueError(f"the first line must be `VERDICT: ` and one of {', '.join(VERDICTS)}")
    count = len(_FINDING.findall(text))
    if first[9:] == "BLOCK" and count == 0:
        raise ValueError("a BLOCK names at least one finding (a line that begins FINDING)")
    return first[9:], count


def decide(verdict, count, owed):
    """owed: the commit's newest `attack` status is the pending one a first cannot-judge left. -> (state, words)"""
    if verdict == "PASS":
        return "success", "attacked: no blocking finding"
    if verdict == "BLOCK":
        return "failure", f"{count} finding{'s' if count != 1 else ''}"
    return ("success", NOT_JUDGED) if owed else ("pending", OWED)


def identity(path=None):
    """-> (creator, unbound_allowed): the login a status must come from ("" when none is named) and whether,
    with none named, any creator's status counts. A file that is missing or cannot be read as exactly these two
    keys gives ("", False): nothing counts."""
    try:
        with open(path or os.path.join(os.path.dirname(os.path.abspath(__file__)), "attack_identity.toml"), "rb") as fh:
            raw = tomllib.load(fh)
        if set(raw) != {"creator", "unbound_allowed"} or type(raw["creator"]) is not str \
                or type(raw["unbound_allowed"]) is not bool:
            raise ValueError("not exactly creator and unbound_allowed")
        return raw["creator"].strip(), raw["unbound_allowed"]
    except (OSError, ValueError):
        return "", False


def newest(statuses, who, commit):
    """The newest status that counts, or None. statuses: GitHub's list for a commit, newest first; who: what
    `identity()` gave. One counts when it has our context, was set on `commit` itself (its url ends with that
    id) and its creator is the named login, or, with none named, when the unbound mode is allowed."""
    creator, unbound_allowed = who
    if not creator and not unbound_allowed:
        return None
    for s in statuses:
        if s.get("context") == CONTEXT and str(s.get("url", "")).endswith("/" + commit) and (
                not creator or (s.get("creator") or {}).get("login") == creator):
            return s
    return None


def is_owed(statuses, who, commit):
    s = newest(statuses, who, commit)
    return bool(s) and s.get("state") == "pending" and s.get("description") == OWED


def read_call(repo, commit):
    return ["gh", "api", f"repos/{repo}/commits/{commit}/statuses?per_page=100"]


def write_call(repo, commit, state, words):
    return ["gh", "api", "-X", "POST", f"repos/{repo}/statuses/{commit}", "-f", f"state={state}",
            "-f", f"context={CONTEXT}", "-f", f"description={words}"]


def main(argv=None, run=None, who=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--repo", required=True); ap.add_argument("--commit", required=True)
    ap.add_argument("--findings", required=True); ap.add_argument("--apply", action="store_true")
    a = ap.parse_args(argv)
    try:
        if not re.fullmatch(r"[0-9a-f]{40}", a.commit) or not re.fullmatch(r"[\w.-]+/[\w.-]+", a.repo):
            raise ValueError("--commit is 40 hex digits and --repo is OWNER/NAME")
        with open(a.findings, encoding="utf-8") as fh:
            verdict, count = read_findings(fh.read())
        who = identity() if who is None else who
    except (OSError, ValueError) as e:
        print(f"attack_status.py: {e}", file=sys.stderr)
        return 2
    run = run or (lambda call: subprocess.run(call, capture_output=True, text=True))
    if who == ("", False):
        print("note: road/attack_identity.toml names no reviewer identity and does not allow the unbound mode: "
              "the workflow will count no status, this one included")
    owed = False
    if verdict == "CANNOT JUDGE":
        print("read:  " + shlex.join(read_call(a.repo, a.commit)))
        if a.apply:
            done = run(read_call(a.repo, a.commit))
            if done.returncode != 0:
                print("attack_status.py: the read failed; nothing was set", file=sys.stderr)
                return 1
            owed = is_owed(json.loads(done.stdout), who, a.commit)
        else:
            for case, flag in (("if that shows no first cannot-judge", False), ("if it shows one", True)):
                print(f"write, {case}:  " + shlex.join(write_call(a.repo, a.commit, *decide(verdict, count, flag))))
            print("NOT APPLIED (no --apply): nothing was read and nothing was set")
            return 0
    call = write_call(a.repo, a.commit, *decide(verdict, count, owed))
    print("write: " + shlex.join(call))
    if not a.apply:
        print("NOT APPLIED (no --apply): nothing was read and nothing was set")
        return 0
    if run(call).returncode != 0:
        print("attack_status.py: the write failed", file=sys.stderr)
        return 1
    print("APPLIED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
