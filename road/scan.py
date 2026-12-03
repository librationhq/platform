#!/usr/bin/env python3
"""road/scan.py: the scan of a change for key shapes (a fast check; called by road/check-fast), and how a text an
author chose is printed.

The key and secret shapes (`KEYS`) are the landing tool's disclosure scan's (`tools/landing/scan.py`), which
leaves the tree. Every changed path is scanned: its name, and its contents when it is a plain file in the tree
(the net change, not each commit on the way to it). A path with a control character in its name is itself a
finding and is not opened. A finding never shows a matched span: a key shape is named by file and line number.

ONE kind of path is not opened and not tested: one the CALLER says is the founder's own (`his`; road/check-fast
passes the path map's answer, class WALL-FOUNDER). Nothing here decides that from a name: a folder that only looks
like one of his is scanned like any other.
Standard library only; runs on Python 3.12."""
import argparse
import os
import re
import subprocess
import sys

KEYS = re.compile(r"AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----|gh[pousr]_[A-Za-z0-9]{30,}"
                  r"|xox[abpr]-[A-Za-z0-9-]{10,}|sk-[A-Za-z0-9]{32,}|AIza[0-9A-Za-z_-]{35}")
CONTROL = re.compile(r"[\x00-\x1f\x7f]")


def shown(text, also="\\|`"):
    """An author-chosen text (a file name, a status's words) as it may be printed on one line of a job's output
    or summary: a control or unprintable character and every character of `also` (a backslash, a pipe, a
    backtick) become escapes, so the text can neither end its line, nor begin a line of its own with `::`, nor
    close a table cell or a code span; an angle bracket is an escape too, so that no HTML of an author's renders in
    a job's summary (#959, line B: `<a href=...>the founder</a>`). And it never holds `##[`: the runner reads its older command form
    `##[name key=value;]data` ANYWHERE in a line, so the second `#` of those three characters becomes an escape."""
    out = "".join(c if c.isprintable() and c not in also and c not in "<>" else
                  f"\\x{ord(c):02x}" if ord(c) < 256 else f"\\u{ord(c):04x}" if ord(c) < 65536 else f"\\U{ord(c):08x}"
                  for c in str(text))
    return out.replace("##[", "#\\x23[")


def scan_text(label, text):
    """-> findings `key shape at <label>:<line>`; the span is never shown."""
    return [f"key shape at {label}:{i}" for i, line in enumerate(text.split("\n"), 1) if KEYS.search(line)]


def scan_change(tree, changes, messages=(), his=lambda path: False):
    """changes: (status, path) of the change; messages: its commit messages; his(path): the caller's word that a
    path is the founder's own, the ONLY paths left unopened and untested. -> the findings, [] when clean."""
    found = []
    for k, (status, path) in enumerate(changes, 1):
        if his(path):
            continue
        if CONTROL.search(path):
            found.append(f"control character in a path name (changed path {k} of {len(changes)})")
            continue
        found += scan_text(f"the name of {path!r}", path)
        full = os.path.join(tree, path)
        if status[:1] != "D" and os.path.isfile(full) and not os.path.islink(full):
            with open(full, encoding="utf-8", errors="replace") as fh:
                found += scan_text(path, fh.read())
    for k, message in enumerate(messages, 1):
        found += scan_text(f"commit message {k}", message)
    return found


def _read_changes(path):
    if path == "-":
        raw = sys.stdin.read()
    else:
        with open(path, encoding="utf-8", errors="surrogateescape") as fh:
            raw = fh.read()
    changes = []
    for i, line in enumerate(raw.splitlines(), 1):
        if not line:
            continue
        parts = line.split("\t")
        if len(parts) < 2 or not parts[0] or not parts[1]:
            raise ValueError(f"{path}:{i}: expected <status>\\t<path>")
        changes.append((parts[0], parts[1]))
    return changes


