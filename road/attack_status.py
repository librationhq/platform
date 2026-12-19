#!/usr/bin/env python3
"""road/attack_status.py: record the attacking reviewer's verdict as the commit status `attack`.

    attack_status.py --repo OWNER/NAME --commit <40 hex> --findings FILE [--apply]

FILE is the reviewer's findings file. Its first line is the verdict; a finding is a line that begins `FINDING`.

    VERDICT: PASS              state success
    VERDICT: BLOCK             state failure, with the count of findings (a BLOCK with no finding is refused)
    VERDICT: CANNOT JUDGE      state pending, with the reason (the first line of the file after the verdict that
                               is not blank), the first time and every later time

A reviewer that cannot judge is never a pass: no verdict but PASS gives success, here or in the workflow, however
often it is recorded. The required workflow's `attack` job passes only on state success.

WHOSE status counts is road/attack_identity.toml's: when `creator` names a login only a status that login
created counts; when it is empty, any creator's counts if `unbound_allowed = true` and NONE counts otherwise (the
default, and what a missing or unreadable file means). The status that decides is always the NEWEST one that
counts on that very commit: a later failure or pending overrides an earlier success, and a failure is answered
only by a PASS recorded later on the same commit. A status a workflow's own token set (`github-actions[bot]`)
never counts: code of a change can run under that token. The same counting decides road/approval_status.py's
`approval` status (#959): `counting` takes the context.

It PRINTS the exact call (`gh api ...`) and does nothing more: no call is made, GitHub is neither read nor
written, unless `--apply` is given. Exit 0; 2 when the file, the commit or the repository name cannot be read as
asked; with `--apply`, 1 when the call fails. Standard library only; runs on Python 3.12."""
import argparse, os, re, shlex, subprocess, sys, tomllib

CONTEXT = "attack"
CANNOT = "cannot judge: "
WORKFLOW_TOKEN = "github-actions[bot]"  # the login of a status a workflow run's own token set
VERDICTS = ("PASS", "BLOCK", "CANNOT JUDGE")
_FINDING = re.compile(r"^FINDING\b", re.M)


def read_findings(text):
    """-> (verdict, number of findings, the reason: the first line after the verdict that is not blank, its
    blanks folded, at most 100 characters); ValueError when the first line is not one of the three."""
    first, _, rest = text.partition("\n")
    first = first.strip()
    if not first.startswith("VERDICT: ") or first[9:] not in VERDICTS:
        raise ValueError(f"the first line must be `VERDICT: ` and one of {', '.join(VERDICTS)}")
    count = len(_FINDING.findall(text))
    if first[9:] == "BLOCK" and count == 0:
        raise ValueError("a BLOCK names at least one finding (a line that begins FINDING)")
    reason = next((" ".join(line.split()) for line in rest.split("\n") if line.strip()), "no reason given")
    return first[9:], count, "".join(c if c.isprintable() else "?" for c in reason)[:100]


def decide(verdict, count, reason):
    """-> (state, words). Only PASS gives success; a cannot-judge is pending, the first time and every time."""
    if verdict == "PASS":
        return "success", "attacked: no blocking finding"
    if verdict == "BLOCK":
        return "failure", f"{count} finding{'s' if count != 1 else ''}"
    return "pending", CANNOT + reason


def identity(path=None):
    """-> (creator, unbound_allowed): the login a status must come from ("" when none is named) and whether,
    with none named, any creator's status counts. A file that is missing or cannot be read as exactly these two
    keys gives ("", False): nothing counts. `path`: another identity file of this form (road/approval_status.py's)."""
    try:
        with open(path or os.path.join(os.path.dirname(os.path.abspath(__file__)), "attack_identity.toml"), "rb") as fh:
            raw = tomllib.load(fh)
        if set(raw) != {"creator", "unbound_allowed"} or type(raw["creator"]) is not str \
                or type(raw["unbound_allowed"]) is not bool:
            raise ValueError("not exactly creator and unbound_allowed")
        return raw["creator"].strip(), raw["unbound_allowed"]
    except (OSError, ValueError):
        return "", False


def _login(status):
    actor = status.get("creator")
    if not isinstance(actor, dict):
        return ""
    raw = actor.get("login")
    if not isinstance(raw, str) or not raw.strip():
        return ""
    return raw


def counting(statuses, who, commit, context=CONTEXT):
    """The statuses that count, newest first. statuses: GitHub's list for a commit, newest first; who: what
    `identity()` gave. One counts when it has the context (`attack`, or road/approval_status.py's `approval`), was
    set on `commit` itself (forty hex digits, and its url ends with them), has a non-empty creator login that was
    not set by a workflow's own token, and its creator is the named login, or, with none named, when the unbound
    mode is allowed."""
    creator, unbound_allowed = who
    if (not creator and not unbound_allowed) or not re.fullmatch(r"[0-9a-f]{40}", commit):
        return []
    out = []
    for s in statuses:
        if not isinstance(s, dict) or s.get("context") != context or not str(s.get("url", "")).endswith("/" + commit):
            continue
        who_login = _login(s)
        if not who_login or who_login.strip().casefold() == WORKFLOW_TOKEN:
            continue
        if creator and who_login != creator:
            continue
        out.append(s)
    return out


def newest(statuses, who, commit, context=CONTEXT):
    """The newest status that counts, or None."""
    return next(iter(counting(statuses, who, commit, context)), None)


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
            verdict, count, reason = read_findings(fh.read())
        who = identity() if who is None else who
    except (OSError, ValueError) as e:
        print(f"attack_status.py: {e}", file=sys.stderr)
        return 2
    run = run or (lambda call: subprocess.run(call, capture_output=True, text=True))
    if who == ("", False):
        print("note: road/attack_identity.toml names no reviewer identity and does not allow the unbound mode: "
              "the workflow will count no status, this one included")
    call = write_call(a.repo, a.commit, *decide(verdict, count, reason))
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
