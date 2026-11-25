#!/usr/bin/env python3
"""road/approval_status.py: record an approver's answer as the commit status `approval` (#959; APPROVAL.md).

    approval_status.py --repo OWNER/NAME --commit <40 hex> --record FILE [--apply]

FILE is the approver's record, as posted on the pull request. It BEGINS with these five lines, in this order (what
follows them is the approver's answers, and is not read):

    APPROVAL: GRANTED            or  APPROVAL: REFUSED
    Commit approved: <40 hex>    the head commit approved; it must be --commit
    Approved by: <name>          the approving session; a parenthesis after the name may say more
    Orchestrated by: <name>      the session that orchestrated the change
    Integration: <words>         main's commit, the head, and the tree they give, as the approver recomputed them

GRANTED sets state success; REFUSED sets state failure. The description names the approver. The two names must
differ: each is compared by its NAME (the words before a first parenthesis), with letter case, compatibility forms,
format characters and blanks read away; neither may be empty. A record that cannot be read as exactly this (a
line missing, out of its place, given twice, empty, or a first line of neither word) is refused: exit 2, nothing
is sent.

WHOSE status counts is road/approval_identity.toml's, read as road/attack_status.py reads its own file: when
`creator` names a login only a status that login created counts, and none on a pull request that login opened;
when it is empty, any creator's counts if `unbound_allowed = true` and NONE otherwise (also what a missing or
unreadable file means). The status that decides is the NEWEST one that counts on that very commit (road/decide.py
`approval`): a later refusal overrides an earlier approval, a refusal is answered only by a later approval on the
same commit, and a new head needs a new approval. A status a workflow's own token set never counts.

It PRINTS the exact call (`gh api ...`) and does nothing more unless `--apply` is given; then it makes that one call
and prints APPLIED. Exit 0; 2 when the record, the commit or the repository name cannot be read as asked; with
`--apply`, 1 when the call fails. Standard library only; runs on Python 3.12."""
import argparse, os, re, shlex, subprocess, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import attack_status  # noqa: E402  (whose status counts, and which is the newest: the attack's own rule, shared)
from scan import shown  # noqa: E402  (how an author-chosen text is printed)

CONTEXT = "approval"
ANSWERS = {"GRANTED": "success", "REFUSED": "failure"}
LINES = ("Commit approved", "Approved by", "Orchestrated by", "Integration")
LIMIT = 140  # GitHub's longest status description


def identity(path=None):
    """-> (creator, unbound_allowed) from road/approval_identity.toml: road/attack_status.py's reading."""
    return attack_status.identity(path or os.path.join(HERE, "approval_identity.toml"))


def counting(statuses, who, commit):
    """The `approval` statuses that count, newest first: road/attack_status.py's `counting`."""
    return attack_status.counting(statuses, who, commit, CONTEXT)


def name_of(words):
    """The name a line gives, as it is compared: the words before a first parenthesis, in compatibility form, with
    format characters and letter case read away and blanks folded to one."""
    text = unicodedata.normalize("NFKC", words.split("(", 1)[0])
    text = "".join(c for c in text if unicodedata.category(c) != "Cf")
    return " ".join(unicodedata.normalize("NFKC", text.casefold()).split())


def read_record(text, commit):
    """-> (answer, the approver's name as written); ValueError when the record is not exactly what the header says."""
    lines = text.split("\n")
    first = lines[0].strip()
    if not first.startswith("APPROVAL: ") or first[10:] not in ANSWERS:
        raise ValueError("the first line must be `APPROVAL: GRANTED` or `APPROVAL: REFUSED`")
    got = {}
    for key, line in zip(LINES, lines[1:5]):
        if not line.startswith(key + ":"):
            raise ValueError(f"line {LINES.index(key) + 2} must begin `{key}:`")
        got[key] = line[len(key) + 1:].strip()
    if len(got) != len(LINES):
        raise ValueError(f"the record must begin with five lines: APPROVAL, {', '.join(LINES)}")
    later = [line for line in lines[5:] if line.startswith(tuple(k + ":" for k in ("APPROVAL",) + LINES))]
    if later:
        raise ValueError("a line the tool reads is given twice")
    if got["Commit approved"] != commit:
        raise ValueError("`Commit approved:` is not the commit named by --commit")
    approver, orchestrator = name_of(got["Approved by"]), name_of(got["Orchestrated by"])
    if not approver or not orchestrator:
        raise ValueError("`Approved by:` and `Orchestrated by:` each name someone")
    if approver == orchestrator:
        raise ValueError("the approver is the session that orchestrated the change: nobody approves what they orchestrated")
    if not got["Integration"]:
        raise ValueError("`Integration:` names the integration that was tested")
    return first[10:], got["Approved by"].split("(", 1)[0].strip()


def write_call(repo, commit, state, words):
    return ["gh", "api", "-X", "POST", f"repos/{repo}/statuses/{commit}", "-f", f"state={state}",
            "-f", f"context={CONTEXT}", "-f", f"description={words}"]


def main(argv=None, run=None, who=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--repo", required=True); ap.add_argument("--commit", required=True)
    ap.add_argument("--record", required=True); ap.add_argument("--apply", action="store_true")
    a = ap.parse_args(argv)
    try:
        if not re.fullmatch(r"[0-9a-f]{40}", a.commit) or not re.fullmatch(r"[\w.-]+/[\w.-]+", a.repo):
            raise ValueError("--commit is 40 hex digits and --repo is OWNER/NAME")
        with open(a.record, encoding="utf-8") as fh:
            answer, approver = read_record(fh.read(), a.commit)
        who = identity() if who is None else who
    except (OSError, ValueError) as e:
        print(f"approval_status.py: {e}", file=sys.stderr)
        return 2
    run = run or (lambda call: subprocess.run(call, capture_output=True, text=True))
    if who == ("", False):
        print("note: road/approval_identity.toml names no approver identity and does not allow the unbound mode: "
              "the workflow will count no status, this one included")
    words = shown(f"{'approved' if answer == 'GRANTED' else 'refused'} by {approver}")[:LIMIT]
    call = write_call(a.repo, a.commit, ANSWERS[answer], words)
    print("write: " + shlex.join(call))
    if not a.apply:
        print("NOT APPLIED (no --apply): nothing was read and nothing was set")
        return 0
    if run(call).returncode != 0:
        print("approval_status.py: the write failed", file=sys.stderr)
        return 1
    print("APPLIED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