def _git_changes(tree, base):
    def git(*args):
        return subprocess.run(["git", "-C", tree, *args], capture_output=True)

    rev = git("rev-parse", "--verify", "--quiet", "--end-of-options", f"{base}^{{commit}}")
    if rev.returncode != 0:
        raise ValueError(f"base commit not found in {shown(tree)}: {shown(base)}")
    against = rev.stdout.decode().strip()
    mb = git("merge-base", against, "HEAD")
    start = mb.stdout.decode().strip()
    if mb.returncode != 0 or not start:
        raise ValueError(f"no merge base between {shown(base)} and HEAD")
    tracked = git("diff", "--name-status", "--no-renames", "-z", start)
    if tracked.returncode != 0:
        raise ValueError("git diff failed")
    tok = tracked.stdout.split(b"\0")
    changes = [(tok[i].decode("ascii", "replace"), os.fsdecode(tok[i + 1])) for i in range(0, len(tok) - 1, 2)]
    untracked = git("ls-files", "--others", "--exclude-standard", "-z")
    if untracked.returncode != 0:
        raise ValueError("git ls-files failed")
    changes += [("A", os.fsdecode(p)) for p in untracked.stdout.split(b"\0") if p]
    raw_msgs = git("log", "--format=%B%x00", f"{start}..HEAD")
    if raw_msgs.returncode != 0:
        raise ValueError("git log failed")
    messages = [m for m in raw_msgs.stdout.decode("utf-8", "replace").split("\0") if m.strip()]
    return changes, messages


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--tree", help="tree or repository root to scan")
    ap.add_argument("--base", help="base commit to diff against (requires --tree)")
    ap.add_argument("--changes", help="TSV file of `<status>\\t<path>` lines (requires --tree; '-' for stdin)")
    ap.add_argument("--message", action="append", default=[], help="commit message text to scan")
    ap.add_argument("paths", nargs="*", help="file path(s) to scan")
    a = ap.parse_args(argv)

    if not a.tree and not a.base and not a.changes and not a.paths and not a.message:
        ap.error("give --tree with --base or --changes, --message, or one or more file paths")
    if (a.base or a.changes) and not a.tree:
        ap.error("--base and --changes require --tree")
    if a.base and a.changes:
        ap.error("use either --base or --changes, not both")

    try:
        if a.tree:
            if not os.path.isdir(a.tree):
                raise ValueError(f"tree directory does not exist: {shown(a.tree)}")
            if a.paths and (a.base or a.changes):
                ap.error("do not pass positional paths together with --base or --changes")
            if not a.base and not a.changes and not a.paths:
                ap.error("--tree requires --base, --changes, or one or more paths")
            if a.base:
                changes, git_msgs = _git_changes(a.tree, a.base)
            elif a.changes:
                changes, git_msgs = _read_changes(a.changes), []
            else:
                changes, git_msgs = [], []
                tree_real = os.path.realpath(a.tree)
                for p in a.paths:
                    if CONTROL.search(p):
                        changes.append(("A", p))
                        continue
                    if os.path.isabs(p):
                        raise ValueError(f"path under --tree must be relative: {shown(p)}")
                    full = os.path.join(a.tree, p)
                    if not os.path.lexists(full) or os.path.isdir(full):
                        raise ValueError(f"not a file under --tree: {shown(p)}")
                    if not os.path.islink(full):
                        real = os.path.realpath(full)
                        if real != tree_real and not real.startswith(tree_real + os.sep):
                            raise ValueError(f"path escapes --tree: {shown(p)}")
                    changes.append(("A", p))
            messages = list(git_msgs) + list(a.message)
            found = scan_change(a.tree, changes, messages)
            path_count, msg_count = len(changes), len(messages)
        else:
            found = []
            for k, p in enumerate(a.paths, 1):
                if CONTROL.search(p):
                    found.append(f"control character in a path name (path {k} of {len(a.paths)})")
                    continue
                if not os.path.lexists(p) or os.path.isdir(p):
                    raise ValueError(f"not a readable file: {shown(p)}")
                found += scan_text(f"the name of {p!r}", p)
                if os.path.isfile(p) and not os.path.islink(p):
                    with open(p, encoding="utf-8", errors="replace") as fh:
                        found += scan_text(p, fh.read())
            for k, m in enumerate(a.message, 1):
                found += scan_text(f"commit message {k}", m)
            path_count, msg_count = len(a.paths), len(a.message)
    except (OSError, ValueError) as exc:
        print(f"scan.py: {shown(str(exc), '')}", file=sys.stderr)
        return 2

    if found:
        for item in found:
            print(shown(item, ""))
        return 1
    print(f"scan: {path_count} path(s), {msg_count} message(s): clean")
    return 0


if __name__ == "__main__":
    sys.exit(main())
