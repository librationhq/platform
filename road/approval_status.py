#!/usr/bin/env python3
"""road/approval_status.py: record an approver's answer as the commit status `approval` (#959; APPROVAL.md).

    approval_status.py --repo OWNER/NAME --commit <40 hex> --record FILE [--apply]

FILE is the approver's record, as posted on the pull request. It BEGINS with these seven lines, in this order (what
follows them is the approver's answers, and is not read but for a line the tool reads given again):

    APPROVAL: GRANTED            or  APPROVAL: REFUSED
    Commit approved: <40 hex>    the head commit approved; it must be --commit
    Approved by: <name>          the approving session; a parenthesis after the name may say more
    Made by: <name>              the session that made the change
    Attacked by: <name>          the reviewer whose attack the verdict is
    Orchestrated by: <name>      the session that orchestrated the change
    Integration: <words>         main's commit, the head, and the tree they give, as the approver recomputed them

GRANTED sets state success; REFUSED sets state failure. The description names the approver. The approver's name
must differ from the maker's, the attacker's and the orchestrator's: each is compared by its NAME (the words before a
first parenthesis), with letter case, compatibility forms, format characters and blanks read away; none may be
empty. A record that cannot be read as exactly this (a line missing, out of its place, given twice, empty, or a first
line of neither word) is refused: exit 2, nothing is sent. And the text `approval:` occurs ONCE in the whole record,
on its first line, after compatibility folding, removal of format characters and in any letter case: a second one,
in any form a reader sees (a list item, a heading, bold, a code span, mid-line), is refused.

WHOSE status counts is road/approval_identity.toml's, read as road/attack_status.py reads its own file: when
`creator` names a login only a status that login created counts, and none on a pull request that login opened;
when it is empty, any creator's counts if `unbound_allowed = true` and NONE otherwise (also what a missing or
unreadable file means). The status that decides is the NEWEST one that counts on that very commit (road/decide.py
`approval`): a later refusal overrides an earlier approval WHEN `road` NEXT JUDGES, a refusal is answered only by
a later approval on the same commit, and a new head needs a new approval. A status a workflow's own token set never
counts. `road` judges again only when the pull request changes (opened, a push, reopened, an edit of its
description): setting a refusal does not by itself turn a green `road` red. After a refusal that follows a grant,
add a line to the description; whoever merges reads the head's newest `approval` status at the merge
(road/landing_guard.py `approval`).

It PRINTS the exact call (`gh api ...`) and does nothing more unless `--apply` is given; then it makes that one call
and prints APPLIED. Exit 0; 2 when the record, the commit or the repository name cannot be read as asked; with
`--apply`, 1 when the call fails. Standard library only; runs on Python 3.12."""
import argparse, bisect, html, os, re, shlex, subprocess, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import attack_status  # noqa: E402  (how an identity file is read: the attack's own rule, shared)
from scan import shown  # noqa: E402  (how an author-chosen text is printed)
from tier import _ASSIGNED_AFTER_15, _IGNORABLE  # noqa: E402  (portable Unicode 15.0 + default-ignorable)

CONTEXT = "approval"
ANSWERS = {"GRANTED": "success", "REFUSED": "failure"}
LINES = ("Commit approved", "Approved by", "Made by", "Attacked by", "Orchestrated by", "Integration")
LIMIT = 140  # GitHub's longest status description


def identity(path=None):
    """-> (creator, unbound_allowed) from road/approval_identity.toml: road/attack_status.py's reading."""
    return attack_status.identity(path or os.path.join(HERE, "approval_identity.toml"))


_BLANK_FILLERS = frozenset({
    "\u2800", "\u3164", "\u115f", "\u1160", "\uffa0",
    "\U00013440", "\U00013441", "\U00013442", "\U00016fe4", "\U0001bc9d", "\U0001d159", "\ufffc",
})
_HEADER_FORBIDDEN_BREAKS = frozenset({
    "\r", "\x0b", "\x0c", "\x1c", "\x1d", "\x1e", "\x1f", "\x85", "\u2028", "\u2029",
})
_HEADER_RE = re.compile(
    r"^(?:" + "|".join(re.escape(k.casefold()) for k in ("APPROVAL",) + LINES) + r")\s*:"
)
_COMPACT_HEADER_RE = re.compile(
    r"^(?:" + "|".join(re.escape("".join(k.casefold().split())) for k in ("APPROVAL",) + LINES) + r"):"
)
_CM_ESCAPED_PUNCT = re.compile(r"\\(?=[!\"#$%&'()*+,\-./:;<=>?@\[\]^_`{|}~])")
_HTML_TAG = re.compile(r"</?[A-Za-z][^<>\n]*>")
_MD_LINK = re.compile(r"\[([^\[\]\n]*)\]\([^()\n]*\)")


