#!/usr/bin/env python3
"""tools/session.py — the campaign's resume point, in any harness.

WHY THIS FILE EXISTS. The state of this campaign used to be hand-written prose
in `exchange/THE_HANDOFF.md` §1. It went stale the moment anything landed, and
a human regenerated it by hand after every landing. That is the defect this
program cures, under one rule:

    DERIVED FACTS ARE DERIVED AT RUN TIME. ONLY WHAT CANNOT BE MEASURED IS
    STORED, and every stored fact names why it could not be measured.

It supersedes `exchange/check_handoff.py` and §9.2b of THE HANDOFF, keeping that
file's definition-carrying rows and its self-test — and DROPPING its pinned-count
assertions, deliberately. A count asserted in a document is a defect with a known
cost: on 2026-09-05 the boot package's §1.1 carried hand-written counts, an
instrument asserted them, and the landing that changed the repository turned that
instrument red inside its own commit, twice, costing two pull requests. So NO
DOCUMENT CARRIES A COUNT ANY MORE. `verify` asserts only INVARIANTS — things that
must be true of any healthy tree at any commit — and every number this program
prints is a MEASUREMENT carrying the command that produced it. With nothing
asserting a count, nothing needs pinning, and there is no pin.

    python3 tools/session.py status    # the RESUMED block: where we are, what is next, what is in flight
    python3 tools/session.py verify    # every check
    python3 tools/session.py doctor    # what this machine and this harness can and cannot do
    python3 tools/session.py docket    # the ordered work list with each item's status
    python3 tools/session.py pause     # record a handoff into session/HANDOFF_LOG.md
    python3 tools/session.py resume    # the newest pause entry, then orientation

`pause` also screens that entry with the repository's own person-data guard and
pushes the three checkpoint files to `refs/heads/checkpoint/<harness>-<machine>`,
so the pause survives a change of MACHINE and not only of harness (founder ruling
6 of 2026-09-12; the gap is measured in
`evidence/verify/artifacts/continuity-pause-does-not-travel.txt`). `status` and
`resume` warn when such a ref carries an entry this tree has never seen. A
checkpoint ref is NOT canon and carries no verdict, nothing merges it, and the
gate never reads it — see `pause --help` and the CHECKPOINT section below.

Every subcommand takes --json. Overrides: --repo, --state, --work, --harness.

EXIT CODES, the same in every subcommand:
    0  clean
    1  drift, a degradation, or a refusal. `verify` returns it when a row is red.
       `status` and `resume` return it when there is NO state file, which leaves
       the docket, the authority line and the declared in-flight state
       unanswerable. `pause` returns it for every refusal: a clean pause over a
       dirty tree, an open pull request, an unknown pull-request count with no
       --no-open-pr, --in-flight with no --kind that nothing measured settles,
       a --no-open-pr a measurement contradicts, or an entry THE REPOSITORY'S OWN
       person-data guard reds — for which the entry is written and NOTHING is
       committed and NOTHING is pushed.
    2  a broken instrument — the repository is not there, no repository resolved
       at all, `git` is not there, THE STATE FILE WILL NOT PARSE (which is not
       the same as its being absent, and `status` returned 0 for it once), or
       the self-test proved nothing.

TWO LAWS THIS PROGRAM IS BUILT TO OBEY, both of which cost this campaign
something:

  * A MISSING TOOL MUST NEVER READ AS A CLEAN ANSWER. If `gh` is absent or
    unauthenticated, the open-pull-request count prints UNKNOWN and says why.
    It never prints 0. That mistake cost a landing.
  * DEFINE WHAT YOU COUNT OR REPORT NO NUMBER. Every count printed here
    carries the command that produced it.

Standard library only. Python 3.9 through 3.14 — no `match`, no `tomllib`-only
path (see PARSE_TOML below), no 3.10+ syntax.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import importlib.util
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

# ─────────────────────────────────────────────────────────────────────────────
# WHERE THINGS ARE. Resolved in this order so the file works before it is
# landed (from the build directory), after it is landed (as <repo>/tools/
# session.py), and from a clone somewhere else entirely.
# ─────────────────────────────────────────────────────────────────────────────

# THERE IS NO DEFAULT REPOSITORY AND NO DEFAULT WORKING DIRECTORY, DELIBERATELY.
# A hardcoded absolute path is a path on ONE machine. A fallback to one is how
# this program, run from a directory that is not a clone, silently measured a
# repository nobody had named and reached real GitHub about it. `resolve_repo()`
# REFUSES instead (exit 2), naming the four things it tried; and the working
# directory's last resort is <repo>/evidence, which is at least inside the tree
# being measured and whose absence every consumer already reports by name.

# ─────────────────────────────────────────────────────────────────────────────
# THE WALLS, named here so the program itself carries them (§2 of THE HANDOFF).
# ─────────────────────────────────────────────────────────────────────────────

# The founder's sealed set — `3_Engineering.md` §22. READ-ONLY: this program
# reads them and never writes one, and neither may you. Every one is tested for
# existence by `verify`, because a protection rule naming a path that does not
# exist protects nothing and fails silently.
SEALED = [
    ".github/workflows/ai-code-gates.yml",
    ".gitignore",
    "evals/run_evals.py",
    "evals/statespec_shards.py",
    "loop.sh",
    "evals/check_pins.py",
    "packages/spine/understand/prompts.py",
    "PROMPTS_RATIFICATION.md",
    "AGENTS.md",
    "Dockerfile",
    "packages/spine/pyproject.toml",
    "3_Engineering.md",
]

# The two phantoms. A campaign brief carried these as protected paths through a
# whole night of dispatches; the real files were therefore named as protected
# nowhere. They must stay ABSENT, and `verify` fails if one appears.
PHANTOMS = ["crucible/check_pins.py", "packages/spine/prompts.py"]

# Never opened by this program, at any depth, for any reason (§2.2).
NEVER_OPEN = ("/sheets/", "/exchange/founder-lane/", "/exchange/sealed-lane/", "/crucible/ANSWERS")
NEVER_OPEN_SUBSTR = ("DOSSIER", ".env")

# ─────────────────────────────────────────────────────────────────────────────
# THE COVENANT PINS (§9.1). Verified by pasted value, never by assertion.
# ─────────────────────────────────────────────────────────────────────────────

CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
VISION_SHA_PREFIX = "b9604ecdffe73bfc"

# The six recorded kills. A KILLED GATE is a capture with no `RESULT:` line at
# all — and, by the counting rule the README learned the hard way, a capture
# with no verdict is a kill ONLY IF no pull request of that landing exists.
KNOWN_KILLS = [
    "land-capture-arc2-ledger.txt",
    "land-capture-arc3-ledger.txt",
    "land-capture-arc5-ledger.txt",
    "land-capture-arc5b.txt",
    "land-capture-freeze-hardening-2.txt",
    "land-capture-manifest-rows-3.txt",
]

SCHEMA_KNOWN = (1,)

# The append-only pause log. A pause must be CHEAP — every commit here costs a
# ten-minute gate, so `pause` writes the log in the working tree and does not
# commit. That leaves exactly one path dirty, and it is DECLARED: `status` names
# it and the in-flight reconciliation does not count it as a half-made landing.
HANDOFF_LOG = "session/HANDOFF_LOG.md"

# ── THE CLAUDE.md / AGENTS.md MIRROR (founder ruling 4 of 2026-09-05) ────────
# "The two files become one canonical body with a single marked harness-specific
# block each; the rule that they stay identical outside that block is carried in
# both files and ENFORCED BY AN INSTRUMENT, not by memory."
#
# The instrument is a sibling agent's function, to be published at
# <campaign>/build/harness/. It was NOT there when this was written, so what
# follows is a STUB and its verify row FAILS BY DEFAULT. That is deliberate: an
# unwired check that prints PASS is worse than no check, and this way its absence
# is loud. Folding in the sibling's function is one edit — replace the body and
# set MIRROR_CHECK_WIRED = True.
MIRROR_CHECK_WIRED = True

# ── FOLDED IN VERBATIM from <campaign>/build/harness/mirror_check.py, written by
# the sibling agent to its own specification in harness/MIRROR_SPEC.md. Its own
# self-test reads 10 of 10 — one clean pass, eight falsifications each required to
# turn red for a named reason, one missing-file case. Nothing below was reworded:
# a check you paraphrase is a check you have changed.

START_RE = re.compile(r"^## HARNESS BLOCK: ([A-Z0-9][A-Z0-9 .+-]*) ONLY$")
END_LINE = "## END HARNESS BLOCK"
GUARD = "*If you are not {label}, ignore this block: it is not addressed to you.*"

_CLIP = 120


def _clip(s):
    return s if len(s) <= _CLIP else s[:_CLIP] + "..."


def _split(name, text):
    """Return (prefix_lines, label, suffix_lines) or None, plus failures."""
    lines = text.split("\n")
    starts = [(i, m.group(1)) for i, m in
              ((i, START_RE.match(l)) for i, l in enumerate(lines)) if m]
    ends = [i for i, l in enumerate(lines) if l == END_LINE]
    fails = []
    if len(starts) != 1:
        fails.append(
            f"{name}: expected exactly one start marker matching "
            f"'## HARNESS BLOCK: <LABEL> ONLY', found {len(starts)}")
    if len(ends) != 1:
        fails.append(
            f"{name}: expected exactly one line '{END_LINE}', found {len(ends)}")
    if fails:
        return None, fails
    start, label = starts[0]
    end = ends[0]
    if end <= start:
        return None, [f"{name}: '{END_LINE}' at line {end + 1} does not follow "
                      f"the start marker at line {start + 1}"]
    guard = GUARD.format(label=label)
    if start + 1 >= len(lines) or lines[start + 1] != guard:
        found = lines[start + 1] if start + 1 < len(lines) else "<end of file>"
        fails.append(f"{name}: line {start + 2} must be exactly {guard!r}, "
                     f"found {_clip(found)!r}")
    return (lines[:start], label, lines[end + 1:]), fails


def check_mirror(claude_text, agents_text):
    """Compare the two files outside their harness blocks. [] means it holds."""
    c, fails = _split("CLAUDE.md", claude_text)
    a, more = _split("AGENTS.md", agents_text)
    fails = fails + more
    if c is None or a is None:
        return fails

    c_prefix, c_label, c_suffix = c
    a_prefix, a_label, a_suffix = a

    if c_label == a_label:
        fails.append(
            f"both files declare the same harness block label {c_label!r}; each "
            f"file carries its own harness's block, so the labels must differ")
    if len(c_prefix) != len(a_prefix):
        fails.append(
            f"the harness block sits at a different place in each file: "
            f"{len(c_prefix)} shared lines precede it in CLAUDE.md, "
            f"{len(a_prefix)} in AGENTS.md")

    c_body = c_prefix + c_suffix
    a_body = a_prefix + a_suffix
    if c_body == a_body:
        return fails

    diffs = [i for i in range(max(len(c_body), len(a_body)))
             if (c_body[i] if i < len(c_body) else None)
             != (a_body[i] if i < len(a_body) else None)]
    i = diffs[0]
    cl = c_body[i] if i < len(c_body) else "<end of file>"
    al = a_body[i] if i < len(a_body) else "<end of file>"
    fails.append(
        f"the shared body differs on {len(diffs)} line(s); first difference at "
        f"shared line {i + 1}:\n"
        f"  CLAUDE.md: {_clip(cl)!r}\n"
        f"  AGENTS.md: {_clip(al)!r}\n"
        f"  ruling 4 of 2026-09-05: an edit to one file is made to the other in "
        f"the same change unless it is genuinely harness-specific.")
    return fails


def verify_mirror(repo_root="."):
    """Read the pair from repo_root and check it. [] means the mirror holds."""
    root = Path(repo_root)
    out = []
    texts = {}
    for name in ("CLAUDE.md", "AGENTS.md"):
        p = root / name
        if not p.is_file():
            out.append(f"{name}: not found at {p}")
        else:
            texts[name] = p.read_text(encoding="utf-8")
    if out:
        return out
    return check_mirror(texts["CLAUDE.md"], texts["AGENTS.md"])


def harness_block_mirror(claude_text, agents_text):
    """(ok, detail) for one verify row. The work is check_mirror's, above."""
    fails = check_mirror(claude_text, agents_text)
    if not fails:
        return True, ("the shared body is byte-identical and both fences are well formed "
                      "(one start marker, one end marker, the guard line, differing labels, "
                      "the block at the same offset)")
    return False, " | ".join(f.replace("\n", " ") for f in fails)

# The files this architecture writes BY HAND, and the marker pattern a fill step
# is meant to replace: two underscores, an upper-case name, two underscores. A
# banner or a log entry that still carries one is asserting something nobody
# measured. Factored out here so `--selftest` can re-run the predicate itself
# against a deliberately unfilled text rather than trusting a recorded boolean.
FILL_WATCHED = ("START_HERE.md", "session/HANDOFF_LOG.md", "session/STATE.toml")
_FILL_MARKER = re.compile(r"__[A-Z][A-Z0-9_]*__")


def fill_markers(text):
    """Every unfilled fill marker in `text`, sorted. [] means the file is filled."""
    return sorted(set(_FILL_MARKER.findall(text)))


THREE_SENTENCES = [
    "One land at a time — never edit the tree while a gate is running.",
    "Maker != checker: nothing is doored by the hand that made it.",
    "Nothing checks itself; a finding that collides with a founder ruling is a fork for him, never a fix by you.",
]


# ═════════════════════════════════════════════════════════════════════════════
# PARSE_TOML — a strict reader for the subset `session/STATE.toml` uses.
#
# `tomllib` is standard library only from Python 3.11 and this must run on 3.9.
# So: parse with tomllib when it exists, ALWAYS parse with the reader below as
# well, and make any disagreement between the two a visible finding rather than
# a silent version-dependent difference. There is deliberately NO WRITER — a
# round-trip writer that dropped comments would destroy the state file's own
# documentation. State edits are made by hand, or by the narrow targeted
# rewrite in `set_in_flight()`, which touches four values and nothing else.
#
# Supported: tables, arrays of tables, basic and literal strings (single and
# triple quoted), integers, floats, booleans, arrays, comments. Everything else
# — dotted keys, inline tables, bare dates — is REFUSED BY NAME, because a
# reader that guesses is worse than one that stops.
# ═════════════════════════════════════════════════════════════════════════════


class TomlError(ValueError):
    pass


_BARE = re.compile(r"[A-Za-z0-9_-]+")
_INT = re.compile(r"[+-]?(?:0|[1-9](?:_?[0-9])*)")
_FLOAT = re.compile(r"[+-]?(?:0|[1-9](?:_?[0-9])*)(?:\.[0-9](?:_?[0-9])*)?(?:[eE][+-]?[0-9]+)?")
_DATEISH = re.compile(r"\d{4}-\d{2}-\d{2}")
_ESCAPES = {"b": "\b", "t": "\t", "n": "\n", "f": "\f", "r": "\r", '"': '"', "\\": "\\"}


def _line_of(text, pos):
    return text.count("\n", 0, pos) + 1


def parse_toml(text):
    """Parse the supported subset. Raises TomlError naming the line on anything
    it does not understand."""
    if text.startswith("﻿"):
        text = text[1:]
    root = {}
    cur = root
    i, n = 0, len(text)

    def skip(j, newlines=True):
        while j < n:
            c = text[j]
            if c == "#":
                while j < n and text[j] != "\n":
                    j += 1
            elif c in " \t\r" or (newlines and c == "\n"):
                j += 1
            else:
                break
        return j

    def key_at(j):
        if text[j] in "\"'":
            v, j = string_at(j)
            return v, j
        m = _BARE.match(text, j)
        if not m:
            raise TomlError("line %d: expected a key" % _line_of(text, j))
        return m.group(0), m.end()

    def string_at(j):
        q = text[j]
        if text.startswith(q * 3, j):
            j += 3
            if text.startswith("\n", j):
                j += 1
            end = text.find(q * 3, j)
            if end < 0:
                raise TomlError("line %d: unterminated multi-line string" % _line_of(text, j))
            raw = text[j:end]
            return (raw if q == "'" else unescape(raw, j)), end + 3
        j += 1
        out, start = [], j
        while True:
            if j >= n or text[j] == "\n":
                raise TomlError("line %d: unterminated string" % _line_of(text, start))
            c = text[j]
            if c == q:
                return ("".join(out) if q == "'" else unescape("".join(out), start)), j + 1
            if c == "\\" and q == '"':
                out.append(text[j:j + 2])
                j += 2
                continue
            out.append(c)
            j += 1

    def unescape(raw, at):
        out, k = [], 0
        while k < len(raw):
            c = raw[k]
            if c != "\\":
                out.append(c)
                k += 1
                continue
            e = raw[k + 1] if k + 1 < len(raw) else ""
            if e in _ESCAPES:
                out.append(_ESCAPES[e])
                k += 2
            elif e in ("u", "U"):
                w = 4 if e == "u" else 8
                out.append(chr(int(raw[k + 2:k + 2 + w], 16)))
                k += 2 + w
            elif e == "\n":  # line-ending backslash: swallow the whitespace
                k += 2
                while k < len(raw) and raw[k] in " \t\r\n":
                    k += 1
            else:
                raise TomlError("line %d: unknown escape \\%s" % (_line_of(text, at), e))
        return "".join(out)

    def value_at(j):
        c = text[j]
        if c in "\"'":
            return string_at(j)
        if text.startswith("true", j):
            return True, j + 4
        if text.startswith("false", j):
            return False, j + 5
        if c == "{":
            raise TomlError("line %d: inline tables are not supported by this reader; "
                            "use a [table] instead" % _line_of(text, j))
        if c == "[":
            j = skip(j + 1)
            arr = []
            while j < n and text[j] != "]":
                v, j = value_at(j)
                arr.append(v)
                j = skip(j)
                if j < n and text[j] == ",":
                    j = skip(j + 1)
                elif j < n and text[j] != "]":
                    raise TomlError("line %d: expected ',' or ']' in array" % _line_of(text, j))
            if j >= n:
                raise TomlError("line %d: unterminated array" % _line_of(text, j - 1))
            return arr, j + 1
        if _DATEISH.match(text, j):
            raise TomlError("line %d: bare dates and date-times are not supported by this "
                            "reader; quote the value so every Python version reads it the "
                            "same way" % _line_of(text, j))
        m = _FLOAT.match(text, j)
        if m and ("." in m.group(0) or "e" in m.group(0) or "E" in m.group(0)):
            return float(m.group(0).replace("_", "")), m.end()
        m = _INT.match(text, j)
        if m:
            return int(m.group(0).replace("_", "")), m.end()
        raise TomlError("line %d: cannot read a value here: %r"
                        % (_line_of(text, j), text[j:j + 20]))

    def descend(container, path, j, array):
        node = container
        for part in path[:-1]:
            nxt = node.get(part)
            if nxt is None:
                nxt = node[part] = {}
            if isinstance(nxt, list):
                nxt = nxt[-1]
            if not isinstance(nxt, dict):
                raise TomlError("line %d: %r is not a table" % (_line_of(text, j), part))
            node = nxt
        last = path[-1]
        if array:
            lst = node.setdefault(last, [])
            if not isinstance(lst, list):
                raise TomlError("line %d: %r was defined as a table, not an array of tables"
                                % (_line_of(text, j), last))
            fresh = {}
            lst.append(fresh)
            return fresh
        if last in node and isinstance(node[last], dict) and node[last]:
            raise TomlError("line %d: table [%s] defined twice" % (_line_of(text, j), ".".join(path)))
        return node.setdefault(last, {})

    while True:
        i = skip(i)
        if i >= n:
            break
        if text[i] == "[":
            array = text.startswith("[[", i)
            j = i + (2 if array else 1)
            path = []
            while True:
                j = skip(j, newlines=False)
                k, j = key_at(j)
                path.append(k)
                j = skip(j, newlines=False)
                if j < n and text[j] == ".":
                    j += 1
                    continue
                break
            close = "]]" if array else "]"
            if not text.startswith(close, j):
                raise TomlError("line %d: expected %r closing the table header"
                                % (_line_of(text, i), close))
            cur = descend(root, path, i, array)
            i = j + len(close)
            continue
        k, i = key_at(i)
        i = skip(i, newlines=False)
        if i < n and text[i] == ".":
            raise TomlError("line %d: dotted keys are not supported by this reader; "
                            "write a [table] instead" % _line_of(text, i))
        if i >= n or text[i] != "=":
            raise TomlError("line %d: expected '=' after key %r" % (_line_of(text, i), k))
        i = skip(i + 1, newlines=False)
        v, i = value_at(i)
        if k in cur:
            raise TomlError("line %d: key %r defined twice" % (_line_of(text, i), k))
        cur[k] = v
        j = skip(i, newlines=False)
        if j < n and text[j] not in "\n":
            raise TomlError("line %d: trailing junk after a value: %r"
                            % (_line_of(text, j), text[j:j + 20]))
        i = j
    return root


def read_toml(path):
    """Returns (data, notes). `notes` names any disagreement between the two
    readers, or the reason only one of them ran."""
    with open(path, "rb") as fh:
        raw = fh.read()
    text = raw.decode("utf-8")
    notes = []
    mine = err_mine = None
    try:
        mine = parse_toml(text)
    except TomlError as exc:
        err_mine = str(exc)
    try:
        import tomllib  # noqa: F401  (3.11+)
    except ImportError:
        if err_mine:
            raise TomlError(err_mine)
        notes.append("read by the built-in reader alone; tomllib arrives in Python 3.11 "
                     "and this is %d.%d" % sys.version_info[:2])
        return mine, notes
    import tomllib
    try:
        ref = tomllib.loads(text)
    except Exception as exc:  # tomllib's own error type varies by version
        if err_mine:
            raise TomlError("both readers refused: tomllib says %s; this reader says %s"
                            % (exc, err_mine))
        notes.append("DISAGREEMENT: tomllib refuses this file (%s) but the built-in reader "
                     "accepted it" % exc)
        return mine, notes
    if err_mine:
        notes.append("DISAGREEMENT: tomllib accepted this file but the built-in reader "
                     "refused it (%s) — it would not parse on Python 3.9 or 3.10" % err_mine)
        return ref, notes
    if mine != ref:
        notes.append("DISAGREEMENT: the two readers produced different structures — "
                     "tomllib's is used here, but this file reads differently on Python 3.9")
    return ref, notes


