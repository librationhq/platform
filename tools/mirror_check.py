#!/usr/bin/env python3
"""Enforce the CLAUDE.md / AGENTS.md mirror (founder ruling 4, 2026-09-05).

The two files are one canonical body plus exactly one marked harness-specific
block each. This module strips the marked block from both and requires the
remainders to be byte-identical, and requires the marker structure itself to be
well formed -- a mirror whose fence has drifted is not a mirror.

Fold into `tools/session.py verify` as:

    from mirror_check import verify_mirror
    failures = verify_mirror(repo_root)      # [] means the mirror holds

`check_mirror(claude_text, agents_text)` is the pure function if you would
rather do your own file reading. Both return a list of human-readable failure
strings; an empty list is a pass.

Run this file directly to execute its own tests.
"""

import re
from pathlib import Path

# ASCII only, on purpose: greppable by sed/grep/awk, unambiguous in a diff, and
# safe in every editor. A markdown heading rather than an HTML comment, because
# Claude Code strips block-level HTML comments from CLAUDE.md before injecting
# it into context -- a fence one of the two harnesses cannot see is not a fence.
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


# --------------------------------------------------------------------------
# tests

_SHARED_HEAD = "# THE DOOR TO THE LIBRATION AI PLATFORM REPO\n\nMirrored pair.\n"
_SHARED_TAIL = "\n## THE LAWS\n\n1. The vault is READABLE in full.\n"


def _doc(label, block="details.", head=_SHARED_HEAD, tail=_SHARED_TAIL,
         guard=None, end=END_LINE):
    guard = GUARD.format(label=label) if guard is None else guard
    return (f"{head}\n## HARNESS BLOCK: {label} ONLY\n{guard}\n{block}\n"
            f"{end}\n{tail}")


def _selftest():
    good_c = _doc("CLAUDE CODE", "Claude Code does not read AGENTS.md.")
    good_a = _doc("CODEX", "Codex does not read CLAUDE.md.")

    assert check_mirror(good_c, good_a) == [], check_mirror(good_c, good_a)

    def fails_with(c, a, needle):
        f = check_mirror(c, a)
        assert f, f"expected a failure mentioning {needle!r}, got a clean pass"
        joined = "\n".join(f)
        assert needle in joined, f"expected {needle!r} in:\n{joined}"

    # A check that cannot fail is not a check: mutate one byte of a body that
    # has just passed, and require it to turn red.
    fails_with(good_c, good_a.replace("READABLE", "readable"),
               "the shared body differs on 1 line(s)")
    # A line added to only one side.
    fails_with(good_c, good_a + "\nan unmirrored afterthought\n",
               "the shared body differs")
    # Marker structure itself.
    fails_with(good_c, _doc("CODEX", end="## END OF HARNESS BLOCK"),
               "expected exactly one line '## END HARNESS BLOCK'")
    fails_with(good_c + "\n## HARNESS BLOCK: EXTRA ONLY\n", good_a,
               "found 2")
    fails_with(_doc("CODEX"), good_a, "the same harness block label")
    fails_with(_doc("CLAUDE CODE", head=_SHARED_HEAD + "\nextra line\n"), good_a,
               "sits at a different place")
    fails_with(_doc("CLAUDE CODE", guard="*ignore me*"), good_a,
               "must be exactly")
    # End marker before the start marker.
    fails_with(END_LINE + "\n## HARNESS BLOCK: CLAUDE CODE ONLY\n", good_a,
               "does not follow the start marker")
    # A missing file is a failure, not a crash.
    assert any("not found" in s for s in verify_mirror("/nonexistent-mirror-dir"))

    # Define what you count: 1 clean-pass case + 8 falsification cases (each
    # required to turn red for a named reason) + 1 missing-file case = 10.
    print("mirror_check: 10 of 10 pass "
          "(1 clean pass, 8 falsifications, 1 missing file)")


if __name__ == "__main__":
    _selftest()