def _strip_html_comments(text):
    out, i = [], 0
    while True:
        start = text.find("<!--", i)
        if start == -1:
            out.append(text[i:])
            return "".join(out)
        end = text.find("-->", start + 4)
        if end == -1:
            out.append(text[i:])
            return "".join(out)
        out.append(text[i:start])
        i = end + 3


def _is_unassigned_portable(c):
    if unicodedata.category(c) == "Cn":
        return True
    if c.isascii():
        return False
    cp = ord(c)
    idx = bisect.bisect_right(_ASSIGNED_AFTER_15, (cp, 0x10FFFF)) - 1
    return idx >= 0 and cp <= _ASSIGNED_AFTER_15[idx][1]


def _strip_invisibles(text, *, strip_cc=False, fillers_as_space=True):
    pre = []
    for c in text:
        if _is_unassigned_portable(c):
            continue
        if strip_cc and not fillers_as_space and c.isspace() and c not in (" ", "\n"):
            continue
        pre.append(c)
    # Unicode §3.13 D146 compatibility decomposition before stripping invisibles.
    text = unicodedata.normalize("NFKD", "".join(pre))
    out = []
    for c in text:
        if c == "\n":
            out.append(c)
            continue
        if c in _BLANK_FILLERS:
            if fillers_as_space:
                out.append(" ")
            continue
        cat = unicodedata.category(c)
        if cat == "Cf" or _IGNORABLE.match(c) or _is_unassigned_portable(c):
            continue
        if strip_cc and cat in ("Cc", "Co", "Cs"):
            if fillers_as_space and c.isspace():
                out.append(" ")
            continue
        if c.isspace():
            if strip_cc and not fillers_as_space and c != " ":
                continue
            out.append(" " if strip_cc else c)
            continue
        out.append(c)
    return "".join(out)


def _fold_d146(text):
    """Unicode §3.13 D146 compatibility caseless fold (NFKD -> casefold -> NFKD -> NFKC)."""
    return unicodedata.normalize("NFKC", unicodedata.normalize("NFKD", text.casefold()))


def name_of(words, *, fillers_as_space=True, collapse_spaces=False):
    """The name a line gives, as it is compared: compatibility-normalized with format/ignorable/control characters
    stripped before splitting on a first parenthesis, with letter case read away and blanks folded to one."""
    text = _strip_invisibles(words, strip_cc=True, fillers_as_space=fillers_as_space).split("(", 1)[0]
    folded = _fold_d146(text)
    return "".join(folded.split()) if collapse_spaces else " ".join(folded.split())