# ═════════════════════════════════════════════════════════════════════════════
# THE WORLD — every fact below is measured when it is printed.
# ═════════════════════════════════════════════════════════════════════════════

UNKNOWN = "UNKNOWN"


def sh(args, cwd=None, timeout=60, env=None):
    """Run and return (rc, stdout, stderr). Never raises: a missing tool is a
    fact to report, not a traceback.

    `env` REPLACES the environment, so every caller that passes one passes a
    COPY of `os.environ` with its additions — `git` without PATH, HOME or the
    ssh-agent variables is a different program. The one caller that needs it is
    the checkpoint builder, which sets GIT_INDEX_FILE; there is no command-line
    flag for that and a plumbing sequence without it would write the real
    index."""
    try:
        p = subprocess.run(args, cwd=cwd, timeout=timeout, env=env,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    except FileNotFoundError:
        return 127, "", "%s: not installed" % args[0]
    except subprocess.TimeoutExpired:
        return 124, "", "%s: timed out after %ds" % (args[0], timeout)
    except OSError as exc:
        return 126, "", "%s: %s" % (args[0], exc)
    dec = lambda b: b.decode("utf-8", "replace")
    return p.returncode, dec(p.stdout), dec(p.stderr)


def _same_file(a, b):
    """True iff two DIFFERENT spellings name one file. `st_dev`/`st_ino`, so it
    is exact on a case-insensitive volume and on a case-sensitive one alike and
    asks nothing about the platform. False when a spelling does not exist, which
    is the honest answer: there is nothing there to open."""
    try:
        return a != b and os.path.samefile(a, b)
    except (OSError, ValueError):
        return False


def _walled(spelling):
    """True iff THIS ONE spelling of a path is behind a §2.2 wall — by the exact
    substring rule, or because a case variant of it names the very same file."""
    p = spelling.replace("\\", "/")
    probe = p if p.startswith("/") else "/" + p
    walls = NEVER_OPEN + NEVER_OPEN_SUBSTR
    if any(w in probe for w in walls):
        return True
    # CASE. `SHEETS/` and `sheets/` are ONE directory on a case-insensitive
    # volume (proved by inode on this machine) and TWO genuinely different
    # ones on a case-sensitive volume, which is what CI runs on. Folding the
    # comparison would refuse paths on Linux that are behind no wall at all
    # — and would still miss `dossier`, because `DOSSIER` is spelled
    # upper-case in the constant. So do not fold the wall: put the wall's OWN
    # spelling back into the path where a caseless match was found, and ask the
    # filesystem whether that names the same file. Exact on either kind of
    # volume, over-refuses on neither. The parent directory is asked too, so
    # a `pause` writing a file that does not exist YET into `SHEETS/` is
    # refused with the rest.
    fold = probe.casefold()
    for w in walls:
        folded, n = w.casefold(), len(w)
        # ASK THE WHOLE FOLDED PATH, THEN FIND THE SPELLING THAT ANSWERED. Two
        # traps live here and the first draft of this loop stepped in both.
        #   (1) It took the index from `probe.lower().find(...)` and spliced it
        #       back into `probe` — sound only while folding preserves length,
        #       and it does not: U+0130 folds to TWO characters, so one such
        #       character ahead of the wall word shifted every later index and
        #       built a path nobody meant to test. Never index one string with
        #       an offset found in another.
        #   (2) The second draft scanned positions in `probe` itself but still
        #       compared a slice of FIXED width `n` — and folding does not
        #       preserve width on the way IN either. `ß` folds to `ss`, so the
        #       six characters of `Doßier` fold to the seven of `dossier`; no
        #       7-wide slice ever matched them, and on 2026-09-10 `Doßier…` was
        #       opened, echoed and rewritten at exit 0 while `DOSSIER…` — THE
        #       SAME FILE, one inode — was refused. Never assume a fold is
        #       width-preserving in either direction.
        # So the wall is tested against the FOLDED path as a whole. That test is
        # exact and it is the necessary condition: `str.casefold` is
        # compositional over concatenation (unlike `str.lower`, whose final-sigma
        # rule is not — measured over U+0000..U+2FFFF on 3.14 and 3.12), so a
        # slice that folds to the wall implies the wall's fold is in `fold`. When
        # it is, walk the widths to recover WHICH spelling folded, because the
        # filesystem question below needs a real substring of `probe` to replace.
        # Folding never contracts, so `n` is the upper bound and this stays
        # finite. When it is not, there is nothing to recover and no width can
        # find one — which is also why the whole-path test goes first: it costs
        # one fold per path instead of `n` slice-folds per position.
        if folded not in fold:
            continue
        for i in range(len(probe)):
            for m in range(1, n + 1):
                if probe[i:i + m].casefold() != folded:
                    continue
                alt = probe[:i] + w + probe[i + m:]
                if (_same_file(probe, alt)
                        or _same_file(os.path.dirname(probe), os.path.dirname(alt))):
                    return True
    return False


def guard_path(rel):
    """Refuse to open anything behind a §2.2 wall. Called by every reader."""
    # AN ABSOLUTE PATH IS A PLACE ON DISK, SO RESOLVE IT. `abspath` normalises
    # `..` but follows no symbolic link, and on 2026-09-10 a link with an
    # innocent name in a plain directory carried a decoy out from behind
    # `sheets/` through this guard, exit 0. A RELATIVE path is deliberately NOT
    # resolved: the one caller that passes one hands `git show <ref>:<path>` a
    # pathspec naming a blob in a commit, not a file on this disk, and
    # `realpath` would bind that pathspec to the process's cwd.
    try:
        resolved = os.path.realpath(rel) if os.path.isabs(rel) else rel
    except (OSError, ValueError):
        # `realpath` reaches the filesystem, so unlike the string test it can
        # fail — an embedded null byte raises before any wall is compared. A path
        # this program cannot even resolve is not one it may open, and this guard
        # must be TOTAL: every caller below assumes it either returns or raises
        # this one error. Same refusal, same exit 2, never a traceback.
        raise RuntimeError("REFUSED: %s is behind a wall this program never opens (§2.2)" % rel)
    # BOTH SPELLINGS, AND REFUSE IF EITHER IS WALLED. Resolving alone is not a
    # strengthening: it closes a link INTO a wall and OPENS a wall reached
    # THROUGH a linked component — `<x>/wallsym/sheets/f.toml`, where the wall
    # component itself is a link, resolves to a name carrying no wall word, and
    # on 2026-09-10 that path was opened, believed, printed back and written
    # into where the string test alone had refused it. A union of the two rules
    # can only be at least as strict as each, which is the only shape a wall may
    # take: a place is behind a wall if EITHER the name you gave it or the name
    # it really has is behind one.
    if _walled(rel) or _walled(resolved):
        raise RuntimeError("REFUSED: %s is behind a wall this program never opens (§2.2)" % rel)
    return rel


class World(object):
    """Everything measurable about the machine, the repository and the harness.
    Each probe runs at most once; nothing is cached across processes."""

    def __init__(self, repo, work, state_path, harness=None):
        self.repo = repo
        self._work = work
        self.state_path = state_path
        self._harness = harness
        self._cache = {}

    @property
    def work(self):
        """Where the captures, briefs and door reports are. Ruling 3 of
        2026-09-05 moves all of it into the repository under evidence/, so that
        is preferred the moment it exists; the loose campaign directory is the
        fallback until the landing runs."""
        def go():
            if self._work:
                return self._work
            env = os.environ.get("LIBRATION_CAMPAIGN_DIR")
            if env:
                return os.path.abspath(os.path.expanduser(env))
            # the landed home first, then the staging tree beside the state file
            # so this works before the evidence landing runs
            for cand in (os.path.join(self.repo, "evidence"),
                         os.path.join(os.path.dirname(self.state_path), "evidence")):
                if os.path.isdir(cand):
                    return cand
            ptr = ((self.state["data"] or {}).get("pointers") or {}).get("campaign_dir")
            if ptr and os.path.isdir(ptr):
                return ptr
            # LAST RESORT: the landed home, named though it is not there. Never a
            # path on the maker's machine — that would make every message name a
            # directory the reader has never had.
            return os.path.join(self.repo, "evidence")
        return self._once("work", go)

    # -- memoisation --------------------------------------------------------
    def _once(self, key, fn):
        if key not in self._cache:
            self._cache[key] = fn()
        return self._cache[key]

    # -- the machine --------------------------------------------------------
    @property
    def repo_exists(self):
        return os.path.isdir(self.repo)

    @property
    def is_git_repo(self):
        return self._once("isgit", lambda: self.repo_exists
                          and sh(["git", "rev-parse", "--git-dir"], cwd=self.repo)[0] == 0)

    def git(self, *args):
        if not self.repo_exists:
            return 2, "", "the repository directory does not exist: %s" % self.repo
        return sh(["git"] + list(args), cwd=self.repo)

    # -- git ----------------------------------------------------------------
    @property
    def head(self):
        def go():
            rc, out, err = self.git("rev-parse", "HEAD")
            if rc:
                return {"short": UNKNOWN, "full": UNKNOWN, "why": err.strip() or "git rev-parse failed"}
            full = out.strip()
            return {"short": full[:7], "full": full, "why": None}
        return self._once("head", go)

    @property
    def branch(self):
        def go():
            rc, out, _ = self.git("branch", "--show-current")
            if rc:
                return UNKNOWN
            name = out.strip()
            if name:
                return name
            rc2, out2, _ = self.git("describe", "--all", "--exact-match", "HEAD")
            hint = (" at " + out2.strip()) if rc2 == 0 else ""
            return "DETACHED HEAD%s (no branch — a landing cannot run from here)" % hint
        return self._once("branch", go)

    @property
    def porcelain(self):
        def go():
            # --untracked-files=all, NOT the default. `git status --porcelain`
            # collapses a wholly-new directory into one `?? session/` row, so a
            # tree with four hundred new files reported "1 path" — a false count
            # from a program whose only job is honest measurement — and the one
            # path a pause is allowed to leave went unrecognised, because the row
            # said `session/` and not `session/HANDOFF_LOG.md`. Pausing twice in
            # a row was impossible for exactly that reason.
            rc, out, err = self.git("status", "--porcelain", "--untracked-files=all")
            if rc:
                return None, err.strip() or "git status failed"
            return [l for l in out.split("\n") if l.strip()], None
        return self._once("porcelain", go)

    @property
    def tree_clean(self):
        rows, err = self.porcelain
        if rows is None:
            return UNKNOWN
        return len(rows) == 0

    @property
    def upstream(self):
        def go():
            rc, out, _ = self.git("rev-parse", "--abbrev-ref", "@{upstream}")
            if rc:
                return None
            name = out.strip()
            rc2, out2, _ = self.git("rev-list", "--left-right", "--count", "HEAD...%s" % name)
            if rc2:
                return {"name": name, "ahead": UNKNOWN, "behind": UNKNOWN}
            parts = out2.split()
            return {"name": name, "ahead": parts[0], "behind": parts[1]}
        return self._once("upstream", go)

    # -- gh -----------------------------------------------------------------
    @property
    def gh(self):
        """{'ok': bool, 'prs': [..] or None, 'why': str}. `prs` is None whenever
        the answer is unknown. It is NEVER an empty list standing in for a
        missing tool — that mistake cost this campaign a landing."""
        def go():
            # ORDER MATTERS, and it is cheapest-and-most-certain first. The two
            # questions git alone can answer are asked BEFORE `gh` is touched at
            # all, so a run with no network and no authenticated `gh` — which is
            # what CI and the sharded oracle are — never shells out to it.
            if not self.repo_exists:
                return {"ok": False, "prs": None, "authed": None,
                        "why": "the repository directory is missing, so no pull request query "
                               "can be made"}
            rcr, outr, _ = self.git("remote")
            if rcr == 0 and not outr.strip():
                # DERIVED, not assumed: a pull request lives on a remote, and this
                # clone has none. That is a real zero, and it is not the same
                # answer as "the tool that would have told me is missing".
                return {"ok": True, "prs": [], "authed": None,
                        "why": "this clone has no git remote (`git remote` is empty), so no "
                               "pull request can exist against it"}
            if not shutil.which("gh"):
                return {"ok": False, "prs": None, "authed": False,
                        "why": "`gh` is not installed — the open-pull-request count is UNKNOWN, not zero"}
            rc, out, err = sh(["gh", "auth", "status"], timeout=45)
            if rc != 0:
                return {"ok": False, "prs": None, "authed": False,
                        "why": "`gh` is installed but not authenticated (`gh auth status` exit %d) "
                               "— the open-pull-request count is UNKNOWN, not zero" % rc}
            rc, out, err = sh(["gh", "pr", "list", "--state", "open", "--json", "number,title,headRefName"],
                              cwd=self.repo, timeout=60)
            if rc != 0:
                return {"ok": False, "prs": None, "authed": True,
                        "why": "`gh pr list` failed (exit %d): %s" % (rc, err.strip()[:200])}
            try:
                return {"ok": True, "prs": json.loads(out or "[]"), "authed": True, "why": None}
            except ValueError as exc:
                return {"ok": False, "prs": None, "authed": True,
                        "why": "`gh pr list` returned unreadable JSON: %s" % exc}
        return self._once("gh", go)

    # -- the covenant pins --------------------------------------------------
    @property
    def pins(self):
        def go():
            out = {}
            eng = os.path.join(self.repo, "3_Engineering.md")
            got = None
            if os.path.isfile(eng):
                with open(guard_path(eng), "r", encoding="utf-8", errors="replace") as fh:
                    for line in fh:
                        m = re.match(r'\s*CARD_SHA256\s*=\s*"([0-9a-f]{64})"', line)
                        if m:
                            got = m.group(1)
                            break
            # ABSENT IS NOT DRIFT. `DRIFT` says a pinned value MOVED; "the file
            # the pin lives in is not in this tree" is a different state, and on
            # a fresh clone missing its constitution that difference is the whole
            # diagnosis. Both stop you; they do not send you to the same place.
            out["card"] = {"want": CARD_SHA256, "got": got,
                           "ok": got == CARD_SHA256,
                           "why": None if got else (
                               "3_Engineering.md is not in this tree at all"
                               if not os.path.isfile(eng) else
                               "3_Engineering.md is here but carries no CARD_SHA256 = \"...\" line"),
                           "how": "the CARD_SHA256 = \"...\" assignment in 3_Engineering.md"}
            vis = os.path.join(self.repo, "1_Vision.md")
            digest = None
            if os.path.isfile(vis):
                h = hashlib.sha256()
                with open(guard_path(vis), "rb") as fh:
                    for chunk in iter(lambda: fh.read(1 << 20), b""):
                        h.update(chunk)
                digest = h.hexdigest()
            out["vision"] = {"want_prefix": VISION_SHA_PREFIX, "got": digest,
                             "ok": bool(digest) and digest.startswith(VISION_SHA_PREFIX),
                             "why": None if digest else "1_Vision.md is not in this tree at all",
                             "how": "sha256 of 1_Vision.md (shasum -a 256 1_Vision.md)"}
            return out
        return self._once("pins", go)

    # -- derived resources --------------------------------------------------
    @property
    def next_migration(self):
        """Derived, never stored: one past the highest 4-digit prefix under
        db/migrations/ at HEAD."""
        def go():
            rc, out, err = self.git("ls-tree", "-r", "--name-only", "HEAD", "db/migrations")
            if rc:
                return {"value": UNKNOWN, "how": "git ls-tree failed: %s" % (err.strip() or rc)}
            nums = [int(m.group(1)) for m in
                    (re.match(r"db/migrations/(\d{4})_", p) for p in out.split("\n")) if m]
            if not nums:
                return {"value": UNKNOWN, "how": "no db/migrations/NNNN_*.sql at HEAD"}
            return {"value": "%04d" % (max(nums) + 1),
                    "how": "one past max(NNNN) of db/migrations/NNNN_*.sql at HEAD (%d found)" % len(nums)}
        return self._once("nextmig", go)

    @property
    def next_worker_id(self):
        """Derived, never stored: one past the highest SPINE_TEST_WORKER written
        into any brief. UNKNOWN when the briefs cannot be read — a fallback
        constant printed as a fact is how two agents collide on one container."""
        def go():
            bdir = os.path.join(self.work, "briefs")
            if not os.path.isdir(bdir):
                return {"value": UNKNOWN,
                        "how": "no briefs directory at %s — the ledger cannot be re-derived "
                               "here; read %s/NEXT_FREE.md by hand" % (bdir, self.work)}
            seen = []
            for name in sorted(os.listdir(bdir)):
                fp = os.path.join(bdir, name)
                if not os.path.isfile(fp):
                    continue
                try:
                    with open(fp, "r", encoding="utf-8", errors="replace") as fh:
                        seen += [int(x) for x in re.findall(r"SPINE_TEST_WORKER[= ]*(\d{3})", fh.read())]
                except OSError:
                    continue
            if not seen:
                return {"value": UNKNOWN,
                        "how": "no SPINE_TEST_WORKER appears in any brief under %s" % bdir}
            return {"value": max(seen) + 1,
                    "how": "one past the highest SPINE_TEST_WORKER in any brief under %s "
                           "(%d occurrences, highest %d)" % (bdir, len(seen), max(seen))}
        return self._once("nextworker", go)

    @property
    def handoff_log(self):
        """The one dirty path a pause is allowed to leave. Also doors the log's
        append-only rule: a pause may add lines and may never remove one."""
        def go():
            full = os.path.join(self.repo, HANDOFF_LOG)
            exists = os.path.exists(full)
            rows, _ = self.porcelain
            mine = [r for r in (rows or []) if _porcelain_path(r) == HANDOFF_LOG]
            dirty = bool(mine)
            added = deleted = 0
            # The porcelain, already read, settles whether the log is dirty at
            # all; `git diff` only says HOW dirty. Asking it about a file the
            # tree says is untouched is a subprocess spawned to be told nothing.
            if dirty:
                rc, out, _ = self.git("diff", "--numstat", "--", HANDOFF_LOG)
                if rc == 0 and out.strip():
                    parts = out.split("\n")[0].split("\t")
                    if len(parts) >= 2:
                        added = int(parts[0]) if parts[0].isdigit() else 0
                        deleted = int(parts[1]) if parts[1].isdigit() else 0
            untracked = bool(mine) and mine[0][:2].strip() == "??"
            entries = None
            if untracked and exists:
                # git diff says nothing about a file it has never seen, so the
                # whole file is the addition.
                try:
                    with open(guard_path(full), "r", encoding="utf-8", errors="replace") as fh:
                        body = fh.read()
                    added = body.count("\n")
                    entries = sum(1 for l in body.split("\n") if l.startswith("## "))
                except OSError:
                    pass
            elif dirty and added:
                rc2, out2, _ = self.git("diff", "-U0", "--", HANDOFF_LOG)
                if rc2 == 0:
                    entries = sum(1 for l in out2.split("\n") if l.startswith("+## "))
            return {"exists": exists, "dirty": dirty, "added": added,
                    "deleted": deleted, "entries": entries}
        return self._once("hlog", go)

    # -- the state file -----------------------------------------------------
    @property
    def state(self):
        """{'data': dict|None, 'notes': [..], 'error': str|None}. A missing state
        file is a degradation with a named cure, never a traceback."""
        def go():
            if not os.path.isfile(self.state_path):
                return {"data": None, "notes": [], "path": self.state_path,
                        "unparseable": False,
                        "error": "no state file at %s — every fact this program derives is "
                                 "still printed; the ones only the state file can carry "
                                 "(the docket, the authority line, what waits on the founder, "
                                 "the declared in-flight state) are absent" % self.state_path}
            try:
                data, notes = read_toml(self.state_path)
            except (TomlError, OSError, UnicodeDecodeError) as exc:
                # DISTINCT FROM ABSENT, and the exit codes in this file's
                # docstring distinguish them: "the state file will not parse" is
                # named there as a BROKEN INSTRUMENT (2). Absent is a
                # degradation (1). `status` used to return 0 for both.
                return {"data": None, "notes": [], "path": self.state_path,
                        "unparseable": True,
                        "error": "the state file will not parse: %s" % exc}
            return {"data": data, "notes": notes, "path": self.state_path,
                    "unparseable": False, "error": None}
        return self._once("state", go)

    # -- the harness --------------------------------------------------------
    @property
    def adapter_roots(self):
        """The landed home first; then the pre-landing staging directory beside
        the state file, so this works before the evidence landing runs."""
        roots = []
        for r in (os.path.join(self.repo, "session", "harness"),
                  os.path.join(os.path.dirname(self.state_path), "harness")):
            if r not in roots:
                roots.append(r)
        return roots

    @property
    def adapters(self):
        """Every harness adapter on disk, by name. MEASURED, never stored."""
        def go():
            names = set()
            for root in self.adapter_roots:
                if os.path.isdir(root):
                    names |= set(f[:-3] for f in os.listdir(root) if f.endswith(".md"))
            return sorted(names)
        return self._once("adapters", go)

    @property
    def undetectable(self):
        """Adapters that exist but that NO rule in HARNESS_ENV can ever produce.
        DERIVED at run time as a set difference, never written down: an adapter
        added with no detection rule turns up here by itself, on the day it is
        added, instead of waiting for someone to remember to list it."""
        can = set(name for _, name in HARNESS_ENV) | set(HARNESS_FALLBACKS)
        return [n for n in self.adapters if n not in can]

    @property
    def harness(self):
        def go():
            if self._harness:
                return {"name": self._harness, "how": "named on the command line"}
            env = os.environ
            for var, name in HARNESS_ENV:
                if env.get(var):
                    return {"name": name, "how": "the environment sets %s" % var}
            if env.get("AI_AGENT"):
                return {"name": env["AI_AGENT"].split("_")[0] or "unknown",
                        "how": "the environment sets AI_AGENT=%s" % env["AI_AGENT"]}
            blind = self.undetectable
            gap = ("" if not blind else
                   "  THIS PROGRAM CANNOT DETECT %s FROM THE ENVIRONMENT — pass --harness "
                   "<name>; `doctor` says why for each." % " or ".join(blind))
            if env.get("TERM_PROGRAM"):
                return {"name": "bare-terminal",
                        "how": "no agent harness variable is set; TERM_PROGRAM=%s.%s"
                               % (env["TERM_PROGRAM"], gap)}
            return {"name": "generic",
                    "how": "no harness variable in the environment and no TERM_PROGRAM — "
                           "falling back to the generic adapter; pass --harness <name> if you "
                           "know better.%s" % gap}
        return self._once("harness", go)

    def harness_adapter(self, name):
        """The harness's own limits, read from session/harness/<name>.md. NOT
        hard-coded here: a fact about a tool belongs in a file a hand can amend
        the day the tool changes."""
        # Then the generic adapter, named as a substitute rather than passed off
        # as yours.
        roots = self.adapter_roots
        tried = []
        for want, substitute in ((name, False), ("generic", True)):
            for root in roots:
                cand = os.path.join(root, "%s.md" % want)
                tried.append(cand)
                if os.path.isfile(cand):
                    try:
                        with open(guard_path(cand), "r", encoding="utf-8", errors="replace") as fh:
                            body = fh.read().rstrip("\n")
                    except OSError as exc:
                        return {"path": cand, "text": None,
                                "why": "cannot read %s: %s" % (cand, exc)}
                    if substitute:
                        body = ("NOTE: there is no adapter for %r. What follows is the GENERIC "
                                "adapter at %s — read it as a substitute, not as a description "
                                "of your tool.\n\n" % (name, cand)) + body
                    return {"path": cand, "text": body, "why": None}
        path = tried[0]
        if True:
            return {"path": path, "text": None,
                    "why": "no adapter for %r at any of %s. This program will not guess what a "
                           "harness " % (name, ", ".join(tried)) + 
                           "can do. Write that file and have it answer four questions: is "
                           "there a blocking question tool; are there background jobs; is "
                           "there a scheduler; do sub-agents return raw reports or only "
                           "summaries."}


# ═════════════════════════════════════════════════════════════════════════════
# WHICH HARNESS THIS IS. Every rule here is a variable someone has SEEN a build
# set. There is deliberately no rule for a tool nobody here has run: a detection
# rule invented from a guess sends an operator to the wrong adapter and tells
# them it measured which tool they were in.
# ═════════════════════════════════════════════════════════════════════════════

HARNESS_ENV = (("CLAUDECODE", "claude-code"),
               ("CLAUDE_CODE_ENTRYPOINT", "claude-code"),
               ("CODEX_SANDBOX", "codex"),
               ("CODEX_HOME", "codex"),
               ("CURSOR_TRACE_ID", "cursor"),
               ("CURSOR_AGENT", "cursor"),
               ("WINDSURF_SESSION_ID", "windsurf"),
               ("AIDER_MODEL", "aider"))

# Names the fallback path can produce without any variable at all.
HARNESS_FALLBACKS = ("generic", "bare-terminal")

# Why a given adapter has no detection rule. An entry here is not an excuse, it
# is the evidence — or the named absence of it. `World.undetectable` DERIVES the
# list of undetected adapters; this only explains the ones somebody looked into.
UNDETECTABLE_WHY = {
    "devin": (
        "Devin Desktop is the current name of the editor released as Windsurf, and its adapter "
        "is session/harness/windsurf.md — session/harness/devin.md is a pointer at it. NO "
        "FIRST-PARTY EVIDENCE of what environment variable a Devin Desktop build sets was "
        "available when this was written, and Devin is not installed on the machine that wrote "
        "it, so THERE IS NO DETECTION RULE AND NONE WAS INVENTED. Pass --harness windsurf for "
        "the adapter, or --harness devin for the pointer at it. If you are in Devin and can "
        "read your own environment, `env | sort` and add the variable to HARNESS_ENV — one "
        "line, with the evidence in the commit message."),
}


# ═════════════════════════════════════════════════════════════════════════════
# IN FLIGHT — the reconciliation. The one line a resuming agent must not miss.
# ═════════════════════════════════════════════════════════════════════════════

# The two paths a pause is allowed to leave dirty. NEITHER MAY EVER COUNT AS
# EVIDENCE FOR THE DECLARATION IT CARRIES: `pause` writes both and commits
# neither, so editing the declaration dirties the very file a reconciliation
# would otherwise read as corroboration. That is a check keyed on a state it
# creates, and it decided this campaign's most important question by accident
# once. They are REPORTED, as declared and benign; they are never signals.
IN_FLIGHT_STATUSES = ("none", "landing", "arc", "door")


def _repo_rel(repo, path):
    """`path` as a repository-relative posix path, or None when it lies outside
    the repository (a --state override may point anywhere)."""
    if not repo or not path:
        return None
    try:
        rel = os.path.relpath(os.path.abspath(path), os.path.abspath(repo))
    except (ValueError, OSError):
        return None
    rel = rel.replace(os.sep, "/")
    return None if rel == ".." or rel.startswith("../") else rel


def _porcelain_path(row):
    return row[3:].strip().strip('"')


def declared_dirty_paths(w):
    """The paths a pause is ALLOWED to leave dirty: the append-only handoff log,
    and the state file `pause` writes the declaration into. Neither is ever
    evidence for the declaration (see IN_FLIGHT_STATUSES), and neither may block
    the next pause — `pause` used to refuse over a tree made dirty by nothing but
    the previous pause, so pausing twice in a row was impossible."""
    state_rel = _repo_rel(getattr(w, "repo", None), getattr(w, "state_path", None))
    return set([HANDOFF_LOG] + ([state_rel] if state_rel else []))


def in_flight(w):
    """Reconcile the DECLARED state (session/STATE.toml) against the MEASURED
    world. Returns a dict; `agree` is False when they disagree and None when the
    measurement is incomplete (which is not agreement).

    TWO SEPARATIONS THIS FUNCTION EXISTS TO MAKE. It made neither once, and each
    omission broke a law this campaign wrote in its own blood:

      * A DECLARATION MAY NOT CORROBORATE ITSELF. See IN_FLIGHT_STATUSES above.
        A hand-written false in-flight claim used to confirm itself with the dirt
        that writing it made.
      * BEING ON A BRANCH IS NOT A LANDING IN FLIGHT. A landing runs from a
        branch — and so does everything else. A check keyed on a state that
        cannot tell the cases apart decides the question by accident. So every
        measured fact here is either CORROBORATING — an open pull request, a real
        dirty path, a line removed from an append-only log — or AMBIENT. Ambient
        facts are printed and can NEVER on their own turn a declaration into
        AGREE. The asymmetry is deliberate and it runs to the restrictive side:
        against a declaration of "none", an ambient fact is still something the
        declaration does not explain, and it disagrees.
    """
    st = w.state["data"] or {}
    decl = st.get("in_flight") or {}
    declared = decl.get("status") if isinstance(decl, dict) else None

    rows, perr = w.porcelain
    gh = w.gh
    branch = w.branch

    # OBSERVATIONS are measured facts that are not signals: the tree WAS read
    # and was clean, `gh` WAS asked and said none, the branch WAS read and is
    # main. They exist so the rendered `measured` row can print what was
    # actually observed and NOTHING when nothing was. That row used to carry a
    # three-fact default string, and a row labelled `measured` that can carry a
    # default is mislabelled: the label is the claim.
    corroborating, ambient, unknowns, declared_benign, observations = [], [], [], [], []
    hlog = w.handoff_log
    state_rel = _repo_rel(getattr(w, "repo", None), getattr(w, "state_path", None))
    declared_paths = declared_dirty_paths(w)
    if rows is None:
        unknowns.append("the working tree could not be read (%s)" % perr)
    else:
        real = [r for r in rows if _porcelain_path(r) not in declared_paths]
        if hlog["dirty"]:
            declared_benign.append(
                "%s is modified (+%d lines%s): a pause was recorded and rides the next landing. "
                "A pause is deliberately cheap — it does not spend a ten-minute gate — so this "
                "is a DECLARED dirty path, not unexplained drift."
                % (HANDOFF_LOG, hlog["added"],
                   ", %d entr%s" % (hlog["entries"], "y" if hlog["entries"] == 1 else "ies")
                   if hlog["entries"] else ""))
            if hlog["deleted"]:
                corroborating.append(
                    "%s has %d DELETED line%s — it is append-only and something "
                    "removed from it. That is a finding."
                    % (HANDOFF_LOG, hlog["deleted"], "" if hlog["deleted"] == 1 else "s"))
        if state_rel and any(_porcelain_path(r) == state_rel for r in rows):
            declared_benign.append(
                "%s is modified: `pause` writes the declaration there and does not commit. "
                "IT IS NOT COUNTED AS EVIDENCE FOR THE DECLARATION IT CARRIES — a file that "
                "gets dirty because you edited the claim cannot be the thing that confirms "
                "the claim." % state_rel)
        if real:
            corroborating.append(
                "the tree is dirty: %d path%s (%s excluded — %s declared)"
                % (len(real), "" if len(real) == 1 else "s",
                   " and ".join(sorted(declared_paths)),
                   "they are" if len(declared_paths) > 1 else "it is"))
        else:
            observations.append(
                "the tree is clean%s (git status --porcelain --untracked-files=all)"
                % (" apart from the declared paths above" if declared_benign else ""))
    if gh["prs"] is None:
        unknowns.append(gh["why"])
    elif gh["prs"]:
        corroborating.append("%d pull request%s open (%s)"
                             % (len(gh["prs"]), "" if len(gh["prs"]) == 1 else "s",
                                ", ".join("#%s" % p.get("number") for p in gh["prs"])))
    else:
        observations.append("no pull request is open — %s"
                            % (gh["why"] or "`gh pr list --state open` returned an empty list"))
    if branch == UNKNOWN:
        unknowns.append("the branch could not be read")
    elif branch == "main":
        observations.append("HEAD is on main (git branch --show-current)")
    else:
        ambient.append("HEAD is not on main: %s — AMBIENT: a landing runs from a branch, but "
                       "so does every other kind of work, so this alone evidences nothing"
                       % branch)

    signals = corroborating + ambient
    measured_rows = signals + observations
    if corroborating:
        measured = "in flight"
    elif unknowns:
        measured = "incomplete"
    elif ambient:
        measured = "nothing that evidences a half-made landing"
    else:
        measured = "nothing measurable"

    if declared is None:
        verdict = "NO DECLARATION"
        agree = None
        note = ("the state file declares nothing, so there is nothing to reconcile against. "
                "The measured world is: %s"
                % ("; ".join(measured_rows) if measured_rows else "NOTHING — see UNKNOWN"))
    elif declared == "none" and signals:
        verdict = "DISAGREE"
        agree = False
        note = ("the state file declares in_flight.status = \"none\" but the world says: %s. "
                "BELIEVE THE WORLD. Something was left mid-flight, or the state file was not "
                "updated when it landed." % "; ".join(signals))
    elif declared != "none" and not corroborating and not unknowns:
        verdict = "DISAGREE"
        agree = False
        note = ("STALE DECLARATION. The state file declares in_flight.status = %r (%s) and "
                "NOTHING MEASURED CORROBORATES IT: no pull request is open and no path is "
                "dirty but the ones a pause is allowed to leave.%s BELIEVE THE WORLD. Either "
                "it landed and the state file was not updated, or the work was lost, or the "
                "declaration was written by a hand and never true."
                % (declared, decl.get("description") or "no description",
                   (" The one thing measured — %s — is ambient and corroborates nothing."
                    % "; ".join(ambient)) if ambient else ""))
    elif unknowns:
        verdict = "INCOMPLETE"
        agree = None
        note = ("the reconciliation is incomplete and an incomplete reconciliation is NOT an "
                "agreement: %s" % "; ".join(unknowns))
    else:
        verdict = "AGREE"
        agree = True
        note = ("declared %r, and the world %s: %s"
                % (declared, "corroborates it" if corroborating else "agrees",
                   "; ".join(corroborating or observations) or "NOTHING — see UNKNOWN"))

    return {"declared": declared, "declared_benign": declared_benign,
            "description": decl.get("description") if isinstance(decl, dict) else None,
            "pr": decl.get("pr") if isinstance(decl, dict) else None,
            "branch": decl.get("branch") if isinstance(decl, dict) else None,
            "measured": measured, "signals": signals, "observations": observations,
            "measured_rows": measured_rows,
            "corroborating": corroborating, "ambient": ambient,
            "unknowns": unknowns,
            "verdict": verdict, "agree": agree, "note": note}


def next_docket(w):
    """The next item = the FIRST item in the state file's order whose status is
    not 'done'. That definition is printed with the answer."""
    st = w.state["data"] or {}
    items = st.get("docket") or []
    if not isinstance(items, list):
        return None, items
    for it in items:
        if isinstance(it, dict) and it.get("status") != "done":
            return it, items
    return None, items


# ═════════════════════════════════════════════════════════════════════════════
# COUNTS — read at a commit, each carrying the command that produced it.
# ═════════════════════════════════════════════════════════════════════════════

def counts_at(w, ref="HEAD"):
    """MEASUREMENT, never assertion. Returns (rows, error); each row is
    (label, value, the command that produced it). NOTHING HERE IS COMPARED TO
    ANYTHING. No document carries a count any more — that is the whole cure: an
    instrument that asserts a hand-written number goes red in the very commit
    that changes the number, and that cost this campaign two pull requests on
    2026-09-05. So there is no claim, no pin, and nothing that can go stale.
    Read through git plumbing at `ref`, so the numbers describe the committed
    tree rather than whatever is loose on disk."""
    rc, out, err = w.git("rev-parse", "--verify", "%s^{commit}" % ref)
    if rc:
        return [], ("%s does not resolve to a commit in this clone (%s)"
                    % (ref, err.strip() or "git rev-parse failed"))
    pin = out.strip()[:7]

    def show(path):
        # `git ls-tree -r` below lists every path at this commit, so a path that
        # is not in it cannot be shown: skip the subprocess rather than spawning
        # git to be told what has already been read. Same answer, same wording,
        # ten fewer processes on a tree that carries none of these files.
        if tracked is not None and path not in have:
            return None
        rc, out, err = w.git("show", "%s:%s" % (ref, guard_path(path)))
        return out if rc == 0 else None

    def tree(path=None, recurse=False):
        if (path is not None and tracked is not None
                and not any(p == path or p.startswith(path + "/") for p in have)):
            return None
        args = ["ls-tree"]
        if recurse:
            args.append("-r")
        args += ["--name-only", ref if path is None else "%s:%s" % (ref, path)]
        rc, out, err = w.git(*args)
        return [l for l in out.split("\n") if l] if rc == 0 else None

    rows = []

    def row(label, value, how):
        rows.append((label, value, how))

    tracked = tree(recurse=True)
    have = set(tracked or [])
    row("tracked files", len(tracked) if tracked is not None else UNKNOWN,
        "git ls-tree -r --name-only %s" % pin)
    row("migrations", sum(1 for p in (tracked or []) if p.startswith("db/migrations/") and p.endswith(".sql"))
        if tracked is not None else UNKNOWN,
        "paths matching db/migrations/*.sql at %s" % pin)

    fixplan = show("fix_plan.md")
    if fixplan is None:
        row("banners under ## Now", UNKNOWN, "fix_plan.md is not at %s" % pin)
        row("banners in the whole file", UNKNOWN, "fix_plan.md is not at %s" % pin)
        row("fix_plan.md lines", UNKNOWN, "fix_plan.md is not at %s" % pin)
    else:
        lines = fixplan.split("\n")
        anchor = next((i for i, l in enumerate(lines) if l.startswith("## Now (top unchecked")), None)
        if anchor is None:
            row("banners under ## Now", UNKNOWN, "no '## Now (top unchecked' heading at %s" % pin)
        else:
            nxt = next((i for i in range(anchor + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
            row("banners under ## Now",
                sum(1 for l in lines[anchor:nxt] if l.startswith("> **⟢")),
                "lines beginning '> **⟢' between the '## Now' anchor and the next '## ' "
                "heading, at %s" % pin)
        row("banners in the whole file",
            sum(1 for l in lines if l.startswith("> **⟢")),
            "every line beginning '> **⟢' in fix_plan.md at %s" % pin)
        row("fix_plan.md lines", len(lines) - 1, "newline count of fix_plan.md at %s" % pin)

    recs = tree("evals/records")
    row("evals/records entries", len(recs) if recs is not None else UNKNOWN,
        "top-level entries of %s:evals/records — files and directories both, not recursive" % pin)
    sheets = tree("sheets")
    row("sheets/ files", len(sheets) if sheets is not None else UNKNOWN,
        "git ls-tree %s:sheets — NAMES ONLY; this program never opens one (§2.2)" % pin)

    boot = show("crucible/boot.sh")
    row("boot.sh lines", boot.count("\n") if boot is not None else UNKNOWN,
        "newline count of crucible/boot.sh at %s" % pin)

    witness = show("packages/spine/tests/test_crucible_boot.py")
    row("freeze witness cases", witness.count("\n    def test_") if witness is not None else UNKNOWN,
        "occurrences of '    def test_' in packages/spine/tests/test_crucible_boot.py at %s" % pin)

    corpus = show("packages/spine/tests/test_corpus.py")
    m = re.search(r"CASES_ON_DISK\s*=\s*(\d+)", corpus) if corpus else None
    row("CASES_ON_DISK", int(m.group(1)) if m else UNKNOWN,
        "the CASES_ON_DISK literal in packages/spine/tests/test_corpus.py at %s" % pin)

    wcdir = "exchange/worst-case-cases-2026-09-03"
    names = tree(wcdir)
    if names is None:
        row("worst-case cases", UNKNOWN, "%s:%s is not there" % (pin, wcdir))
    else:
        total, files = 0, 0
        for f in names:
            if f.startswith("wc_") and f.endswith(".json"):
                blob = show("%s/%s" % (wcdir, f))
                if blob is None:
                    continue
                try:
                    d = json.loads(blob)
                except ValueError:
                    continue
                total += len(d if isinstance(d, list) else d.get("cases", []))
                files += 1
        row("worst-case cases", total,
            "case objects summed across the %d wc_*.json under %s at %s" % (files, wcdir, pin))

    api = show("packages/spine/api/console_api.py")
    row("acknowledge route spells assignment_id",
        api.count('@router.post("/assignments/{assignment_id}/acknowledge")') if api is not None else UNKNOWN,
        "occurrences of the literal decorator §3.11 cites, at %s" % pin)

    return rows, None


def captures(w):
    """The six recorded kills, by name. Deliberately NOT a total: the working
    directory gains a capture every landing, and an instrument that reds because
    the campaign made progress teaches its reader to ignore it."""
    capdir = os.path.join(w.work, "captures")
    if not os.path.isdir(capdir):
        return [], [], None
    held, noverdict = [], set()
    for f in sorted(os.listdir(capdir)):
        if not f.startswith("land-capture-") or "TRUNCATED" in f:
            continue
        held.append(f)
        try:
            with open(os.path.join(capdir, f), "r", encoding="utf-8", errors="replace") as fh:
                if "RESULT:" not in fh.read():
                    noverdict.add(f)
        except OSError:
            continue
    rows = [(f in noverdict, "KILL", "%s is present and has no RESULT: line" % f)
            for f in KNOWN_KILLS]
    warns = ["%s has no RESULT: line and is not one of the six recorded kills. A capture with "
             "no verdict is a kill ONLY IF no pull request of that landing exists — check the "
             "PR before you count it as a seventh." % f
             for f in sorted(noverdict - set(KNOWN_KILLS))]
    info = ("%d gate captures held under %s, %d without a verdict (the six kills plus any run "
            "still in flight); TRUNCATED snapshots excluded by name"
            % (len(held), capdir, len(noverdict)))
    return rows, warns, info


# ═════════════════════════════════════════════════════════════════════════════
# SUBCOMMANDS
# ═════════════════════════════════════════════════════════════════════════════

def pin_verdict(p):
    """OK / DRIFT / ABSENT for one pin row. ABSENT means the file the pin lives
    in is not in this tree; DRIFT means it is here and the value moved."""
    if p["ok"]:
        return "OK"
    return "DRIFT" if p["got"] else "ABSENT"


def _pr_line(gh):
    if gh["prs"] is None:
        return "UNKNOWN — %s" % gh["why"]
    if not gh["prs"]:
        return "0 (%s)" % (gh["why"] or
                           "gh authenticated, `gh pr list --state open` returned an empty list")
    return "%d — %s" % (len(gh["prs"]),
                        ", ".join("#%s %s" % (p.get("number"), p.get("title", "")[:60])
                                  for p in gh["prs"]))


def _tree_line(w):
    rows, err = w.porcelain
    if rows is None:
        return "UNKNOWN — %s" % err, []
    if not rows:
        return "clean", []
    return "%d path%s" % (len(rows), "" if len(rows) == 1 else "s"), rows


def status_rc(w):
    """The exit code `status` (and therefore `resume`) returns, held to this
    file's own documented contract: 2 when the state file WILL NOT PARSE — the
    docstring names that case verbatim as a broken instrument — 1 when it is
    absent, which leaves the docket, the authority line and the declared
    in-flight state unanswerable, 0 otherwise. It used to return 0 over a
    destroyed state file, printing a RESUMED block with the three things a
    resuming hand most needs silently missing."""
    st = w.state
    if not w.repo_exists:
        return 2
    if st["unparseable"]:
        return 2
    if st["error"]:
        return 1
    return 0


def cmd_status(w, args):
    st = w.state
    data = st["data"] or {}
    camp = data.get("campaign") or {}
    auth = data.get("authority") or {}
    flight = in_flight(w)
    nxt, items = next_docket(w)
    tree_desc, tree_rows = _tree_line(w)
    gh = w.gh
    pins = w.pins
    fo = data.get("founder_open") or []
    count_rows, counts_err = counts_at(w) if w.repo_exists else ([], None)
    # READ-ONLY, AND IT REACHES THE NETWORK — the same shape as the open-pull-
    # request row above it, which has always done so. It fetches into
    # remote-tracking refs, touches no file in the working tree, and applies
    # nothing. `resume` renders this through `cmd_status`, from ONE call site:
    # the write that `resume` lost under --json was reachable from one branch of
    # two, and a second renderer of this block is that defect's shape.
    cp_lines, cp_payload = checkpoint_view(w) if w.repo_exists else ([], None)

    if args.json:
        print(json.dumps({
            "repo": w.repo, "repo_exists": w.repo_exists, "is_git_repo": w.is_git_repo,
            "head": w.head, "branch": w.branch,
            "tree": {"clean": w.tree_clean, "porcelain": tree_rows},
            "open_prs": {"known": gh["prs"] is not None, "prs": gh["prs"], "why": gh["why"]},
            "pins": pins, "in_flight": flight,
            "next_docket": nxt, "docket_len": len(items) if isinstance(items, list) else None,
            "founder_open": fo, "authority": auth, "campaign": camp,
            "state": {"path": st["path"], "error": st["error"], "notes": st["notes"]},
            "resources_derived": {"next_migration": w.next_migration,
                                  "next_worker_id": w.next_worker_id},
            "measured": {"at": "HEAD", "error": counts_err,
                         "counts": [{"label": l, "value": v, "how": h}
                                    for l, v, h in count_rows]},
            "checkpoints": cp_payload,
        }, indent=2, default=str))
        return status_rc(w)

    out = []
    out.append("RESUMED — every line below was measured just now, not remembered.")
    out.append("")
    out.append("  repo     %s%s" % (w.repo, "" if w.repo_exists else "   *** DOES NOT EXIST ***"))
    if not w.repo_exists:
        out.append("")
        out.append("  Nothing below can be measured without it. Point this program at the")
        out.append("  repository with --repo /path, or clone it, and run again.")
        print("\n".join(out))
        return 2
    out.append("  commit   %s  (%s)" % (w.head["short"], w.head["full"]))
    out.append("  branch   %s" % w.branch)
    out.append("  tree     %s" % tree_desc)
    for r in tree_rows[:20]:
        out.append("             %s" % r)
    if len(tree_rows) > 20:
        out.append("             ... and %d more (git status --porcelain)" % (len(tree_rows) - 20))
    up = w.upstream
    if up:
        out.append("  upstream %s — %s ahead, %s behind" % (up["name"], up["ahead"], up["behind"]))
    out.append("  open PRs %s" % _pr_line(gh))
    out.append("")
    out.append("  PINS — pasted, not asserted")
    c = pins["card"]
    out.append("    %-6s  CARD_SHA256 = %s" % (pin_verdict(c), c["got"] or c["why"]))
    out.append("            want %s   (%s)" % (c["want"], c["how"]))
    v = pins["vision"]
    out.append("    %-6s  1_Vision.md sha256 = %s" % (pin_verdict(v), v["got"] or v["why"]))
    out.append("            want prefix %s   (%s)" % (v["want_prefix"], v["how"]))
    out.append("")
    bar = "=" * 74
    out.append("  " + bar)
    out.append("  IN FLIGHT: %s" % flight["verdict"])
    if flight["declared"] is not None:
        out.append("    declared  status=%r%s%s%s" % (
            flight["declared"],
            ("  pr=#%s" % flight["pr"]) if flight["pr"] else "",
            ("  branch=%s" % flight["branch"]) if flight["branch"] else "",
            ("\n              %s" % flight["description"]) if flight["description"] else ""))
    # THE LINE THAT FAILED IN THE REASSURING DIRECTION. With `git` off the PATH
    # nothing here can be measured, and this used to print a three-fact string —
    # clean tree, no open PR, on main — that nobody had measured, directly under
    # a banner reading "every line below was measured just now, not remembered".
    # The JSON was honest the whole time; only the human renderer lied, and it
    # lied in the only direction that matters.
    #
    # THE CURE IS NOT A GUARD ON THE DEFAULT, IT IS THE REMOVAL OF THE DEFAULT.
    # A row labelled `measured` that can carry a default is mislabelled, because
    # THE LABEL IS THE CLAIM. Every line below is an observation this run made,
    # each naming the command that made it, and when there is no observation the
    # row says so and points at the UNKNOWN rows.
    if flight["measured_rows"]:
        m_lines = []
        for s in flight["measured_rows"]:
            m_lines += _wrap(s, 64)
    else:
        m_lines = _wrap("NOTHING — the measurement did not come back. See UNKNOWN below. "
                        "This is not a clean answer; it is no answer, and it must never be "
                        "read as one.", 64)
    for i, line in enumerate(m_lines):
        out.append("    %s %s" % ("measured " if i == 0 else " " * 9, line))
    for b in flight["declared_benign"]:
        for i, line in enumerate(_wrap(b, 66)):
            out.append("    %s %s" % ("DECLARED " if i == 0 else "          ", line))
    for u in flight["unknowns"]:
        out.append("    UNKNOWN   %s" % u)
    for line in _wrap(flight["note"], 70):
        out.append("    %s" % line)
    out.append("  " + bar)
    out.append("")
    if cp_lines:
        out.append("  " + bar)
        for line in cp_lines:
            out.append("  %s" % line if line else "")
        out.append("  " + bar)
        out.append("")
    if st["error"]:
        out.append("  STATE FILE — %s"
                   % ("BROKEN INSTRUMENT (this command exits 2)" if st["unparseable"]
                      else "DEGRADED (this command exits 1)"))
        for line in _wrap(st["error"], 70):
            out.append("    %s" % line)
        out.append("")
    for note in st["notes"]:
        out.append("  state note: %s" % note)
    if nxt:
        out.append("  NEXT      %s · %s" % (nxt.get("id", "?"), nxt.get("title", "(untitled)")))
        out.append("            status %s%s" % (nxt.get("status", "?"),
                                                ("  waits on: " + nxt["waits_on"]) if nxt.get("waits_on") else ""))
        if nxt.get("ruling"):
            out.append("            %s" % nxt["ruling"])
        out.append("            (definition: the first item in the state file's own order whose")
        out.append("             status is not \"done\"; %d items in the docket)" % len(items))
    elif isinstance(items, list) and items:
        out.append("  NEXT      nothing — every one of the %d docket items reads \"done\"" % len(items))
    else:
        out.append("  NEXT      UNKNOWN — no docket in the state file")
    out.append("")
    if fo:
        out.append("  WAITS ON THE FOUNDER — %d open" % len(fo))
        for f in fo:
            out.append("    %s  %s" % (f.get("id", "?"), f.get("what", "")))
            if f.get("where"):
                out.append("        %s" % f["where"])
    elif st["error"]:
        out.append("  WAITS ON THE FOUNDER  UNKNOWN — no state file to read it from, and this "
                   "cannot be derived")
    elif "founder_open" in (st["data"] or {}):
        out.append("  WAITS ON THE FOUNDER  none — the state file declares an empty list")
    else:
        out.append("  WAITS ON THE FOUNDER  UNKNOWN — the state file carries no [[founder_open]] "
                   "block at all, which is not the same as nothing being open")
    out.append("")
    out += _role_lines(auth)
    out.append("")
    out.append("  DERIVED   next migration %s" % w.next_migration["value"])
    out.append("              %s" % w.next_migration["how"])
    out.append("            next worker id %s" % w.next_worker_id["value"])
    out.append("              %s" % w.next_worker_id["how"])
    res = data.get("resources") or {}
    for key, got in (("next_migration", w.next_migration["value"]),
                     ("next_worker_id", w.next_worker_id["value"])):
        if key in res and str(res[key]) != str(got):
            out.append("    DRIFT   the state file stores %s = %r; the world says %r. The world"
                       % (key, res[key], got))
            out.append("            is right — a stored copy of a derivable number is a stale copy.")
    out.append("")
    out.append("  MEASURED at HEAD %s — read through git plumbing, so these describe the"
               % w.head["short"])
    out.append("  COMMITTED tree. Each number carries the command that produced it. NONE of")
    out.append("  them is asserted anywhere: no document carries a count, so none can go stale.")
    if counts_err:
        for line in _wrap(counts_err, 70):
            out.append("    UNAVAILABLE  %s" % line)
    for label, value, how in count_rows:
        # the definition is NOT wrapped: _wrap splits on whitespace and would
        # eat the run of spaces inside a literal like '    def test_'.
        out.append("    %-40s %s" % (label, value))
        out.append("      %s" % how)
    out.append("")
    out.append("  " + " · ".join(["One land at a time", "Maker != checker", "Nothing checks itself"]))
    print("\n".join(out))
    return status_rc(w)


# The role line is READ, never hard-coded. Founder ruling 5 of 2026-09-05: the
# accountable-hand role keys on his live command, not on the tool's lineage — so
# this program never decides the role from the harness it detects. It prints the
# authority block, whatever keys that block carries, and when there is no block
# it prints the default D-074 closes with.
#
# That ruling was amended 2026-09-08 (exchange/RULINGS_2026-09-08.md ruling 4):
# a delegated, scheduled or unattended session is the accountable hand only when
# its landing carries the approving review of the door identity libration-door.
# NOTHING BELOW CHANGES FOR IT. The amendment lives in the state file's text, and
# this program prints that text; a role decided here rather than read would have
# had to be edited for the amendment, which is the reason it is not decided here.
_ROLE_KEYS = [
    ("rule", "role"),
    ("accountable_hand", "accountable hand"),
    ("accountable_hand_condition", "accountable hand when"),
    ("accountable_hand_may", "and may"),
    ("report_only", "report-only"),
    ("report_only_who", "report-only"),
    ("report_only_may", "and may"),
    ("settled_case_ruling", "settled"),
    ("settled_case_harness", "settled for"),
    ("settled_case_generalises", "generalises"),
    ("every_other_harness", "every other harness"),
    ("in_doubt", "in doubt"),
    ("ruling", "ruling"),
    ("rule_source", "source"),
    ("charter_travels_in", "the charter travels in"),
]


def _role_lines(auth):
    if not auth:
        return ["  ROLE      UNKNOWN — the state file's [authority] block is the only place this",
                "            is written and it is absent. Until you have read it you are",
                "            REPORT-ONLY (CLAUDE.md D-074: \"When in doubt, you are report-only",
                "            — stop and ask.\")"]
    out, first = [], True
    for key, label in _ROLE_KEYS:
        if key not in auth:
            continue
        val = auth[key]
        val = ("yes" if val else "no") if isinstance(val, bool) else str(val)
        for i, line in enumerate(_wrap("%s: %s" % (label, val), 62)):
            head = "  ROLE      " if first else "            "
            out.append(head + line if i == 0 else "              " + line)
            first = False
    unknown = [k for k in auth if k not in dict(_ROLE_KEYS)]
    if unknown:
        out.append("            (also, unread by this program: %s)" % ", ".join(sorted(unknown)))
    return out


def _wrap(text, width):
    words, line, out = text.split(), "", []
    for word in words:
        if line and len(line) + 1 + len(word) > width:
            out.append(line)
            line = word
        else:
            line = (line + " " + word) if line else word
    if line:
        out.append(line)
    return out or [""]


def verify_rows(w):
    """Every INVARIANT row, and nothing about how it is printed. Split out of
    cmd_verify so `--selftest` can run THIS FUNCTION against a repository built
    to be false — THE SAME CODE that produced the real rows, not a paraphrase of
    it. A self-test that re-implements the predicate it is testing proves only
    that the copy agrees with itself; the four mutations that survived this
    file's own suite were all mutations of the rows built below, and a self-test
    reading its own second copy of them would have survived every one.

    Returns (rows, warns, notes, broken)."""
    rows = []   # (ok, kind, detail)
    warns, notes = [], []
    broken = None

    if not w.repo_exists:
        broken = "the repository directory does not exist: %s" % w.repo
    elif not w.is_git_repo:
        broken = "%s is not a git repository, so nothing can be read at a commit" % w.repo

    if broken is None:
        for p in SEALED:
            rows.append((os.path.exists(os.path.join(w.repo, p)), "SEALED",
                         "%s exists (read-only, founder's hand only)" % p))
        for p in PHANTOMS:
            rows.append((not os.path.exists(os.path.join(w.repo, p)), "ABSENT",
                         "%s stays absent (a phantom protected path protects nothing)" % p))
        pins = w.pins
        for key, label, want in (("card", "CARD_SHA256", CARD_SHA256),
                                 ("vision", "1_Vision.md sha256", "prefix " + VISION_SHA_PREFIX)):
            p = pins[key]
            rows.append((p["ok"], "PIN",
                         "%s = %s (want %s) — %s%s"
                         % (label, p["got"] or "ABSENT", want, p["how"],
                            "" if p["got"] else "; " + p["why"])))

        # ---- the state file ------------------------------------------------
        st = w.state
        if st["error"]:
            warns.append("STATE: %s" % st["error"])
        else:
            data = st["data"]
            schema = data.get("schema")
            rows.append((schema in SCHEMA_KNOWN, "STATE",
                         "schema = %r is a version this program knows %s" % (schema, list(SCHEMA_KNOWN))))
            rows.append((not any("DISAGREEMENT" in n for n in st["notes"]), "STATE",
                         "both TOML readers agree on %s%s"
                         % (st["path"], "" if not st["notes"] else " — " + "; ".join(st["notes"]))))
            named = []
            camp = data.get("campaign") or {}
            if camp.get("repo"):
                # NOT A PATH-EXISTS ROW. `campaign.repo` is an absolute path to
                # ONE machine, and this row used to assert it exists — so on a
                # fresh clone on another laptop, which is the entire point of
                # this architecture, the first command a resuming mind runs went
                # red for a reason that had nothing to do with the repository's
                # health. The right question is not "does that path exist" but
                # "does it name the repository being verified".
                want = camp["repo"]
                try:
                    same = os.path.realpath(want) == os.path.realpath(w.repo)
                except OSError:
                    same = False
                if same:
                    rows.append((True, "STATE",
                                 "campaign.repo names the repository being verified (%s)" % want))
                elif os.path.isdir(want):
                    rows.append((False, "STATE",
                                 "campaign.repo names %s, which EXISTS on this machine and is "
                                 "NOT the repository being verified (%s). Two clones, and the "
                                 "state file points at the other one — every fact below was "
                                 "read from the second." % (want, w.repo)))
                else:
                    warns.append(
                        "campaign.repo names %s, which is not on this machine. That is EXPECTED "
                        "anywhere but the machine the state file was written on: it is a "
                        "machine-local pointer, not an invariant of the tree, so it is a note "
                        "and not a check. Everything checked here was read from %s."
                        % (want, w.repo))
            for key, val in sorted((data.get("pointers") or {}).items()):
                for j, one in enumerate(val if isinstance(val, list) else [val]):
                    if isinstance(one, str) and one:
                        named.append(("pointers.%s%s" % (key, "[%d]" % j if isinstance(val, list) else ""),
                                      one, os.path.isabs(one)))
            for i, item in enumerate(data.get("docket") or []):
                if not isinstance(item, dict):
                    continue
                for k in ("path", "brief", "door"):
                    if item.get(k):
                        named.append(("docket[%d].%s" % (i, k), item[k], False))
                for j, one in enumerate(item.get("pointers") or []):
                    if isinstance(one, str):
                        named.append(("docket[%s].pointers[%d]" % (item.get("id", i), j), one,
                                      os.path.isabs(one)))
            for f in (data.get("founder_open") or []):
                if isinstance(f, dict) and f.get("where") and "/" in str(f.get("where")):
                    named.append(("founder_open.where", str(f["where"]).split("#")[0].split(" ")[0], False))
            led = (data.get("resources") or {}).get("worker_id_ledger")
            if isinstance(led, str) and led:
                named.append(("resources.worker_id_ledger", led, os.path.isabs(led)))
            for label, p, absolute in named:
                full = p if os.path.isabs(p) else os.path.join(w.repo, p)
                rows.append((os.path.exists(full), "STATE",
                             "%s names %s — the path must exist" % (label, p)))
            decl_status = (data.get("in_flight") or {}).get("status")
            if decl_status is not None:
                rows.append((decl_status in IN_FLIGHT_STATUSES, "STATE",
                             "in_flight.status = %r is one of the literals this program knows "
                             "%s — a status it cannot read is a declaration it cannot "
                             "reconcile" % (decl_status, list(IN_FLIGHT_STATUSES))))
            fl = in_flight(w)
            rows.append((fl["agree"] is not False, "STATE",
                         "declared in-flight state matches the measured world — %s: %s"
                         % (fl["verdict"], fl["note"])))
            if fl["agree"] is None:
                warns.append("IN FLIGHT: %s" % fl["note"])

        # ---- the CLAUDE.md / AGENTS.md mirror (ruling 4 of 2026-09-05) -----
        texts, missing = {}, []
        for name in ("CLAUDE.md", "AGENTS.md"):
            fp = os.path.join(w.repo, name)
            if not os.path.isfile(fp):
                missing.append(name)
                continue
            with open(guard_path(fp), "r", encoding="utf-8", errors="replace") as fh:
                texts[name] = fh.read()
        if missing:
            rows.append((False, "MIRROR", "%s is missing, so the two files cannot be compared"
                         % " and ".join(missing)))
        else:
            ok, detail = harness_block_mirror(texts["CLAUDE.md"], texts["AGENTS.md"])
            rows.append((ok, "MIRROR",
                         "CLAUDE.md and AGENTS.md are identical outside the one marked "
                         "harness-specific block (founder ruling 4 of 2026-09-05) — %s" % detail))

        # ---- unfilled fill markers (the 2026-09-05 handoff-log defect) ----
        # A banner or a log entry drafted with __SHA__ / __PR__ still in it has
        # landed in this campaign before. The files below are the ones this
        # architecture writes by hand; a marker surviving into one of them means
        # a fill step was skipped, and the file is asserting something nobody
        # measured. The pattern is deliberately narrow: two underscores, an
        # upper-case name, two underscores.
        for rel in FILL_WATCHED:
            fp = os.path.join(w.repo, rel)
            if not os.path.isfile(fp):
                rows.append((False, "FILL", "%s is missing, so it cannot be checked" % rel))
                continue
            with open(guard_path(fp), "r", encoding="utf-8", errors="replace") as fh:
                hits = fill_markers(fh.read())
            rows.append((not hits, "FILL",
                         "%s carries no unfilled fill marker%s"
                         % (rel, "" if not hits else " — found " + ", ".join(hits))))

        # ---- the working directory ----------------------------------------
        if os.path.isdir(w.work):
            kills, kwarns, info = captures(w)
            rows.extend([(ok, kind, det) for ok, kind, det in kills])
            warns.extend(kwarns)
            if info:
                notes.append(info)
        else:
            warns.append("the campaign working directory %s does not exist on this machine, so "
                         "the six kill rows cannot be checked. Everything that matters was landed "
                         "into the repository; that directory is convenience, not canon." % w.work)
    return rows, warns, notes, broken


def cmd_verify(w, args):
    """INVARIANTS ONLY — things that must hold of any healthy tree at any commit.
    Seven row kinds, every one of them named here, and a self-test:
      SEALED / ABSENT / PIN   structure: the twelve sealed paths exist, the two
                              phantoms stay absent, the covenant's two pins match
      STATE                   the state file parses, its schema is known, every
                              path it names exists
      STATE (in flight)       the declared state matches the measured world
      MIRROR                  CLAUDE.md == AGENTS.md outside the marked block
      FILL                    no hand-written state file still carries a fill
                              marker a step was meant to replace
      KILL                    the six recorded killed-gate captures, by name

    `--selftest` falsifies TWICE. (A) it builds a whole repository under
    tempfile.mkdtemp() designed to fail every family, runs verify_rows() — the
    same function that produced the real rows — on it, and requires each
    falsification to turn its own row red; it prints what it covers AND what it
    does not. (B) it overwrites the recorded boolean of one row this run watched
    pass and requires the report to turn red there and nowhere else. (B) alone,
    which is all this used to do, is a tautology with respect to every predicate
    here: four mutations of these predicates survived it with exit 0.

    No count is asserted anywhere. Counts are printed by `status` as
    measurements, each carrying the command that produced it."""
    rows, warns, notes, broken = verify_rows(w)

    # ---- self-test ---------------------------------------------------------
    # TWO FALSIFICATIONS, because they prove two different things and only one of
    # them used to exist.
    #   (A) THE WORLD — every check family's PREDICATE is re-run against inputs
    #       built to make it false, and each must come back red.
    #   (B) THE PIPELINE — one row this run watched PASS has its recorded boolean
    #       overwritten, and the report must turn red there and nowhere else.
    # (B) alone is a tautology with respect to every predicate in this file: it
    # passed with exit 0 against a build in which every SEALED row returned OK
    # and a sealed file had been deleted from the tree.
    selftest = None
    preds = None
    pipeline = None
    if args.selftest and broken is None:
        preds = selftest_predicates()
        greens = [r for r in rows if r[0]]
        if not greens:
            pipeline = ("INVALID — no row was passing, so falsifying one proves nothing: a row "
                        "that was already red proves nothing when it is red again")
        else:
            victim = greens[0]
            at = next(i for i, r in enumerate(rows) if r is victim)
            base_bad = sum(1 for ok, _, _ in rows if not ok)
            rows[at] = (False, victim[1], victim[2] + "   [FALSIFIED BY --selftest]")
            selftest = {"row": victim[2], "base_bad": base_bad, "index": at}

    bad = sum(1 for ok, _, _ in rows if not ok)
    if args.json:
        print(json.dumps({"broken": broken,
                          "rows": [{"ok": ok, "kind": k, "detail": d} for ok, k, d in rows],
                          "warnings": warns, "notes": notes, "selftest": selftest,
                          "selftest_pipeline": pipeline,
                          "selftest_predicates": None if preds is None else
                          [{"family": f, "turned_red": red, "detail": d} for f, red, d in preds],
                          "selftest_uncovered": list(SELFTEST_UNCOVERED) if preds else None,
                          "passed": len(rows) - bad, "total": len(rows), "failed": bad},
                         indent=2, default=str))
    else:
        if broken:
            print("  BROKEN INSTRUMENT — %s" % broken)
            return 2
        for ok, kind, det in rows:
            print("  %s  %-7s %s" % ("PASS" if ok else "FAIL", kind, det))
        for wmsg in warns:
            for i, line in enumerate(_wrap(wmsg, 88)):
                print("  %s  %s" % ("WARN" if i == 0 else "    ", line))
        for nmsg in notes:
            for i, line in enumerate(_wrap(nmsg, 88)):
                print("  %s  %s" % ("NOTE" if i == 0 else "    ", line))
        print("")
        print("%d of %d checks hold; %d FAILED. %d warning%s, %d note%s (neither is a check)."
              % (len(rows) - bad, len(rows), bad, len(warns), "" if len(warns) == 1 else "s",
                 len(notes), "" if len(notes) == 1 else "s"))
    if broken:
        return 2
    if args.selftest:
        pred_rows = preds or []
        pred_bad = [p for p in pred_rows if not p[1]]
        pipe_ok = bool(selftest) and not rows[selftest["index"]][0] and bad == selftest["base_bad"] + 1
        if not args.json:
            print("")
            print("  SELFTEST — two falsifications, because they prove two different things.")
            print("")
            print("  (A) THE WORLD. A whole repository is built under tempfile.mkdtemp() to be")
            print("      FALSE, and verify_rows() — THE SAME FUNCTION that produced the rows")
            print("      above, not a second copy of its logic — is run on it. Every")
            print("      falsification must turn its own row red. No recorded boolean is")
            print("      trusted; nothing real is read, written or touched.")
            print("      %d falsifications, every one of them listed here:" % len(pred_rows))
            for name, red, detail in pred_rows:
                print("        %-9s %s" % ("RED" if red else "*NOT RED*", name))
                for line in _wrap(detail, 64):
                    print("                  %s" % line)
            print("      NOT covered by (A) — named so this is not read as more than it is:")
            for u in SELFTEST_UNCOVERED:
                for i, line in enumerate(_wrap(u, 66)):
                    print("        %s%s" % ("- " if i == 0 else "  ", line))
            print("")
            print("  (B) THE PIPELINE. One row this run watched PASS, its recorded boolean")
            print("      overwritten; the report must turn red there and nowhere else. This")
            print("      proves a red PROPAGATES. It proves nothing about any predicate.")
            if selftest:
                print("        %-9s %s" % ("RED" if pipe_ok else "*NOT RED*", selftest["row"]))
                if selftest["base_bad"]:
                    print("        (%d other row%s already failing; that is real drift, not the "
                          "self-test)" % (selftest["base_bad"],
                                          " was" if selftest["base_bad"] == 1 else "s were"))
            else:
                for line in _wrap(pipeline or "INVALID", 70):
                    print("        %s" % line)
            print("")
        if pred_bad or not pipe_ok:
            if not args.json:
                why = []
                if pred_bad:
                    why.append("%d falsification%s did NOT turn a row red in a repository built "
                               "to be false: %s"
                               % (len(pred_bad), "" if len(pred_bad) == 1 else "s",
                                  ", ".join(p[0] for p in pred_bad)))
                if not pipe_ok:
                    why.append(pipeline or "the falsified row did not turn the report red, or "
                                           "something other than that row moved")
                for line in _wrap("SELFTEST BROKEN — " + "; and ".join(why), 78):
                    print(line)
            return 2
        if not args.json:
            for line in _wrap(
                    "SELFTEST OK — all %d falsifications listed above turned their own row red "
                    "in a repository built to be false, and the one falsified row turned the "
                    "report red with nothing else moving. What is named as NOT covered was not "
                    "tested and is not claimed." % len(pred_rows), 78):
                print(line)
        # THE SELF-TEST'S VERDICT IS NOT THE TREE'S VERDICT, AND THIS RETURNED 0
        # FOR BOTH. Measured on a clone of `main` with the sealed path
        # `.gitignore` deleted: plain `verify` exited 1 and reddened
        # `FAIL SEALED`; `verify --selftest` on that same tree exited 0 and
        # printed SELFTEST OK while carrying four FAIL lines. The mode whose only
        # purpose is to prove this checker CAN fail was the mode that HID a live
        # failure — "a check that cannot fail is not a check, and a green produced
        # by one is worse than a red" (session/harness/bare-terminal.md, trap 6),
        # which is this campaign's own law quoted in its own adapter.
        #
        # BOTH FALSIFICATIONS STILL RUN AND STILL OUTRANK THIS. A broken self-test
        # returns 2 above and never reaches here; that refusal is untouched. What
        # changes is only that a self-test which PASSES no longer overwrites the
        # real rows' verdict with its own. `selftest["base_bad"]` is the tally of
        # red rows taken BEFORE --selftest reddened one on purpose, so it is the
        # real tree's tally and not this mode's; `bad` is not, and using `bad`
        # here would red every self-test run by exactly one.
        real_bad = selftest["base_bad"]
        if real_bad and not args.json:
            print("")
            for line in _wrap(
                    "AND THE TREE IS RED ANYWAY — %d row%s above %s already failing before "
                    "--selftest reddened one on purpose. The self-test proved this checker can "
                    "fail; it says nothing about whether this tree is healthy, and this tree is "
                    "not. `verify` with no --selftest reports the same %d. EXIT 1."
                    % (real_bad, "" if real_bad == 1 else "s",
                       "was" if real_bad == 1 else "were", real_bad), 78):
                print(line)
        return 0 if real_bad == 0 else 1
    return 0 if bad == 0 else 1


# ═════════════════════════════════════════════════════════════════════════════
# THE SELF-TEST, HALF TWO. See cmd_verify.
# ═════════════════════════════════════════════════════════════════════════════

# What the falsified repository below makes false, and the row each falsification
# must turn red: (kind, a needle that must appear in the red row's detail, what
# was falsified). Ordered as `verify` orders its own rows.
FALSIFICATIONS = (
    ("SEALED", SEALED[0],
     "the sealed path %s was left out of the tree entirely" % SEALED[0]),
    ("ABSENT", PHANTOMS[0],
     "the phantom %s was created, which a protected-path list naming it never was" % PHANTOMS[0]),
    ("PIN", "CARD_SHA256",
     "3_Engineering.md was given a CARD_SHA256 of ffffffff..., not the covenant's"),
    ("PIN", "1_Vision.md sha256",
     "1_Vision.md was replaced with four words that are not the vision"),
    ("STATE", "schema = 999",
     "the state file declares a schema version this program does not know"),
    ("STATE", "campaign.repo names",
     "campaign.repo was pointed at a DIFFERENT directory that exists on this machine"),
    ("STATE", "pointers.missing names",
     "a pointer names session/no-such-file.md, which is not there"),
    ("STATE", "is one of the literals",
     "in_flight.status was set to 'wing', which is not one of %s" % (list(IN_FLIGHT_STATUSES),)),
    ("STATE", "declared in-flight state",
     "in_flight declares work in flight over a CLEAN, COMMITTED tree with no pull request — "
     "the stale declaration an independent verifier hand-wrote and got AGREE for"),
    ("MIRROR", "CLAUDE.md and AGENTS.md",
     "the two door files were made to differ by one word outside the harness block"),
    ("FILL", "__SHA__",
     "session/HANDOFF_LOG.md was left carrying the fill marker __SHA__"),
    ("KILL", KNOWN_KILLS[0],
     "%s was given a RESULT: line, so it is no longer a killed gate" % KNOWN_KILLS[0]),
)

# What the falsified repository does NOT falsify. Named because a check that
# describes itself as stronger than it is, is the defect — this one described
# itself as falsifying "a row it has just watched pass", which was true of one
# row of sixty-three and read as assurance about all of them.
SELFTEST_UNCOVERED = (
    "the STATE both-readers-agree row — falsifying it needs a file the built-in reader and "
    "tomllib read DIFFERENTLY, and building one honestly is a research problem, not a fixture",
    "the FILL missing-file branch — all three watched files exist in the falsified tree",
    "EVERYTHING OUTSIDE `verify`. `status`, `docket`, `doctor`, `pause` and `resume` produce no "
    "rows, so --selftest says nothing whatever about them, including about the RESUMED block's "
    "own claim that every line in it was measured. The suite at "
    "packages/spine/tests/test_session_tool.py is what doors those.",
)


def _false_repository(root):
    """Build, under `root`, a repository that every check family should reject.
    Returns None, or a string saying why it could not be built."""
    other = os.path.join(root, "another-clone")
    os.makedirs(other)
    os.makedirs(os.path.join(root, "session"))

    def put(rel, text):
        fp = os.path.join(root, rel)
        d = os.path.dirname(fp)
        if d and not os.path.isdir(d):
            os.makedirs(d)
        with open(fp, "w", encoding="utf-8") as fh:
            fh.write(text)

    for ph in PHANTOMS:
        put(ph, "a phantom that appeared\n")
    put("3_Engineering.md", 'CARD_SHA256 = "%s"\n' % ("f" * 64))
    put("1_Vision.md", "not the vision at all\n")
    body = "# THE DOOR\n\nOne shared body.\n"
    for name, label, tail in (("CLAUDE.md", "CLAUDE CODE", "\nthe laws\n"),
                              ("AGENTS.md", "CODEX", "\nthe LAWS\n")):
        put(name, "%s\n## HARNESS BLOCK: %s ONLY\n%s\nharness text\n%s\n%s"
            % (body, label, GUARD.format(label=label), END_LINE, tail))
    put("START_HERE.md", "filled in\n")
    put(HANDOFF_LOG, "## a drafted entry\n\n- commit `__SHA__` at the pause.\n")
    put("session/STATE.toml",
        "schema = 999\n\n[campaign]\nrepo = %s\n\n[pointers]\n"
        "missing = \"session/no-such-file.md\"\n\n[in_flight]\nstatus = \"wing\"\n"
        "description = \"a declaration nothing corroborates\"\npr = 0\nbranch = \"\"\n"
        % _toml_str(other))
    capdir = os.path.join(root, "work", "captures")
    os.makedirs(capdir)
    with open(os.path.join(capdir, KNOWN_KILLS[0]), "w", encoding="utf-8") as fh:
        fh.write("gate log\nRESULT: PASS\n")

    # COMMITTED, not just written. The in-flight row must reconcile a declaration
    # against a CLEAN tree — an uncommitted fixture would leave every file
    # untracked, and a dirty tree corroborates the declaration, which is the one
    # thing this falsification must not accidentally do.
    ident = ["-c", "user.email=selftest@example.edu", "-c", "user.name=session.py selftest"]
    for args in (["init", "-q", "-b", "main"], ["add", "-A"],
                 ident + ["commit", "-q", "-m", "the falsified world"]):
        rc, _, err = sh(["git"] + args, cwd=root)
        if rc != 0 and args[0] == "init":
            rc, _, err = sh(["git", "init", "-q"], cwd=root)   # git < 2.28 has no -b
        if rc != 0:
            return "could not build the falsified repository (`git %s` exited %d: %s)" % (
                " ".join(args), rc, err.strip()[:120])
    return None


def selftest_predicates():
    """Run the REAL check machinery against a repository built to be false, and
    require every falsification to turn its row red.

    THIS IS THE HALF `--selftest` DID NOT HAVE. The old self-test took a row that
    had just passed, OVERWROTE ITS RECORDED BOOLEAN, and asserted the boolean was
    now False. That is a tautology with respect to every predicate in this file.
    Driven against a mutated build it proved what it could — a mutation of the
    REPORTING PIPELINE turned it red — but a mutation of a PREDICATE, `every
    SEALED row returns OK`, passed it with SELFTEST OK and exit 0 while a sealed
    file was deleted from the tree, and `every PIN row returns OK` passed it while
    printing PASS with got and want visibly different on the same line.

    What runs below is `verify_rows()` — THE SAME FUNCTION that built the rows
    above, not a second copy of its logic. A self-test that re-implements the
    predicate it is testing proves only that the copy agrees with itself, and
    would have survived all four of those mutations too.

    Everything is built under tempfile.mkdtemp() and removed. NOTHING in the
    repository, the state file or the working directory is read, written or
    touched. Returns a list of (family, turned_red, detail); a turned_red of
    False is a broken instrument."""
    root = tempfile.mkdtemp(prefix="session-selftest-")
    try:
        why = _false_repository(root)
        if why:
            return [("INSTRUMENT", False, why)]
        w = World(root, os.path.join(root, "work"), os.path.join(root, "session", "STATE.toml"))
        rows, _, _, broken = verify_rows(w)
        if broken:
            return [("INSTRUMENT", False,
                     "verify_rows refused the falsified repository: %s" % broken)]
        out = []
        for kind, needle, what in FALSIFICATIONS:
            reds = [r for r in rows if r[1] == kind and not r[0] and needle in r[2]]
            greens = [r for r in rows if r[1] == kind and r[0] and needle in r[2]]
            if reds:
                detail = "%s — the row went red: %s" % (what, _clip(reds[0][2]))
            elif greens:
                detail = ("%s — AND THE ROW STILL READS PASS: %s" % (what, _clip(greens[0][2])))
            else:
                detail = ("%s — but no %s row mentioning %r was produced at all, so nothing "
                          "checked it" % (what, kind, needle))
            out.append(("%s %s" % (kind, needle), bool(reds), detail))
        return out
    finally:
        shutil.rmtree(root, ignore_errors=True)


# --- doctor ------------------------------------------------------------------

CAPABILITIES = [
    ("git", ["git", "--version"], "nothing works: no commit, no tree state, no counts at a pin"),
    ("gh", ["gh", "--version"], "no pull-request state, no CI verdict, no merge. A landing can "
                                "gate green and then strand you holding a pushed branch"),
    ("docker", ["docker", "--version"], "the oracle runs Postgres in containers: every "
                                        "database-backed test errors in setUpClass and a ten-minute "
                                        "gate reds for no reason (§4.4b)"),
    ("python3.12", ["python3.12", "-V"], "the second interpreter the witnesses are proved on is "
                                         "absent; a green on one version is a claim about one version"),
    ("npm", ["npm", "--version"], "the web shard of the gate cannot build"),
    ("bash", ["bash", "--version"], "the window scripts and scripts/land.sh cannot run at all"),
]


def cmd_doctor(w, args):
    caps = []
    for name, probe, cost in CAPABILITIES:
        path = shutil.which(name)
        if not path:
            caps.append({"name": name, "present": False, "path": None, "version": None,
                         "detail": None, "unavailable": cost})
            continue
        rc, out, err = sh(probe, timeout=30)
        ver = (out or err).strip().split("\n")[0] if rc == 0 else None
        caps.append({"name": name, "present": True, "path": path, "version": ver,
                     "detail": None, "unavailable": None if rc == 0 else
                     "installed at %s but `%s` exited %d — treat it as absent"
                     % (path, " ".join(probe), rc)})

    for c in caps:
        if c["name"] == "gh" and c["present"]:
            gh = w.gh
            c["detail"] = {True: "authenticated", False: "NOT AUTHENTICATED",
                           None: "not probed — git answered first"}[gh["authed"]]
            if gh["authed"] is False:
                c["unavailable"] = ("`gh auth status` fails, so every pull-request answer is "
                                    "UNKNOWN — and UNKNOWN is not zero. Run `gh auth login`.")
        if c["name"] == "docker" and c["present"]:
            rc, _, err = sh(["docker", "info"], timeout=30)
            c["detail"] = "daemon answers" if rc == 0 else "DAEMON DOWN"
            if rc != 0:
                c["unavailable"] = ("the docker client is installed but the daemon does not "
                                    "answer `docker info`. Start it (`open -a Docker`) BEFORE a "
                                    "gate: this exact condition has red a ten-minute landing.")

    h = w.harness
    adapter = w.harness_adapter(h["name"])

    if args.json:
        print(json.dumps({"machine": {"python": sys.version.split()[0],
                                      "executable": sys.executable,
                                      "platform": sys.platform,
                                      "tomllib": sys.version_info >= (3, 11)},
                          "capabilities": caps,
                          "harness_adapters": w.adapters,
                          "harness_undetectable": [
                              {"name": n, "why": UNDETECTABLE_WHY.get(n)} for n in w.undetectable],
                          "harness": {"name": h["name"], "detected_by": h["how"],
                                      "adapter_path": adapter["path"],
                                      "adapter_present": adapter["text"] is not None,
                                      "adapter_missing_because": adapter["why"]}},
                         indent=2, default=str))
        return 0

    print("DOCTOR — what this machine and this harness can and cannot do.")
    print("")
    print("  python   %s  (%s)" % (sys.version.split()[0], sys.executable))
    print("  tomllib  %s" % ("present (3.11+); both readers run and are compared each load"
                             if sys.version_info >= (3, 11) else
                             "absent below Python 3.11 — the built-in reader is doing the work"))
    print("")
    print("  CAPABILITIES")
    for c in caps:
        mark = "present" if c["present"] else "ABSENT "
        print("    %-8s %-8s %s" % (c["name"], mark, c["version"] or c["path"] or ""))
        if c["detail"]:
            print("             %s" % c["detail"])
        if c["unavailable"]:
            for i, line in enumerate(_wrap("WITHOUT IT: " + c["unavailable"], 68)):
                print("             %s" % line)
    print("")
    blind = w.undetectable
    if blind:
        print("  CANNOT BE DETECTED — %d of the %d adapters on disk have no rule in this"
              % (len(blind), len(w.adapters)))
        print("  program's environment table, so a session in one is reported as %r and the"
              % w.harness["name"])
        print("  operator never reaches the file written for them. Pass --harness <name>.")
        for n in blind:
            why = UNDETECTABLE_WHY.get(n)
            print("    %s" % n)
            for line in _wrap(why or "no reason is recorded here: nobody has looked into what "
                                     "this tool sets, and nothing was guessed.", 66):
                print("        %s" % line)
        print("")
    print("  HARNESS  %s   (%s)" % (h["name"], h["how"]))
    if adapter["text"] is not None:
        print("           limits read from %s:" % adapter["path"])
        print("")
        for line in adapter["text"].split("\n"):
            print("    %s" % line)
    else:
        for i, line in enumerate(_wrap(adapter["why"], 68)):
            print("           %s" % line)
    return 0


# --- docket ------------------------------------------------------------------

STATUSES = ("ready", "in-progress", "blocked", "waiting-on-founder", "done")


def cmd_docket(w, args):
    st = w.state
    data = st["data"] or {}
    items = data.get("docket") or []
    nxt, _ = next_docket(w)
    if args.json:
        print(json.dumps({"docket": items, "next": nxt,
                          "state_error": st["error"],
                          "next_definition": "the first item in the state file's own order whose "
                                             "status is not \"done\""}, indent=2, default=str))
        return 0 if not st["error"] else 1
    if st["error"]:
        print("DOCKET — UNAVAILABLE")
        for line in _wrap(st["error"], 74):
            print("  %s" % line)
        print("")
        print("  The docket is the founder's ORDER. It cannot be derived from the repository")
        print("  and there is nowhere else to read it, so this is a real gap, not a display")
        print("  problem. Read exchange/PROGRAM_2026-09-02.md as amended by his rulings.")
        return 1
    if not items:
        print("DOCKET — the state file parses but names no [[docket]] items.")
        return 1
    print("DOCKET — the founder's order, %d items. Status counts below carry their own split." % len(items))
    print("")
    for it in items:
        flag = ">>" if it is nxt else "  "
        print("%s %-26s %-19s %s" % (flag, it.get("id", "?"), it.get("status", "?"), it.get("title", "")))
        if it.get("waits_on"):
            print("        waits on: %s" % it["waits_on"])
        if it.get("ruling"):
            print("        %s" % it["ruling"])
        if it.get("status") not in STATUSES:
            print("        WARN: %r is not one of %s" % (it.get("status"), list(STATUSES)))
    print("")
    tally = {}
    for it in items:
        tally[it.get("status", "?")] = tally.get(it.get("status", "?"), 0) + 1
    print("  %d items = %s" % (len(items),
                               " + ".join("%d %s" % (n, s) for s, n in sorted(tally.items()))))
    print("  next = the first item in this order whose status is not \"done\": %s"
          % (("%s · %s" % (nxt.get("id"), nxt.get("title"))) if nxt else "none — all done"))
    return 0


# --- pause / resume ----------------------------------------------------------

def set_keys(path, table, want):
    """A NARROW TARGETED REWRITE of named values inside one table, and nothing
    else. There is deliberately NO TOML writer in this file: a round-trip writer
    that dropped comments would destroy the state file's own documentation, and
    that file is mostly documentation. `want` maps key -> the literal TOML text
    to put on the right of the '='. Returns (ok, message)."""
    # THE STATE FILE IS A PLACE ON DISK TOO, AND THIS IS THE ONLY FUNCTION THAT
    # OPENS IT FOR WRITING. `--state` is guarded in `main()`, but the DEFAULT
    # state path is joined onto `--repo`, and `--repo <a clone behind a wall>`
    # steers it behind one: on 2026-09-10 `pause --repo <x>/sheets/clones/…
    # --in-flight … --kind landing` REWROTE `session/STATE.toml` inside the wall
    # at exit 0, and the state file is the very object the `--state` guard exists
    # to protect. Guarded HERE rather than at the two call sites, so every caller
    # is covered and no future one can be added without it, and BEFORE the read
    # as well as the write — a read of a walled file is the disclosure this
    # program refuses and a write is the founder's law: never open the never-open
    # set. Same guard, same RuntimeError, same exit 2; it returns the caller's
    # own string, so a legitimate path is unchanged byte for byte.
    path = guard_path(path)
    with open(path, "r", encoding="utf-8") as fh:
        lines = fh.read().split("\n")
    start = None
    for i, line in enumerate(lines):
        if line.strip() == "[%s]" % table:
            start = i
            break
    if start is None:
        return False, ("%s has no [%s] table. This program will not invent one — add the table "
                       "by hand and run again." % (path, table))
    end = len(lines)
    for i in range(start + 1, len(lines)):
        if lines[i].lstrip().startswith("["):
            end = i
            break
    seen = set()
    for i in range(start + 1, end):
        m = re.match(r"(\s*)([A-Za-z0-9_-]+)(\s*=\s*)(.*?)(\s*(?:#.*)?)$", lines[i])
        if not m or m.group(2) not in want:
            continue
        seen.add(m.group(2))
        lines[i] = "%s%s%s%s%s" % (m.group(1), m.group(2), m.group(3), want[m.group(2)], m.group(5))
    tail = ["%s = %s" % (k, want[k]) for k in want if k not in seen]
    if tail:
        at = end
        while at > start + 1 and not lines[at - 1].strip():
            at -= 1
        lines[at:at] = tail
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    return True, "rewrote %s in [%s] of %s" % (", ".join(sorted(want)), table, path)


def _toml_str(value):
    return '"%s"' % str(value).replace("\\", "\\\\").replace('"', '\\"')


def set_in_flight(path, status, description, pr=0, branch=""):
    return set_keys(path, "in_flight",
                    {"status": _toml_str(status), "description": _toml_str(description),
                     "pr": str(int(pr)), "branch": _toml_str(branch)})


# ── THE LOG IS READ, NOT ONLY WRITTEN ────────────────────────────────────────
# `--note`, whose help text is "what was done", went into this file and nowhere
# else, and `resume` neither read it nor said whether a pause had ever been
# recorded. The founder's stated purpose for this whole instrument is to pause in
# one tool and resume in another FROM EXACTLY WHERE HE STOPPED, and the sentence
# saying where the pen went down was not on the path `pause` sends the next hand
# down. Everything below exists so that it is.

# The log's own format specification, quoted from its header:
#   `## <ISO-8601 local> · <harness> · <pause|resume>`
# AND `landing`, WHICH THAT HEADER DOES NOT NAME. `pause` and `resume` are the
# two types THIS PROGRAM writes; a landing hand writes the third by hand, in a
# richer format of its own, and eight of them stand in the log today. This reader
# had no word for any one of them: it split the entries into `pause` and
# `untyped` and let every landing fall into an unnamed remainder it never
# mentioned. A type the instrument cannot name is a type it cannot count, and a
# staleness it cannot count is a staleness it cannot disclose — which is how
# `resume` came to present a pause with eight landings stacked on top of it under
# a heading claiming the maximal authority in this program, and say nothing.
LOG_TYPES = ("pause", "resume", "landing")

# How much of the newest pause entry `resume` prints. An entry is bounded by
# construction — `pause` writes about a dozen lines plus at most forty porcelain
# rows — so this prints one WHOLE, and only a hand-written monster is cut. A
# truncated handoff note is the exact failure this file exists to end: the part
# that gets cut is the part nobody re-derives.
LOG_ENTRY_MAX_LINES = 60


def parse_log(text):
    """Every entry in a handoff log, oldest first. An entry starts at a line
    beginning '## ' and runs to the next one. `type` is None when the header
    carries no type field — reported as unknown, NEVER guessed to be a pause."""
    out, cur = [], None
    for line in text.split("\n"):
        if line.startswith("## "):
            parts = [p.strip() for p in line[3:].split("·")]
            cur = {"header": line, "lines": [],
                   "stamp": parts[0] if parts else "",
                   "harness": parts[1] if len(parts) > 1 else None,
                   "type": parts[2] if len(parts) > 2 else None}
            out.append(cur)
        elif cur is not None:
            cur["lines"].append(line)
    return out


def read_log(w):
    """{'path', 'exists', 'entries', 'error'} for <repo>/session/HANDOFF_LOG.md."""
    path = os.path.join(w.repo, HANDOFF_LOG)
    if not os.path.isfile(path):
        return {"path": path, "exists": False, "entries": [], "error": None}
    try:
        with open(guard_path(path), "r", encoding="utf-8", errors="replace") as fh:
            body = fh.read()
    except OSError as exc:
        return {"path": path, "exists": True, "entries": [], "error": str(exc)}
    return {"path": path, "exists": True, "entries": parse_log(body), "error": None}


def handoff_entry(w, harness, kind, tail, pr_line=None):
    """One log entry, in the format the log's own header mandates. Every line is
    measured at the moment it is written."""
    tree_desc, tree_rows = _tree_line(w)
    entry = ["", "## %s · %s · %s" % (time.strftime("%Y-%m-%dT%H:%M:%S%z"), harness, kind), "",
             "- commit: `%s` (%s) on `%s`" % (w.head["short"], w.head["full"], w.branch),
             "- tree: %s" % tree_desc]
    for r in tree_rows[:40]:
        entry.append("  - `%s`" % r)
    entry.append("- open pull requests: %s" % (pr_line if pr_line else _pr_line(w.gh)))
    return entry + list(tail)


def append_log(w, entry):
    """Append one entry. Returns (path, wrote, error)."""
    # A WRITE IS AN OPEN. `read_log` guards its READ of this same file and this
    # function did not guard its WRITE, so `pause --repo <a clone behind a wall>`
    # appended a handoff entry INSIDE the wall at exit 0 — by direct spelling, by
    # symlinked wall component and by case variant — while `status` and `verify`
    # refused the very same `--repo`. One flag, walled for two subcommands and
    # open for a third, is not a wall. The founder's law is that the never-open
    # set is never opened, and `open(..., "a")` opens. Guarded before `makedirs`,
    # so a walled directory is not created either, and before the header this
    # function writes on a first append. `cmd_resume` writes through here too.
    log = guard_path(os.path.join(w.repo, HANDOFF_LOG))
    text = "\n".join(entry) + "\n"
    try:
        os.makedirs(os.path.dirname(log), exist_ok=True)
        new = not os.path.exists(log)
        with open(log, "a", encoding="utf-8") as fh:
            if new:
                fh.write("# HANDOFF LOG — append-only.\n\n"
                         "One entry per pause OR RESUME, newest at the bottom. Format:\n"
                         "`## <ISO-8601 local> · <harness> · <pause|resume>`. Nothing here is\n"
                         "ever rewritten: a log you may edit is a log you may not trust.\n")
            fh.write(text)
        return log, True, None
    except OSError as exc:
        return log, False, "could not append to %s: %s" % (log, exc)


# ═════════════════════════════════════════════════════════════════════════════
# THE CHECKPOINT — the pause, off this machine (founder ruling 6 of 2026-09-12).
#
# WHAT WAS MEASURED AND WHAT IT COST. `evidence/verify/MATRIX.md` P21: the log
# "is the one artefact that survives a change of harness" — PASS on one
# filesystem, FAILS across machines. The capture is
# `evidence/verify/artifacts/continuity-pause-does-not-travel.txt`: after a
# faithful `pause --kind landing --in-flight ...`, `origin/main` carried 9
# entries and `[in_flight] status = "none"` while the working tree carried 11 and
# `status = "landing"`. The pause was on ONE disk. A hand resuming anywhere else
# read a checkpoint days old and never learned that it was.
#
# THE RULING, in his words, the option he chose of the three the door put up:
#   "pause commits the three checkpoint files to an unprotected checkpoint branch
#    and pushes it; resume fetches those refs and warns when a newer checkpoint
#    exists; the next landing folds it into main as today; the person-data guard
#    runs on the entry first. Canon and the gate untouched."
#
# WHAT DID NOT CHANGE, AND WHY EACH ONE MATTERS.
#   * A PAUSE IS STILL CHEAP. It still writes the three files on the working tree
#     and commits nothing ON THE BRANCH YOU ARE ON — the only branch it cuts is
#     `refs/heads/checkpoint/<harness>-<machine>`, which is the ruling's own word
#     for it; `main`'s HEAD does not move, the index is not touched, and the
#     files stay dirty so `scripts/land.sh`
#     stages them into the next landing exactly as it does today (it stages every
#     dirty path that is not declared held). The ten-minute gate the design
#     comment above HANDOFF_LOG names is not spent. The commit built below is
#     made with plumbing against a TEMPORARY index and lands on a ref that is not
#     a branch anyone works on.
#   * A CHECKPOINT REF IS NOT CANON AND CARRIES NO VERDICT. Nothing merges it,
#     the gate never sees it, no door ever read it, and `main` is the only thing
#     that says what landed. It is a copy of three files as one hand left them.
#     Read it the way you read the pause note itself: what somebody BELIEVED at a
#     moment. `status` is what is TRUE (§10.3).
#   * NOTHING APPLIES IT FOR YOU. `resume` prints the newer checkpoint and the
#     exact `git checkout` that would apply it, and stops there. Applying it
#     OVERWRITES three files in your tree, which is a decision, and a decision
#     taken by an instrument at a moment nobody was watching is the defect this
#     whole program exists to remove.
#
# ONE REF PER HARNESS PER MACHINE, so two hands never race on one name:
# `refs/heads/checkpoint/<harness>-<machine>`, both halves slugified. Two Claude
# Code sessions on one laptop DO share a ref — deliberately: they share the
# working tree the checkpoint is a copy of, so the newer one is simply right.
CHECKPOINT_PREFIX = "refs/heads/checkpoint/"

# The third file is `fix_plan.md`, which `pause` does not write. The other two
# are exactly the paths a pause is allowed to leave dirty, so this follows a
# `--state` override for free rather than carrying a second spelling of it.
CHECKPOINT_EXTRA = "fix_plan.md"

# The repository's OWN person-data guard, at its own path. NOT a copy and NOT a
# regex of this file's: `packages/spine/pii.py` is the single definition the
# repo-wide source scan (`test_fictional_register.py`) and the pipeline's runtime
# precondition (`assert_no_person_data`) both read, and its header says why —
# "one regex changed is changed for both". A third copy here would be a third
# thing to drift. It is loaded BY PATH, with `importlib`, from the repository
# under measurement: still standard library only, and still no import of this
# repository's packages into a program that must run from a bare clone.
PII_GUARD = "packages/spine/pii.py"


def checkpoint_slug(text):
    """A git ref path component from arbitrary text: lower case, every run of
    anything else collapsed to one '-', ends stripped. That alphabet has no
    character `git check-ref-format` refuses and cannot spell `..`, `@{`, a
    leading or trailing '.', or an empty component. Empty in, "unknown" out —
    a ref named for nothing is still a ref somebody has to read."""
    out = re.sub(r"[^a-z0-9]+", "-", (text or "").lower()).strip("-")
    return out or "unknown"


def machine_name():
    """This machine, short — `hostname -s` without the subprocess. A FQDN is cut
    at its first dot so a laptop is one name on every network it joins."""
    try:
        return socket.gethostname().split(".")[0]
    except OSError:
        return ""


def checkpoint_name(harness):
    return "%s-%s" % (checkpoint_slug(harness), checkpoint_slug(machine_name()))


def checkpoint_paths(w):
    """The three files, repository-relative. `declared_dirty_paths` is the pair a
    pause writes; `fix_plan.md` is the third the ruling names."""
    return sorted(set(declared_dirty_paths(w)) | {CHECKPOINT_EXTRA})


def apply_command(w, ref):
    return "git checkout %s -- %s" % (ref, " ".join(checkpoint_paths(w)))


def person_data_kinds(repo, text):
    """(kinds, why) from THE REPOSITORY'S OWN guard. `kinds` is a sorted list of
    KIND LABELS — "email", "phone" — and NEVER the offending value: that module's
    header is explicit that a value echoed into a log or a traceback commits the
    very leak the guard exists to prevent, and a refusal printed by this program
    is exactly such a log. `kinds` is None when the guard could not be asked, and
    None is NOT clean: the caller declines to push rather than pushing unscreened
    text, by the same law as the open-pull-request row (a missing tool must never
    read as a clean answer)."""
    path = os.path.join(repo, PII_GUARD)
    if not os.path.isfile(path):
        return None, ("%s is not in this tree, so the repository's own person-data guard could "
                      "not be run" % PII_GUARD)
    # NO BYTECODE. Executing a module writes `__pycache__/<name>.pyc` beside it —
    # INSIDE the repository this program is measuring — and on 2026-09-12 that
    # artefact made the tree dirty and refused the very next pause by name:
    # "the tree is dirty: 1 path ... packages/spine/__pycache__/pii.cpython-314.pyc".
    # `.gitignore` hides it in THIS repository and would have hidden the defect
    # with it; an instrument that dirties the tree it reads is not excused by a
    # line in another file. `module_from_spec` also keeps it out of `sys.modules`,
    # so nothing else in the process sees a module under this name either.
    old_bytecode = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        spec = importlib.util.spec_from_file_location("_session_person_data_guard",
                                                      guard_path(path))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    except RuntimeError:
        raise
    except Exception as exc:                  # noqa: BLE001 — any import failure is a fact
        return None, "%s would not load (%s: %s)" % (PII_GUARD, type(exc).__name__, exc)
    finally:
        sys.dont_write_bytecode = old_bytecode
    fn = getattr(mod, "non_fictional_pii", None)
    if fn is None:
        return None, ("%s carries no `non_fictional_pii` — this program will not guess which of "
                      "its functions is the guard" % PII_GUARD)
    try:
        return sorted(fn(text)), None
    except Exception as exc:                  # noqa: BLE001
        return None, "%s.non_fictional_pii raised (%s: %s)" % (PII_GUARD, type(exc).__name__, exc)


def travel_checkpoint(w, harness, entry_text, stamp):
    """Screen the new entry, then put the three files on a checkpoint ref and push
    it. Returns a dict; `refusal` is a string when the guard found person-data,
    and that is the ONE outcome here that fails the pause.

    ORDER: SCREEN, THEN BUILD, THEN PUSH. The guard runs over the entry that was
    just written and nothing is built if it reds — a commit object cannot be
    unmade, and an object that has been pushed cannot be unpushed from every
    clone that fetched it. The three files stay on disk either way: the log is
    APPEND-ONLY and this program does not get to take a line back out of it.

    THE SCREEN'S SUBJECT IS THE NEW ENTRY, WHICH IS THE NEW TEXT. The other two
    files carry what the tree already held, and the tree is under the repo-wide
    source scan that reads this same register on every gate run. Saying the
    checkpoint is "screened" without that sentence would claim a coverage this
    has not got."""
    out = {"ref": None, "name": None, "commit": None, "paths": [], "pushed": None,
           "screened": None, "refusal": None, "problems": [], "apply": None}
    guard_path(w.repo)

    kinds, why = person_data_kinds(w.repo, entry_text)
    out["screened"] = kinds
    if kinds is None:
        out["problems"].append(
            "THE PERSON-DATA GUARD COULD NOT BE RUN, so NOTHING WAS COMMITTED AND NOTHING WAS "
            "PUSHED: %s. An unknown is not a clean answer and unscreened text is not pushed on "
            "one. The pause itself stands — the three files are on the tree and ride the next "
            "landing exactly as they did before this ref existed." % why)
        return out
    if kinds:
        out["refusal"] = (
            "THE ENTRY JUST WRITTEN CARRIES PERSON-DATA (%s) by the repository's own guard, "
            "%s. NOTHING WAS COMMITTED AND NOTHING WAS PUSHED. The kinds are named and the value "
            "is not: printing it here would commit the leak this refuses. The entry IS in %s — "
            "that log is append-only and this program does not remove a line from it — so EDIT "
            "THAT ENTRY BY HAND before the next landing stages it, and pause again."
            % (", ".join(kinds), PII_GUARD, HANDOFF_LOG))
        return out

    name = checkpoint_name(harness)
    ref = CHECKPOINT_PREFIX + name
    out["name"], out["ref"], out["apply"] = name, ref, apply_command(w, ref)

    paths = [p for p in checkpoint_paths(w) if os.path.isfile(os.path.join(w.repo, p))]
    out["paths"] = paths
    missing = [p for p in checkpoint_paths(w) if p not in paths]
    if missing:
        out["problems"].append(
            "%s %s not in this tree, so the checkpoint carries the %d file%s that %s in it"
            % (" and ".join(missing), "is" if len(missing) == 1 else "are", len(paths),
               "" if len(paths) == 1 else "s", "is" if len(paths) == 1 else "are"))
    if not paths:
        out["problems"].append("NOTHING WAS COMMITTED: none of the three checkpoint files exists")
        return out

    # A TEMPORARY INDEX, so `main`'s index and HEAD are untouched. `read-tree
    # HEAD` fills it from the commit, `update-index --add` puts the WORKING TREE
    # copy of each of the three over it, and `commit-tree` parents the result on
    # HEAD — so the ref is diffable against `main` and carries no history of its
    # own. `git commit`, `git add`, `git checkout` and `git stash` are all absent
    # from this sequence by design: every one of them writes the real index.
    tmp = tempfile.mkdtemp(prefix="session-checkpoint-")
    env = _no_prompt_env({"GIT_INDEX_FILE": os.path.join(tmp, "index")})

    def plumb(*args):
        return sh(["git"] + list(args), cwd=w.repo, env=env)

    try:
        for args in (["read-tree", "HEAD"], ["update-index", "--add", "--"] + paths,
                     ["write-tree"]):
            rc, got, err = plumb(*args)
            if rc != 0:
                out["problems"].append("NOTHING WAS COMMITTED: `git %s` exited %d: %s"
                                       % (" ".join(args), rc, err.strip()[:200]))
                return out
            tree = got.strip()      # only `write-tree`, the last of the three, prints one
        rc, commit, err = plumb("commit-tree", tree, "-p", "HEAD",
                                "-m", "checkpoint: %s %s" % (harness, stamp))
        if rc != 0:
            out["problems"].append(
                "NOTHING WAS COMMITTED: `git commit-tree` exited %d: %s. (`commit-tree` needs a "
                "committer identity like any commit; a clone with no `user.email` cannot make "
                "one, and this program will not invent one.)" % (rc, err.strip()[:200]))
            return out
        out["commit"] = commit.strip()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    rc, _, err = w.git("update-ref", ref, out["commit"])
    if rc != 0:
        # The commit OBJECT exists — `commit-tree` made it and nothing unmakes an
        # object. Saying `commit: null` here would be a second wrong fact on top
        # of the first; what failed is the ref move, and that is what is named.
        out["problems"].append("NOTHING WAS PUSHED: the commit %s was built but `git update-ref "
                               "%s` exited %d: %s"
                               % (out["commit"][:12], ref, rc, err.strip()[:200]))
        out["ref"] = out["apply"] = None       # an apply command for a ref that was never made
        return out

    # FORCED, AND THE REASON IS MEASURED. A checkpoint commit is parented on HEAD,
    # so the moment a landing moves HEAD the next checkpoint is not a descendant
    # of the last one and a plain push is rejected non-fast-forward — measured on
    # 2026-09-12 in a throwaway clone with a local bare remote: `! [rejected]
    # checkpoint/probe -> checkpoint/probe (non-fast-forward)`. Unforced, a
    # checkpoint would travel until the first landing and then silently stop,
    # which is the defect this exists to cure wearing a costume. Forcing is safe
    # HERE and nowhere else in this campaign: the ref is unprotected by the
    # ruling, it is not `main`, the gate never reads it, and the name binds it to
    # ONE harness on ONE machine — so the only thing it can overwrite is an older
    # copy of this same hand's own three files. `main` is unreachable from this
    # refspec: both sides are spelled in full and both are under refs/heads/
    # checkpoint/.
    rc, _, err = sh(["git", "push", "--force", "origin", "%s:%s" % (ref, ref)],
                    cwd=w.repo, timeout=120, env=_no_prompt_env())
    out["pushed"] = rc == 0
    if rc != 0:
        out["problems"].append(
            "THE PUSH FAILED (exit %d): %s. This is NOT a refusal — the pause is recorded, the "
            "three files are on the tree and ride the next landing, and the local ref %s stands "
            "at %s. Push it by hand when the remote is reachable: git push --force origin %s"
            % (rc, err.strip()[:300] or "no message", ref, out["commit"][:12], ref))
    return out


# NO PROMPT FROM THE TWO COMMANDS THAT REACH A REMOTE. `status` now fetches on every
# run and `subprocess.run` inherits this process's stdin, so a clone whose credentials
# are not cached would have `git` ASK FOR A USERNAME and `status` would sit there. An
# instrument that stops to ask a question nobody is there to answer is worse than one
# that fails and says so.
#   * GIT_TERMINAL_PROMPT=0 — git refuses to ask on the terminal and says why.
#   * GIT_ASKPASS and SSH_ASKPASS are REMOVED rather than pointed at a stub. A stub
#     that ANSWERS (`echo`) hands the prompt's own text to the server as a username and
#     spends a real failed authentication attempt; removed, git reaches the terminal
#     rule above and contacts nothing.
#   * GIT_SSH_COMMAND gets `BatchMode=yes` ONLY IF THE CALLER HAS NOT SET ONE, because a
#     hand with its own ssh command means it. Without it, a passphrase-protected key
#     prompts on the tty, which `sh`'s timeout bounds at 60 seconds but does not cure.
# A credential HELPER, if one is configured, still answers and still works: none of this
# touches the path that succeeds. Every failure here is REPORTED and is fatal to nothing.
def _no_prompt_env(extra=None):
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    for k in ("GIT_ASKPASS", "SSH_ASKPASS", "SSH_ASKPASS_REQUIRE"):
        env.pop(k, None)
    env.setdefault("GIT_SSH_COMMAND", "ssh -o BatchMode=yes")
    if extra:
        env.update(extra)
    return env


def fetch_checkpoints(w):
    """Bring `refs/heads/checkpoint/*` from origin into
    `refs/remotes/origin/checkpoint/*`. Returns (refs, why). A failure is REPORTED
    and never fatal — a clone with no remote, no network, or no read access to
    one is a fact about this machine, not a finding about the repository."""
    if not w.is_git_repo:
        return [], "%s is not a git repository, so no checkpoint ref can be read" % w.repo
    rc, out, _ = w.git("remote")
    if rc != 0 or "origin" not in out.split():
        return [], ("this clone has no remote named `origin`, so there is no checkpoint to fetch "
                    "(`git remote`)")
    rc, _, err = sh(["git", "fetch", "--prune", "origin",
                     "+%s*:refs/remotes/origin/checkpoint/*" % CHECKPOINT_PREFIX],
                    cwd=w.repo, env=_no_prompt_env())
    why = None
    if rc != 0:
        why = ("the checkpoint refs could NOT be fetched (`git fetch origin` exit %d: %s), so what "
               "follows is whatever this clone already had. A checkpoint newer than anything named "
               "here may exist on origin and this run cannot see it."
               % (rc, err.strip()[:200] or "no message"))
    rc, out, _ = w.git("for-each-ref", "--format=%(refname)", "refs/remotes/origin/checkpoint/")
    if rc != 0:
        return [], why or "the checkpoint refs could not be listed"
    return [r for r in out.split("\n") if r.strip()], why


def _stamp_dt(stamp):
    """An entry's own ISO-8601 header stamp as a datetime, or None when it will
    not parse — which is reported as unknown and never guessed at. Offset-aware,
    so two machines in two zones compare correctly."""
    try:
        return datetime.datetime.strptime(stamp, "%Y-%m-%dT%H:%M:%S%z")
    except (ValueError, TypeError):
        return None


def checkpoint_view(w):
    """(lines, payload) — every checkpoint ref on origin that carries a handoff
    entry THIS TREE DOES NOT HAVE, printed whole, with the command that would
    apply it. Read-only: it fetches into remote-tracking refs and writes nothing
    in the working tree, and it applies nothing, ever.

    THE TEST IS MEMBERSHIP, NOT THE CLOCK, and the first draft of this got it
    wrong in the direction that goes quiet. The ruling says "warns when a newer
    checkpoint exists", and the obvious reading — the checkpoint's newest entry
    is later than the tree's newest entry — is wrong twice over:

      * `resume` WRITES AN ENTRY OF ITS OWN, at the top of `cmd_resume`, before
        this renders. So the tree's newest entry is the resume that is happening
        right now, every checkpoint on earth is older than it, and the warning
        never fires. Resuming a second time is worse: the warning would appear
        once and then vanish while the checkpoint sat unapplied, and a staleness
        that stops being disclosed is the failure `resume_log_view` was written
        about — absence sends a hand looking, staleness sends it acting.
      * TWO MACHINES' CLOCKS ARE NOT ONE CLOCK. A laptop minutes behind the one
        that paused would rule the real checkpoint older than its own last line
        and say nothing.

    So the question asked is the one a resuming hand actually has: DOES THIS REF
    CARRY AN ENTRY I HAVE NOT GOT. The headers are the log's own identifiers and
    the log is append-only, so a header absent from this tree is work this tree
    has never seen. The elapsed time is still MEASURED and printed beside it,
    because "eight hours ago" is what tells a hand whether to care — it is
    context, and it is not the test."""
    refs, why = fetch_checkpoints(w)
    log = read_log(w)
    mine = set(e["header"] for e in log["entries"])
    newest_mine = log["entries"][-1]["header"] if log["entries"] else None
    payload = {"fetched": why is None, "why": why, "refs": [], "unseen": 0,
               "newest_here": newest_mine}

    for ref in refs:
        short = ref.replace("refs/remotes/", "", 1)
        row = {"ref": ref, "short": short, "header": None, "stamp": None, "type": None,
               "harness": None, "body": None, "seen_here": None, "hours": None,
               "apply": apply_command(w, short), "error": None}
        rc, out, err = w.git("show", "%s:%s" % (ref, HANDOFF_LOG))
        if rc != 0:
            row["error"] = ("%s carries no readable %s (`git show` exit %d: %s)"
                            % (short, HANDOFF_LOG, rc, err.strip()[:120]))
            payload["refs"].append(row)
            continue
        entries = parse_log(out)
        if not entries:
            row["error"] = "%s carries %s with no '## ' entry in it" % (short, HANDOFF_LOG)
            payload["refs"].append(row)
            continue
        e = entries[-1]
        body = [e["header"]] + e["lines"]
        while body and not body[-1].strip():
            body.pop()
        row.update({"header": e["header"], "stamp": e["stamp"], "type": e["type"],
                    "harness": e["harness"], "body": "\n".join(body),
                    "seen_here": e["header"] in mine, "hours": hours_since(e["stamp"])})
        payload["refs"].append(row)

    unseen = [r for r in payload["refs"] if r["seen_here"] is False]
    payload["unseen"] = len(unseen)

    lines = []
    if why:
        lines += _wrap("CHECKPOINTS: " + why, 74) + [""]
    if not unseen:
        return lines, payload

    for r in unseen:
        if r["hours"] is None:
            when = ("its timestamp `%s` will not parse, so no elapsed time can be stated"
                    % r["stamp"])
        elif r["hours"] < 0:
            when = ("its timestamp is %.1f hours in the FUTURE of this machine's clock"
                    % -r["hours"])
        else:
            when = ("written %.1f hours ago%s"
                    % (r["hours"], "" if r["hours"] < 48 else " (%.1f days)" % (r["hours"] / 24.0)))
        lines += _wrap(
            "A CHECKPOINT ON ORIGIN CARRIES A HANDOFF ENTRY THIS TREE HAS NEVER SEEN: `%s`, "
            "%s. The newest entry here is `%s`. It is a copy of %s as one hand left them — it "
            "is NOT canon, it carries no verdict, and nothing merges it. Read it, then decide."
            % (r["short"], when, newest_mine or "NOTHING — this tree's log is empty",
               " and ".join(checkpoint_paths(w))), 74)
        lines.append("")
        body = r["body"].split("\n")
        if len(body) > LOG_ENTRY_MAX_LINES:
            lines += body[:LOG_ENTRY_MAX_LINES]
            lines.append("... %d MORE LINES WERE NOT PRINTED. Read it whole — the part that gets "
                         "cut is the part nobody re-derives:" % (len(body) - LOG_ENTRY_MAX_LINES))
            lines.append("    git show %s:%s" % (r["short"], HANDOFF_LOG))
        else:
            lines += body
        lines.append("")
        lines += _wrap("TO APPLY IT — and this program never does, because it OVERWRITES those "
                       "files in your tree and that is a decision, not a step:", 74)
        lines.append("    %s" % r["apply"])
        lines.append("")
    for r in payload["refs"]:
        if r["error"]:
            lines += _wrap("CHECKPOINT UNREADABLE: " + r["error"], 74)
    return lines, payload



def cmd_pause(w, args):
    tree_desc, tree_rows = _tree_line(w)
    gh = w.gh
    h = args.harness or w.harness["name"]
    # THE DECLARED PATHS DO NOT BLOCK A PAUSE. `pause` writes the log and the
    # state file and commits neither, so a tree dirty with nothing but the last
    # pause used to refuse the next one — pausing twice in a row was impossible,
    # and this file's own suite passed that case only because it never checked
    # the exit code. The `tree:` line in the entry still reports the whole truth.
    declared = declared_dirty_paths(w)
    undeclared = [r for r in tree_rows if _porcelain_path(r) not in declared]
    dirty = bool(undeclared)
    prs = gh["prs"]
    pr_open = bool(prs)
    pr_unknown = prs is None
    asserted_no_pr = bool(getattr(args, "no_open_pr", False))

    refusals = []
    # THE MEASUREMENT OUTRANKS THE ASSERTION, always and in that order.
    if asserted_no_pr and pr_open:
        refusals.append("--no-open-pr says no pull request is open; `gh pr list` MEASURED %s. "
                        "The measurement wins. Drop the flag."
                        % ", ".join("#%s" % p.get("number") for p in prs))
    if not args.in_flight:
        if dirty:
            refusals.append("the tree is dirty: %d path%s that a pause does not itself write (%s "
                            "%s excluded). A clean pause over a dirty tree is a lie the next hand "
                            "pays for. Either finish it, or pass --in-flight \"what is half-made\" "
                            "--kind <landing|arc|door>. The paths: %s"
                            % (len(undeclared), "" if len(undeclared) == 1 else "s",
                               " and ".join(sorted(declared)),
                               "are" if len(declared) > 1 else "is",
                               ", ".join(_porcelain_path(r) for r in undeclared[:8])))
        if pr_open:
            refusals.append("a pull request is open (%s). Pass --in-flight with what it is waiting "
                            "on." % ", ".join("#%s" % p.get("number") for p in prs))
        if pr_unknown and not asserted_no_pr:
            # THE ESCAPE HATCH USED TO BE THE WRONG ONE. With `gh` unreachable
            # the only way through was --in-flight, which stamped
            # in_flight.status = "landing" and MANUFACTURED a false in-flight
            # state to record a pause that was in fact clean. The refusal was
            # right; the way out was a lie. --no-open-pr is the honest way out:
            # the hand takes responsibility for one fact, and the log records it
            # as the hand's assertion rather than as a measurement.
            refusals.append("whether a pull request is open is UNKNOWN — %s. An unknown is not a "
                            "clean answer. If you have checked BY HAND that none is open, pass "
                            "--no-open-pr and the log will record that as YOUR assertion, not as "
                            "a measurement. Do not reach for --in-flight to get past this: it "
                            "would declare a landing that is not happening." % gh["why"])
    kind = getattr(args, "kind", None)
    if args.in_flight and not kind:
        if pr_open:
            kind = "landing"          # DERIVED: an open pull request IS a landing in flight.
        else:
            refusals.append("--in-flight was given but --kind was not, and nothing measured "
                            "settles it. An open pull request would settle it — that is a "
                            "landing — but there is none%s. Being on a branch does NOT settle "
                            "it: a branch carries an arc and a door as readily as a landing, and "
                            "guessing here writes a false literal into the state file. Pass "
                            "--kind landing|arc|door."
                            % ("" if not pr_unknown else " that could be measured"))
    if refusals:
        if args.json:
            print(json.dumps({"recorded": False, "refusals": refusals}, indent=2))
        else:
            for r in refusals:
                for i, line in enumerate(_wrap(r, 72)):
                    print("REFUSE: %s" % line if i == 0 else "        %s" % line)
        return 1

    pr_line = None
    if asserted_no_pr and pr_unknown:
        pr_line = ("NONE — **ASSERTED BY THE HAND** (`--no-open-pr`), NOT MEASURED. The tool "
                   "could not measure it: %s" % gh["why"])

    tail = []
    if args.in_flight:
        tail.append("- **IN FLIGHT (%s):** %s" % (kind, args.in_flight))
    if args.note:
        tail.append("- note: %s" % args.note)
    nxt, _ = next_docket(w)
    tail.append("- next docket item: %s"
                % (("%s · %s (%s)" % (nxt.get("id"), nxt.get("title"), nxt.get("status")))
                   if nxt else "UNKNOWN — no docket in the state file"))
    fo = (w.state["data"] or {}).get("founder_open") or []
    tail.append("- waits on the founder: %s"
                % (", ".join(str(f.get("id")) for f in fo) if fo else
                   "UNKNOWN — the state file names none"))
    tail.append("- unfinished: %s" % (args.in_flight or "nothing declared"))
    entry = handoff_entry(w, h, "pause", tail, pr_line=pr_line)
    text = "\n".join(entry) + "\n"
    log, wrote, err = append_log(w, entry)

    # THE DECLARATION IS ALWAYS WRITTEN, INCLUDING WHEN IT IS "none". It used to
    # be written only for an in-flight pause, so a clean pause left the PREVIOUS
    # declaration standing and the next hand read a landing that had finished
    # days ago. And the status literal used to be the constant "landing"
    # whatever the hand described; now it is either DERIVED from an open pull
    # request or NAMED by the hand, and nothing else is accepted.
    state_msg = None
    if w.state["data"] is not None:
        if args.in_flight:
            ok, state_msg = set_in_flight(w.state["path"], kind, args.in_flight,
                                          prs[0].get("number") if prs else 0,
                                          w.branch if w.branch != "main" else "")
        else:
            ok, state_msg = set_in_flight(w.state["path"], "none", "", 0, "")
            if ok:
                state_msg += "  — in_flight CLEARED to \"none\"; a clean pause must not leave a "
                state_msg += "stale declaration standing"
        if not ok:
            err = (err + "; " if err else "") + state_msg
    elif w.state["unparseable"]:
        state_msg = ("THE STATE FILE WILL NOT PARSE (%s), so in_flight was NOT touched — this "
                     "program will not write into a file it could not read. Whatever it declares "
                     "still stands and nothing here changed it." % w.state["error"])
    else:
        state_msg = ("no state file at %s, so the in-flight declaration lives only in the log "
                     "above" % w.state["path"])

    # THE CHECKPOINT — LAST, and after the state file, so the one commit carries
    # the declaration this pause just wrote as well as the entry. Everything
    # above is unchanged: the three files are on the working tree, dirty and
    # declared, and `scripts/land.sh` stages them into the next landing exactly
    # as it did before this block existed. `stamp` is read back off the header
    # this run wrote rather than taken again from the clock, so the commit
    # message and the entry can never name two different moments.
    stamp = entry[1][3:].split("·")[0].strip()
    cp = travel_checkpoint(w, h, text, stamp)

    # ═════════════════════════════════════════════════════════════════════════
    # THE REFUSAL IS ONE BRANCH, ABOVE BOTH RENDERERS, AND NO PATH BELOW IT EVER
    # EMITS THE ENTRY. This block sat INSIDE the prose renderer, and `--json`
    # returned above it printing `"entry": text` — so a pause the guard had just
    # reddened for person-data withheld the value from a terminal and handed it
    # straight to every machine caller, in the one field a caller logs. A code
    # door drove it in a clone: exit 1, `screened ["phone"]`, and the value
    # present once in stdout. The prose fix was written and the JSON path was
    # left with the defect, which is the shape this file already records — a
    # cure's blast radius is the section, not the hunk, and a write reachable
    # from one branch of two is how the last one happened.
    #
    # `cp` is safe to print: `travel_checkpoint` returns KIND LABELS and a
    # message naming them, never the value. `entry` is null and says why in its
    # own field, so a caller reading the payload is told the text was withheld
    # rather than left to guess at a null.
    if cp["refusal"]:
        if args.json:
            print(json.dumps({"recorded": wrote, "log": log, "entry": None,
                              "entry_withheld": "the person-data guard reds this entry; the "
                                                "text is NOT emitted on any path. Read it at "
                                                "`log`, on disk.",
                              "kind": kind, "asserted_no_open_pr": asserted_no_pr,
                              "state": state_msg, "error": err, "checkpoint": cp}, indent=2))
            return 1
        if err:
            print("PARTIAL: %s" % err)
        print("PAUSED — appended to %s" % log)
        for i, line in enumerate(_wrap(cp["refusal"], 72)):
            print("REFUSE: %s" % line if i == 0 else "        %s" % line)
        print("")
        print("  READ AND EDIT IT THERE, not here — the entry this run wrote, from its own")
        print("  header to the end of the file, which is the shape `resume` already prints:")
        print("    sed -n '/%s/,$p' %s" % (stamp.replace("/", "\\/"), HANDOFF_LOG))
        return 1

    if args.json:
        print(json.dumps({"recorded": wrote, "log": log, "entry": text, "kind": kind,
                          "asserted_no_open_pr": asserted_no_pr,
                          "state": state_msg, "error": err, "checkpoint": cp}, indent=2))
        return 0 if wrote else 2
    if err:
        print("PARTIAL: %s" % err)
    print("PAUSED — appended to %s" % log)
    print(text.rstrip("\n"))
    if state_msg:
        print("")
        for i, line in enumerate(_wrap("state: " + state_msg, 74)):
            print("  %s" % line if i == 0 else "         %s" % line)
    print("")
    for prob in cp["problems"]:
        for i, line in enumerate(_wrap(prob, 72)):
            print("CHECKPOINT: %s" % line if i == 0 else "            %s" % line)
    if cp["pushed"]:
        for line in _wrap(
                "CHECKPOINT PUSHED — %s at %s, carrying %s. It is NOT canon and carries no "
                "verdict: nothing merges it, the gate never reads it, and `main` is still the "
                "only thing that says what landed. A hand on another machine is warned about it "
                "by `resume`, which applies nothing. Your own HEAD did not move, your index was "
                "not touched, and those files are still dirty for the next landing to stage."
                % (cp["ref"], cp["commit"][:12], " and ".join(cp["paths"])), 74):
            print("  %s" % line)
        print("")
    # WHAT STAYS ON THIS MACHINE — the founder's ruling 22 of 2026-09-13.
    # A pause is not a transfer of the work, only of the record. Said here,
    # at the moment of handing over, because the hand reading the paste on the
    # other machine cannot see any of it and will assume it has everything.
    # THE COUNT IS WHAT DOES NOT TRAVEL: every changed path in the tree as it
    # stands now, less what origin's checkpoint carries. Pushed, that is the three
    # files this pause just sent. Not pushed, origin still holds the checkpoint
    # this hand pushed LAST, and a file that is byte for byte what it holds does
    # travel — its remote-tracking ref is read, not fetched: git moves it on a
    # push that succeeds and leaves it on one that fails. Every comparison here is
    # an object id against `git hash-object` of the file in the tree, with no index
    # in it: `git diff <ref> -- <path>` reads through the index and calls an
    # untracked file the ref does not hold equal, and `git status` does not list a
    # file the index hides (`--skip-worktree`, `--assume-unchanged`) or a record
    # file it ignores. So those files are compared with HEAD directly. The tree is
    # read again here because this pause has written to it since the first read.
    w._cache.pop("porcelain", None)
    rows_now, _perr = w.porcelain
    changed = set(_porcelain_path(r) for r in (rows_now or []))
    carried = set(cp["paths"]) if cp["pushed"] else set()
    last = "refs/remotes/origin/checkpoint/" + checkpoint_name(h)

    def _object_id(spec):
        rc, out, _err = w.git("rev-parse", "-q", "--verify", spec)
        return out.strip() if rc == 0 else None

    def _tree_id(p):
        if not os.path.isfile(os.path.join(w.repo, p)):
            return None
        rc, out, _err = w.git("hash-object", "--", p)
        return out.strip() if rc == 0 else None

    rc_v, listed, _ev = w.git("ls-files", "-v", "-z")
    hidden = [e[2:] for e in (listed.split("\0") if rc_v == 0 else [])
              if e[2:] and (e[:1] == "S" or e[:1].islower())]
    # A SPARSE CHECKOUT leaves every path outside its cone skip-worktree and
    # absent on purpose. That is not a deletion, and nothing is lost by it.
    rc_sp, sp, _esp = w.git("config", "--bool", "core.sparseCheckout")
    sparse_out = (set(e[2:] for e in listed.split("\0") if e[2:] and e[:1] in ("S", "s"))
                  if rc_v == 0 and rc_sp == 0 and sp.strip() == "true" else set())
    record = set(checkpoint_paths(w))
    for p in set(hidden) | record:
        here = _tree_id(p)
        if here != _object_id("HEAD:%s" % p) and (here or (p in hidden
                                                          and p not in sparse_out)):
            changed.add(p)
        if (p in record and here and not cp["pushed"]
                and here == _object_id("%s:%s" % (last, p))):
            carried.add(p)
    dirty = len(changed - carried)
    unpushed = _unpushed_branches(w)
    if dirty or unpushed:
        # EACH HALF SPEAKS ONLY WHEN IT FIRED. The two guards below are
        # independent, so a tree that is merely dirty is never told about a
        # branch that does not exist — a false sentence inside the one warning
        # whose entire job is to be accurate about what is lost.
        says, why = [], []
        if dirty:
            says.append("the working tree is DIRTY — %d path(s) whose changes no pushed "
                        "commit carries" % dirty)
            why.append("the checkpoint this pause just wrote carries the three record "
                       "files and nothing else, so uncommitted work reaches no other "
                       "machine" if cp["pushed"] else
                       "this pause pushed no checkpoint, so none of that work reaches "
                       "another machine")
        if unpushed:
            says.append("%d branch(es) carry commits no remote has (%s)"
                        % (len(unpushed), ", ".join(unpushed[:5])))
            why.append("a commit no remote has lives on this disk alone, and a disk "
                       "failure erases it")
        print("")
        for line in _wrap(
                "WHAT DOES NOT TRAVEL, AND IS THEREFORE A DECISION YOU ARE MAKING RIGHT "
                "NOW: %s. Because %s. SO HANDING OVER IS A DECISION TO FINISH THAT WORK "
                "HERE OR TO ABANDON IT. There is no third outcome, and the other "
                "machine receives none of that work. Land it, push the branch, or say "
                "in the note above, in words, that you are leaving it and what it was."
                % ("; and ".join(says), "; and ".join(why)), 74):
            print("  %s" % line)
    print("")
    print("  WHAT THE NEXT HAND NEEDS, in one paste. `resume` PRINTS THE ENTRY ABOVE —")
    print("  it reads %s, it does not walk past it:" % HANDOFF_LOG)
    # THE CLONE URL AND THE COMMIT, NEVER THIS MACHINE'S PATH. A paste opening
    # with `cd` and somebody's home directory can be run on exactly one machine
    # — the one that printed it, which is the one machine that does not need it.
    # The remote and the tip are read from this repository instead.
    # (This comment may not carry an example of the shape it forbids:
    # `test_session_tool.py::test_no_absolute_machine_path_survives_in_the_tool`
    # scans this whole file, comments included.)
    print("    git clone %s platform && cd platform" % _origin_url(w))
    print("    git checkout %s    # the tip this pause was taken at"
          % w.head["short"])
    print("    python3 tools/session.py resume --harness <their harness>")
    print("")
    for line in _wrap(
            "That commit is what the other machine can actually reach. If it is not on "
            "origin yet, push it first — a paste naming a commit nobody else has is the "
            "same dead end as a paste naming a path nobody else has.", 74):
        print("  %s" % line)
    return 0 if wrote else 2


def _origin_url(w):
    """`origin`'s fetch URL, or a plain statement that there is none.

    ponytail: `git remote get-url` and no parsing. A URL this program rewrote
    into some canonical form would be a second answer to a question git already
    answers, and the paste is meant to be run verbatim."""
    rc, out, _err = w.git("remote", "get-url", "origin")
    if rc or not out.strip():
        return "<THIS MACHINE HAS NO `origin` REMOTE — nothing here can be cloned>"
    return out.strip()


def _unpushed_branches(w):
    """Local branches carrying a commit no remote-tracking ref has.

    THE READING IS THE FOUNDER'S OWN, from ruling 17 of 2026-09-12: *"`git log
    --branches --not --remotes` is now empty: no commit in this repository
    exists only on one machine."* Asked per branch, so the warning can name
    which ones.

    NOT `%(upstream:track)`, which is wrong twice in one line: it prints EMPTY
    both for a branch in sync and for a branch with no upstream at all, so
    reading it alone reports every healthy branch as unpushed; and a branch
    pushed by explicit refspec — which is how `travel_checkpoint` pushes a
    checkpoint — gets
    no upstream set, so reading it alone names that branch as stranded.

    ponytail: one `rev-list -1` per local branch. Branch counts here are tens,
    and this reads only refs already on disk — no fetch, so a pause stays cheap
    and works offline. The ceiling that buys: a branch pushed from ANOTHER
    machine since this one last fetched still reads as unpushed. Over-warning
    is the safe direction for a sentence whose job is to stop work being
    abandoned.
    """
    rc, out, _err = w.git("for-each-ref", "--format=%(refname:short)", "refs/heads")
    if rc:
        return []
    names = []
    for name in (out or "").split("\n"):
        name = name.strip()
        if not name:
            continue
        rc2, only, _e = w.git("rev-list", "-1", name, "--not", "--remotes")
        if rc2 == 0 and only.strip():
            names.append(name)
    return names


def entry_kinds(entries):
    """`8 landing, 1 resume` — a run of entries counted BY TYPE, in LOG_TYPES
    order, with every type outside that set NAMED rather than counted silently.

    This is what `landing` in LOG_TYPES buys. Without it this reader can say
    "8 entries" and never "8 landings", and "eight landings" is the phrase that
    tells a resuming hand its checkpoint is stale; "eight entries" is not."""
    counts = {}
    for e in entries:
        counts[e["type"]] = counts.get(e["type"], 0) + 1
    out = ["%d %s" % (counts[k], k) for k in LOG_TYPES if k in counts]
    out += ["%d of a type this program does not recognise (`%s`)" % (counts[k], k)
            for k in sorted(k for k in counts if k and k not in LOG_TYPES)]
    if None in counts:
        out.append("%d carrying no type field" % counts[None])
    return ", ".join(out)


def hours_since(stamp):
    """Hours from an entry's own ISO-8601 stamp to NOW, COMPUTED at the moment it
    is asked — never read off a filename, a header or a neighbouring entry.
    Returns None when the stamp will not parse, which is reported as unknown and
    is never guessed to be recent.

    The parse itself is `_stamp_dt`'s, so the staleness line and the checkpoint
    reader read a stamp the same way. Two readers of one format is one drift."""
    then = _stamp_dt(stamp)
    if then is None:
        return None
    return (datetime.datetime.now(datetime.timezone.utc) - then).total_seconds() / 3600.0


def resume_log_view(w):
    """(lines, payload) — the newest PAUSE entry, verbatim, and what came after.

    The newest PAUSE and not simply the newest entry: `resume` now writes an
    entry of its own, so the newest entry is very often a resume, and the note
    saying where the pen went down would be buried under the record of people
    picking it up."""
    log = read_log(w)
    payload = {"path": log["path"], "exists": log["exists"], "error": log["error"],
               "entries": len(log["entries"]), "newest_pause": None, "since": [],
               "stale": None}
    if not log["exists"]:
        return ([("NO HANDOFF LOG AT %s." % log["path"]),
                 "NO PAUSE HAS EVER BEEN RECORDED IN THIS TREE. There is nothing here that says "
                 "where the last hand put the pen down, by whom, or when. That is not the same "
                 "as a clean handoff — it is the absence of one.",
                 "Record one with:  python3 tools/session.py pause --note \"what was done\""],
                payload)
    if log["error"]:
        return (["THE HANDOFF LOG COULD NOT BE READ: %s" % log["error"]], payload)
    if not log["entries"]:
        return (["%s exists but carries NO ENTRY — no '## ' header in it. Nothing says where "
                 "the last hand stopped." % log["path"]], payload)

    pauses = [e for e in log["entries"] if e["type"] == "pause"]
    untyped = [e for e in log["entries"] if e["type"] is None]
    if pauses:
        entry = pauses[-1]
    else:
        entry = log["entries"][-1]
    at = log["entries"].index(entry)
    after = log["entries"][at + 1:]
    payload["newest_pause"] = {"header": entry["header"], "type": entry["type"],
                               "harness": entry["harness"], "stamp": entry["stamp"],
                               "body": "\n".join(entry["lines"]).strip("\n")}
    payload["since"] = [e["header"] for e in after]

    # STALENESS IS MEASURED HERE AND DISCLOSED BELOW, BEFORE THE ENTRY ITSELF.
    # `resume` refuses LOUDLY when a checkpoint is ABSENT and used to say nothing
    # whatever when it was STALE — and a stale checkpoint under a heading that
    # calls itself "the one thing in this program nobody can re-derive from the
    # tree" is worse than no checkpoint, because absence sends a hand looking and
    # staleness sends it acting. Measured on `main` at 2961a1f: the newest `pause`
    # was dated 2026-09-07, EIGHT LANDINGS and about ninety hours behind the
    # newest entry, and its own prose read "Nothing is half-made." The count of
    # entries since was printed — at the BOTTOM, under twenty-four lines of the
    # stale note — and the elapsed time was printed NOWHERE.
    #
    # WHAT IS SHOWN DOES NOT CHANGE, DELIBERATELY. This still selects the newest
    # `pause`, because that is what the heading promises and a heading whose
    # subject silently changes is the same defect wearing the opposite costume.
    # What changes is that the reader is told, first, what it is looking at.
    age = hours_since(entry["stamp"])
    payload["stale"] = {"is_newest": not after, "entries_since": len(after),
                        "kinds_since": entry_kinds(after) or None,
                        "hours_since": age, "stamp": entry["stamp"],
                        "newest_entry": log["entries"][-1]["header"]}

    lines = []
    if after:
        if age is None:
            elapsed = ("an unknown amount of time has passed since its own timestamp `%s`, "
                       "which this program could not parse and will not guess at" % entry["stamp"])
        elif age < 0:
            elapsed = ("its own timestamp is %.1f hours in the FUTURE of this machine's clock, "
                       "so no elapsed time can be stated" % -age)
        else:
            elapsed = ("%.1f hours have passed since its own timestamp%s"
                       % (age, "" if age < 48 else " (%.1f days)" % (age / 24.0)))
        lines += _wrap(
            "STALE — WHAT FOLLOWS IS NOT THE NEWEST ENTRY IN THIS LOG. %d entr%s (%s) %s been "
            "recorded after it, and %s. The newest entry is `%s`. Read that one whole before "
            "you act on anything below — this is a pause, not the last thing that happened."
            % (len(after), "y" if len(after) == 1 else "ies", entry_kinds(after),
               "has" if len(after) == 1 else "have", elapsed,
               log["entries"][-1]["header"][3:].strip()), 74)
        lines.append("")
    if not pauses:
        lines.append("NO ENTRY IN %s IS MARKED `pause`. What follows is the NEWEST ENTRY of any "
                     "kind, printed because it is the only thing there is — do not read it as a "
                     "pause record." % log["path"])
        lines.append("")
    if untyped:
        lines.append("(%d of the %d entries carry no `· pause|resume` type field at all — they "
                     "were written before the format was enforced, and this program will not "
                     "guess what they were.)" % (len(untyped), len(log["entries"])))
        lines.append("")
    body = [entry["header"]] + entry["lines"]
    while body and not body[-1].strip():
        body.pop()
    if len(body) > LOG_ENTRY_MAX_LINES:
        kept = body[:LOG_ENTRY_MAX_LINES]
        lines += kept
        lines.append("... %d MORE LINES OF THIS ENTRY WERE NOT PRINTED. Read it whole — the part "
                     "that gets cut is the part nobody re-derives:" % (len(body) - LOG_ENTRY_MAX_LINES))
        lines.append("    sed -n '/%s/,$p' %s" % (entry["stamp"].replace("/", "\\/"), HANDOFF_LOG))
    else:
        lines += body
    lines.append("")
    if after:
        lines.append("%d entr%s recorded AFTER it:" % (len(after), "y" if len(after) == 1 else "ies"))
        for e in after:
            lines.append("    %s" % e["header"])
    else:
        lines.append("Nothing has been recorded since.")
    return lines, payload


def cmd_resume(w, args):
    h = args.harness or w.harness["name"]
    log_lines, log_payload = resume_log_view(w)

    # THE ENTRY IS WRITTEN ON BOTH PATHS, FROM ONE CALL SITE, AND IT USED TO BE
    # WRITTEN ON NEITHER WHEN --json WAS SET: this function returned above the
    # append. So finding 11's cure — "resume writes no log entry" — reached the
    # prose path and stopped there, and every harness that WRAPS this tool rather
    # than reading it recorded nothing and could not tell. Measured on a
    # read-only clone: log unchanged, exit 0, and no field said so.
    #
    # Note what made that worse than plain silence. The payload already carried
    # `handoff_log`, which is the READ view — what the last pause said — and a
    # caller could easily take it for an answer to a question it does not answer.
    # `handoff_log_entry` is the WRITE, and it is a separate key for that reason.
    #
    # One call site, deliberately: this defect exists because the write was
    # reachable from one branch of two. The cost is that the RESUMED block below
    # now measures a tree this run has already added a line to — the log is a
    # DECLARED path, so it prints as declared and not as drift, and a second
    # write site is how the bug happened.
    nxt, _ = next_docket(w)
    entry = handoff_entry(w, h, "resume", [
        "- resumed in: %s (%s)" % (h, w.harness["how"]),
        "- next docket item: %s"
        % (("%s · %s (%s)" % (nxt.get("id"), nxt.get("title"), nxt.get("status")))
           if nxt else "UNKNOWN — no docket in the state file"),
        "- the pause this resumes: %s"
        % ((log_payload["newest_pause"] or {}).get("header") or "NONE RECORDED IN THIS TREE"),
    ])
    log, wrote, err = append_log(w, entry)
    written = {"written": wrote, "path": log, "header": entry[1], "error": err}

    if args.json:
        adapter = w.harness_adapter(h)
        # THE PROSE PATH GETS THIS THROUGH `cmd_status` BELOW, which returns
        # before it on this branch. Rendered once on either path, never twice.
        _, cp_payload = checkpoint_view(w)
        print(json.dumps({"harness": h, "adapter": adapter,
                          "handoff_log": log_payload,
                          "handoff_log_entry": written,
                          "checkpoints": cp_payload,
                          "hold": THREE_SENTENCES}, indent=2, default=str))
        # NOT an exit code. A clone that cannot be written to is not a fact about
        # the repository's health, and reddening on it would be finding 5 in a
        # new costume. `written: false` with a reason is what a caller acts on.
        return 0
    rc = cmd_status(w, args)
    print("")
    print("=" * 78)
    print("WHERE THE PEN WENT DOWN — the newest `pause` entry in %s, verbatim." % HANDOFF_LOG)
    print("This is the one thing in this program nobody can re-derive from the tree.")
    print("")
    for line in log_lines:
        print("  %s" % line if line else "")
    print("")
    print("=" * 78)
    adapter = w.harness_adapter(h)
    print("HARNESS: %s" % h)
    if adapter["text"] is not None:
        print("")
        print(adapter["text"])
    else:
        print("")
        for line in _wrap(adapter["why"], 74):
            print("  %s" % line)
    print("")
    print("=" * 78)
    print("HOLD THESE THREE FROM THE FIRST MINUTE:")
    for i, s in enumerate(THREE_SENTENCES, 1):
        for j, line in enumerate(_wrap(s, 72)):
            print("  %d. %s" % (i, line) if j == 0 else "     %s" % line)
    print("")
    # THE LOG'S OWN FORMAT MANDATES `<pause|resume>` AND ONLY PAUSES WERE EVER
    # WRITTEN, so the file's stated format and its actual contents disagreed and
    # pausing twice with no resume between was silent. A resume is a hand picking
    # the pen up; that is exactly what this file is for. The write itself happens
    # at the top of this function, on the path --json takes too; only the
    # confirmation is here, where a reader expects it.
    if wrote:
        print("Recorded in %s:  %s" % (HANDOFF_LOG, entry[1]))
    else:
        print("NOT RECORDED — %s. This resume is not in the log; the next hand will not see "
              "that you picked the pen up." % err)
    print("")
    print("Then STOP and wait for his word. He is present; his word comes first.")
    return rc


# ═════════════════════════════════════════════════════════════════════════════

def resolve_repo(explicit):
    """Returns (repo, how). `repo` is None when NOTHING resolved, and that is a
    REFUSAL, not a fallback — there is no default repository. The order is
    EXPLICIT BEFORE INFERRED: --repo, then $LIBRATION_SESSION_REPO, then this
    file's parent if that parent is a clone, then the git toplevel of the working
    directory. An environment variable is an instruction a hand gave; this file's
    location is a guess about where it was copied; an instruction outranks a
    guess. --help states this order and it is the order below."""
    if explicit:
        return os.path.abspath(os.path.expanduser(explicit)), "--repo on the command line"
    env = os.environ.get("LIBRATION_SESSION_REPO")
    if env:
        return (os.path.abspath(os.path.expanduser(env)),
                "$LIBRATION_SESSION_REPO=%s" % env)
    here = os.path.dirname(os.path.abspath(__file__))          # <repo>/tools
    parent = os.path.dirname(here)
    if os.path.isdir(os.path.join(parent, ".git")):            # landed at <repo>/tools/session.py
        return parent, "this file's parent %s is a git clone" % parent
    try:
        cwd = os.getcwd()
    except OSError:
        cwd = None                                             # the working directory was deleted
    if cwd:
        rc, out, _ = sh(["git", "rev-parse", "--show-toplevel"], cwd=cwd)
        if rc == 0 and out.strip():
            return out.strip(), "the git toplevel of the working directory %s" % cwd
    return None, (
        "BROKEN INSTRUMENT — no repository resolved, and this program will not "
        "guess one.\n"
        "  tried, in order:\n"
        "    1. --repo                        not given\n"
        "    2. $LIBRATION_SESSION_REPO       not set\n"
        "    3. this file's parent (%s)\n"
        "       is not a git clone\n"
        "    4. the git toplevel of %s\n"
        "       is not a git clone either\n"
        "  There is deliberately NO fifth step. A hardcoded fallback here once "
        "made this program\n"
        "  measure a repository nobody named, and reach GitHub about it, from a "
        "directory that was\n"
        "  not a clone. Pass --repo /path, or export LIBRATION_SESSION_REPO."
        % (parent, cwd or "<the working directory was deleted>"))


def build_parser():
    p = argparse.ArgumentParser(prog="session.py", description=__doc__.split("\n")[0],
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--repo", help="the repository. With no --repo: $LIBRATION_SESSION_REPO, "
                                  "else this file's parent if it is a clone, else the git toplevel "
                                  "of the working directory. There is NO further fallback: if none "
                                  "of those resolves, this program refuses with exit 2 rather than "
                                  "measuring a repository nobody named")
    p.add_argument("--work", help="the campaign working directory. With no --work: "
                                  "$LIBRATION_CAMPAIGN_DIR, else <repo>/evidence, else "
                                  "<state file's directory>/evidence, else pointers.campaign_dir "
                                  "from the state file, else <repo>/evidence named though absent")
    p.add_argument("--state", help="the state file (default: <repo>/session/STATE.toml)")
    p.add_argument("--harness", help="the harness you are in (default: detected from the "
                                     "environment). Some adapters have NO detection rule — "
                                     "`doctor` lists them and says why for each; for those you "
                                     "must pass this flag")
    p.add_argument("--json", action="store_true", help="machine-readable output")
    sub = p.add_subparsers(dest="cmd")
    for name, fn, helptext in (
            ("status", cmd_status, "where we are, what is next, what is in flight"),
            ("verify", cmd_verify, "every check; 0 clean, 1 drift, 2 broken instrument"),
            ("doctor", cmd_doctor, "what this machine and harness can and cannot do"),
            ("docket", cmd_docket, "the ordered work list with each item's status"),
            ("pause", cmd_pause, "record a handoff into session/HANDOFF_LOG.md and push it "
                                 "to a checkpoint ref"),
            ("resume", cmd_resume, "orientation for the harness you are in")):
        sp = sub.add_parser(name, help=helptext)
        sp.set_defaults(fn=fn)
        # SUPPRESS so a value given before the subcommand is not clobbered by the
        # subparser's own default. argparse writes both into one namespace.
        sp.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
        for opt in ("--repo", "--work", "--state", "--harness"):
            sp.add_argument(opt, default=argparse.SUPPRESS)
        if name == "verify":
            sp.add_argument("--selftest", action="store_true",
                            help="falsify twice and require red both times: (A) re-run every "
                                 "check family's predicate against a world built in a temp "
                                 "directory to be false; (B) overwrite one passing row's "
                                 "recorded boolean and require the report to turn red there "
                                 "and nowhere else. (A) covers the predicates; (B) covers the "
                                 "reporting pipeline; the output names what neither covers")
        if name == "pause":
            sp.add_argument("--note", default="",
                            help="what was done. It is written into session/HANDOFF_LOG.md and "
                                 "`resume` prints it back, verbatim, as the first thing after "
                                 "the RESUMED block")
            sp.add_argument("--in-flight", dest="in_flight", default="",
                            help="describe what is half-made; required to pause over a dirty "
                                 "tree or an open pull request. Needs --kind unless an open "
                                 "pull request settles it")
            sp.add_argument("--kind", choices=list(IN_FLIGHT_STATUSES[1:]),
                            help="what is in flight: %s. Written into in_flight.status. Only "
                                 "DERIVED without this flag when a pull request is open, which "
                                 "is a landing by definition; being on a branch settles nothing "
                                 "and is never guessed from" % ", ".join(IN_FLIGHT_STATUSES[1:]))
            sp.add_argument("--no-open-pr", dest="no_open_pr", action="store_true",
                            help="you have checked BY HAND that no pull request is open. Use it "
                                 "only when `gh` cannot answer; the log records it as YOUR "
                                 "assertion, never as a measurement, and a measurement that "
                                 "contradicts it refuses the pause")
            # PRE-WRAPPED. RawDescriptionHelpFormatter is the only formatter that
            # keeps the indented ref line below on a line of its own, and it wraps
            # nothing at all — so each paragraph is wrapped here at 76 by this file's
            # own `_wrap`, and the indented line is passed through untouched. An
            # unwrapped 700-character paragraph in the help text of a program whose
            # whole subject is what the next hand reads would be the one place this
            # file did not do what it tells everyone else to do.
            sp.epilog = "\n\n".join(
                para if para.startswith("    ") else "\n".join(_wrap(para, 76))
                for para in (
                    "THE CHECKPOINT (founder ruling 6 of 2026-09-12). After the three files "
                    "are written, `pause` runs the REPOSITORY'S OWN person-data guard "
                    "(packages/spine/pii.py, the same register the repo-wide source scan "
                    "reads) over the entry it just wrote, and REFUSES — exit 1, nothing "
                    "committed, nothing pushed, the files left on disk — if it finds any. "
                    "Clean, it commits those three files with git plumbing against a "
                    "TEMPORARY index, so this branch's HEAD does not move, its index is not "
                    "touched and the files stay dirty for the next landing to stage; then it "
                    "force-pushes that one commit to",

                    "    " + CHECKPOINT_PREFIX + "<harness>-<machine>",

                    "on origin — the --harness value and this machine's short hostname, both "
                    "lower-cased with every other run of characters collapsed to '-'. ONE REF "
                    "PER HARNESS PER MACHINE, so two machines never race on one name; two "
                    "sessions of one harness on one machine share a ref deliberately, because "
                    "they share the tree it copies. The push is forced because a checkpoint is "
                    "parented on HEAD and would be refused non-fast-forward after any landing; "
                    "the ref is unprotected by the ruling and can overwrite nothing but this "
                    "hand's own older copy.",

                    "A CHECKPOINT REF IS NOT CANON AND CARRIES NO VERDICT. Nothing merges it, "
                    "the gate never reads it, and `main` remains the only thing that says what "
                    "landed. `status` and `resume` fetch these refs and WARN when one carries a "
                    "handoff entry this tree has never seen, printing it WHOLE UP TO A "
                    + str(LOG_ENTRY_MAX_LINES) + "-LINE CAP (LOG_ENTRY_MAX_LINES) and, "
                    "above that, how many lines it did not print and the `git show` that "
                    "reads the rest — the same cap and the same disclosure `resume` "
                    "already applies to the local log — with the "
                    "`git checkout` that would apply it. They never apply it: that overwrites "
                    "three files in your tree, and that is a decision. A failed push, and a "
                    "guard that cannot be loaded, are REPORTED and are not refusals — the pause "
                    "itself stands and rides the next landing exactly as it did before this ref "
                    "existed."))
            sp.formatter_class = argparse.RawDescriptionHelpFormatter
    return p


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "cmd", None):
        parser.print_help()
        return 2
    if not hasattr(args, "selftest"):
        args.selftest = False
    repo, repo_how = resolve_repo(args.repo)
    if repo is None:
        print(repo_how, file=sys.stderr)
        return 2
    # None, not a path: World.work resolves the chain (evidence/ first) itself.
    # Passing a value here would short-circuit that.
    work = os.path.abspath(os.path.expanduser(args.work)) if getattr(args, "work", None) else None
    try:
        # --state IS A READ, AND ON `pause` A WRITE, AND IT WAS THE ONE PATH INTO
        # THIS PROGRAM THAT NO GUARD SAW. `guard_path`'s own docstring says
        # "Called by every reader"; it was not called here, so
        # `--state sheets/<file>` OPENED a file behind a §2.2 wall, echoed its
        # contents back to stdout inside a parse error, and would have written a
        # declaration into it on `pause`. Reproduced with a decoy on 2026-09-10.
        # Guarded HERE, before the World exists, so the refusal precedes the open
        # rather than following it; the RuntimeError it raises is the same one
        # every other wall refusal in this file raises, caught below, exit 2.
        # BOTH SPELLINGS OF THE STATE PATH ARE GUARDED, NOT ONLY THE OVERRIDE.
        # The sentence that stood here said the default "cannot be steered behind
        # a wall" and called the clone that could trip it hypothetical. It is not
        # hypothetical: `--repo <x>/sheets/clones/platform` steers the default
        # straight behind a wall, and on 2026-09-10 `pause --repo <a walled clone>
        # --in-flight ... --kind landing` REWROTE that clone's `session/STATE.toml`
        # at exit 0, while `status --repo` the same clone READ it and echoed a
        # decoy back on stdout. The state file is the object this guard exists to
        # protect and the flag that names it does not change that. Guarding the
        # default costs a legitimate run nothing — `guard_path` returns the
        # caller's own string object — and it puts the refusal before EVERY read
        # and EVERY write of the state file, under whichever flag it was named.
        state = guard_path(os.path.abspath(os.path.expanduser(args.state)) if args.state
                           else os.path.join(repo, "session", "STATE.toml"))
        w = World(repo, work, state, harness=args.harness)
        return args.fn(w, args)
    except BrokenPipeError:
        return 0
    except RuntimeError as exc:      # a wall refusal from guard_path
        print(str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