def read_record(text, commit):
    """-> (answer, the approver's name as written); ValueError when the record is not exactly what the header says."""
    text_lf = text.replace("\r\n", "\n")
    lines = text_lf.split("\n")
    if any(c in _HEADER_FORBIDDEN_BREAKS for c in lines[0]):
        raise ValueError("the first line must be `APPROVAL: GRANTED` or `APPROVAL: REFUSED`")
    first = lines[0].strip()
    if not first.startswith("APPROVAL: ") or first[10:] not in ANSWERS:
        raise ValueError("the first line must be `APPROVAL: GRANTED` or `APPROVAL: REFUSED`")
    got = {}
    for key, line in zip(LINES, lines[1:1 + len(LINES)]):
        if not line.startswith(key + ":"):
            raise ValueError(f"line {LINES.index(key) + 2} must begin `{key}:`")
        got[key] = line[len(key) + 1:].strip()
    if len(got) != len(LINES):
        raise ValueError(f"the record must begin with seven lines: APPROVAL, {', '.join(LINES)}")
    raw_body_lines = lines[1 + len(LINES):]
    candidates = list(raw_body_lines)
    candidates.extend("\n".join(raw_body_lines).splitlines())
    for line in lines[:1 + len(LINES)]:
        candidates.extend(line.splitlines()[1:])
    for fillers_as_space in (True, False):
        for line in candidates:
            cleaned = _fold_d146(
                _strip_invisibles(line, strip_cc=True, fillers_as_space=fillers_as_space).lstrip(" \t>")
            )
            normalized = " ".join(cleaned.split())
            compact = "".join(cleaned.split())
            if _HEADER_RE.match(normalized) or _COMPACT_HEADER_RE.match(compact):
                raise ValueError(
                    "a line the tool reads is given twice (an `APPROVAL:` line anywhere, indented or quoted)"
                )
    if any(_is_unassigned_portable(c) for c in text_lf):
        raise ValueError("the record contains an unassigned or non-portable Unicode character")
    if any(c in _HEADER_FORBIDDEN_BREAKS for c in lines[1]) or got["Commit approved"] != commit:
        raise ValueError("`Commit approved:` is not the commit named by --commit")
    for fillers_as_space in (True, False):
        folded = _fold_d146(_strip_invisibles(text_lf, strip_cc=True, fillers_as_space=fillers_as_space))
        if fillers_as_space:
            views = (folded,)
        else:
            md_stripped = re.sub(r"[*_`~]+", "", _CM_ESCAPED_PUNCT.sub("", folded))
            rendered = html.unescape(text_lf)
            rendered = _strip_html_comments(rendered)
            rendered = _HTML_TAG.sub("", rendered)
            rendered = _MD_LINK.sub(r"\1", rendered)
            rendered = re.sub(r"[*_`~]+", "", _CM_ESCAPED_PUNCT.sub("", rendered))
            rendered_folded = _fold_d146(_strip_invisibles(rendered, strip_cc=True, fillers_as_space=False))
            views = (folded, md_stripped, rendered_folded)
        for view in views:
            if len(re.findall(r"approval\s*:", view)) != 1 or not re.match(r"approval:", view.split("\n", 1)[0].lstrip()):
                raise ValueError("`APPROVAL:` occurs once in the record, on its first line, and nowhere else in any form")
    role_forms = {
        key: {
            name_of(got[key], fillers_as_space=mode, collapse_spaces=compact)
            for mode in (True, False)
            for compact in (False, True)
        }
        for key in ("Approved by", "Orchestrated by", "Attacked by", "Made by")
    }
    if not all(any(c.isalnum() for c in form) for forms in role_forms.values() for form in forms):
        raise ValueError("`Approved by:`, `Made by:`, `Attacked by:` and `Orchestrated by:` each name someone")
    for key in ("Approved by", "Orchestrated by", "Attacked by", "Made by"):
        visible_role = unicodedata.normalize(
            "NFKC", _strip_invisibles(got[key], strip_cc=True, fillers_as_space=True).split("(", 1)[0]
        )
        if not any(c.isalnum() for c in visible_role):
            raise ValueError("`Approved by:`, `Made by:`, `Attacked by:` and `Orchestrated by:` each name someone")
    approver_forms = role_forms["Approved by"]
    if approver_forms & role_forms["Made by"]:
        raise ValueError("the approver is the session that made the change: nobody approves what they made")
    if approver_forms & role_forms["Orchestrated by"]:
        raise ValueError("the approver is the session that orchestrated the change: nobody approves what they orchestrated")
    if approver_forms & role_forms["Attacked by"]:
        raise ValueError("the approver is the reviewer who attacked the change: nobody approves what they attacked")
    for fillers_as_space in (True, False):
        integration_visible = _strip_invisibles(got["Integration"], strip_cc=True, fillers_as_space=fillers_as_space)
        if not any(c.isalnum() for c in integration_visible):
            raise ValueError("`Integration:` names the integration that was tested")
    for idx, line in enumerate(lines[:1 + len(LINES)], 1):
        if any(c in _HEADER_FORBIDDEN_BREAKS or c in _BLANK_FILLERS or _is_unassigned_portable(c) for c in line):
            raise ValueError(f"header line {idx} contains an embedded line-break, control, blank-filler, or unassigned character")
    display = unicodedata.normalize(
        "NFKC", _strip_invisibles(got["Approved by"], strip_cc=False, fillers_as_space=True).split("(", 1)[0]
    ).strip()
    if not any(c.isalnum() for c in display):
        raise ValueError("`Approved by:` must display a non-empty name")
    return first[10:], display


def write_call(repo, commit, state, words):
    return ["gh", "api", "-X", "POST", f"repos/{repo}/statuses/{commit}", "-f", f"state={state}",
            "-f", f"context={CONTEXT}", "-f", f"description={words}"]


def _valid_repo(repo):
    if not re.fullmatch(r"[A-Za-z0-9._-]+/[A-Za-z0-9._-]+", repo):
        return False
    owner, name = repo.split("/", 1)
    return owner not in (".", "..") and name not in (".", "..")


def main(argv=None, run=None, who=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--repo", required=True); ap.add_argument("--commit", required=True)
    ap.add_argument("--record", required=True); ap.add_argument("--apply", action="store_true")
    a = ap.parse_args(argv)
    try:
        if not re.fullmatch(r"[0-9a-f]{40}", a.commit) or not _valid_repo(a.repo):
            raise ValueError("--commit is 40 hex digits and --repo is OWNER/NAME")
        with open(a.record, encoding="utf-8", newline="") as fh:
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
