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

HERE = os.path.dirname(os.path.abspath(__file__))
KEYS = re.compile(r"AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----|gh[pousr]_[A-Za-z0-9]{30,}"
                  r"|xox[abpr]-[A-Za-z0-9-]{10,}|sk-[A-Za-z0-9]{32,}|AIza[0-9A-Za-z_-]{35}")
CONTROL = re.compile(r"[\x00-\x1f\x7f]")


def _redact_keys(text):
    return KEYS.sub("<redacted>", str(text))


def _load_his():
    if HERE not in sys.path:
        sys.path.insert(0, HERE)
    import tier

    path_map = tier.load_map()
    return lambda path: tier.classify(path, path_map)[0] == "WALL-FOUNDER"


def _confine_tree_path(tree, tree_real, p, label, *, allow_symlink):
    safe_name = f"{label} (contains a key shape)" if KEYS.search(p) else shown(p)
    if os.path.isabs(p):
        raise ValueError(f"path under --tree must be relative: {safe_name}")
    norm = os.path.normpath(p)
    if norm in (".", "..") or norm.startswith(".." + os.sep):
        raise ValueError(f"path escapes --tree: {safe_name}")
    full = os.path.join(tree, p)
    if os.path.islink(full):
        if not allow_symlink:
            raise ValueError(f"not a regular file under --tree (symbolic link): {safe_name}")
        parent_real = os.path.realpath(os.path.dirname(full))
        if parent_real != tree_real and not parent_real.startswith(tree_real + os.sep):
            raise ValueError(f"path escapes --tree: {safe_name}")
        return
    if not allow_symlink and not os.path.isfile(full):
        raise ValueError(f"not a file under --tree: {safe_name}")
    real = os.path.realpath(full)
    if not real.startswith(tree_real + os.sep):
        raise ValueError(f"path escapes --tree: {safe_name}")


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


_STATUS = re.compile(r"[ACDMRTUXB][0-9]{0,3}\Z")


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
        has_key_name = bool(KEYS.search(path))
        if has_key_name:
            found.append(f"key shape in a path name (changed path {k} of {len(changes)})")
        full = os.path.join(tree, path)
        if status[:1] != "D" and os.path.isfile(full) and not os.path.islink(full):
            label = f"changed path {k} of {len(changes)}" if has_key_name else path
            with open(full, encoding="utf-8", errors="replace") as fh:
                found += scan_text(label, fh.read())
    for k, message in enumerate(messages, 1):
        found += scan_text(f"commit message {k}", message)
    return found


def _read_changes(path):
    if path == "-":
        raw = sys.stdin.read()
    else:
        with open(path, encoding="utf-8", errors="surrogateescape", newline="\n") as fh:
            raw = fh.read()
    changes = []
    for i, line in enumerate(raw.split("\n"), 1):
        if line.endswith("\r"):
            line = line[:-1]
        if not line:
            continue
        parts = line.split("\t")
        if len(parts) < 2 or not _STATUS.match(parts[0]) or not all(parts[1:]):
            raise ValueError(f"{path}:{i}: expected <status>\\t<path>")
        kind = parts[0][0]
        if kind in "RC":
            if len(parts) != 3:
                raise ValueError(f"{path}:{i}: rename/copy requires <status>\\t<old>\\t<new>")
            if kind == "R":
                changes.append(("D", parts[1]))
            changes.append(("A", parts[2]))
        elif len(parts) == 2 or (len(parts) == 4 and all(x.isdigit() or x == "-" for x in parts[2:])):
            changes.append((parts[0], parts[1]))
        else:
            raise ValueError(f"{path}:{i}: unexpected column count for status {shown(parts[0])}")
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

    for flag, val in (("--tree", a.tree), ("--base", a.base), ("--changes", a.changes)):
        if val is not None and not val.strip():
            ap.error(f"{flag} must not be empty")

    if a.tree is None and a.base is None and a.changes is None and not a.paths and not a.message:
        ap.error("give --tree with --base or --changes, --message, or one or more file paths")
    if (a.base is not None or a.changes is not None) and a.tree is None:
        ap.error("--base and --changes require --tree")
    if a.base is not None and a.changes is not None:
        ap.error("use either --base or --changes, not both")

    try:
        if a.tree is not None:
            if not os.path.isdir(a.tree):
                raise ValueError(f"tree directory does not exist: {shown(a.tree)}")
            if a.paths and (a.base is not None or a.changes is not None):
                ap.error("do not pass positional paths together with --base or --changes")
            if a.base is None and a.changes is None and not a.paths:
                ap.error("--tree requires --base, --changes, or one or more paths")
            tree_real = os.path.realpath(a.tree)
            if a.base is not None:
                changes, git_msgs = _git_changes(a.tree, a.base)
                his = _load_his()
            elif a.changes is not None:
                changes, git_msgs = _read_changes(a.changes), []
                for k, (_status, p) in enumerate(changes, 1):
                    if not CONTROL.search(p):
                        _confine_tree_path(a.tree, tree_real, p, f"changed path {k}", allow_symlink=True)
                his = _load_his()
            else:
                changes, git_msgs = [], []
                for k, p in enumerate(a.paths, 1):
                    if not p or not p.strip():
                        raise ValueError(f"path {k} must not be empty")
                    if not CONTROL.search(p):
                        _confine_tree_path(a.tree, tree_real, p, f"path {k}", allow_symlink=False)
                    changes.append(("A", p))
                his = lambda _path: False
            messages = list(git_msgs) + list(a.message)
            found = scan_change(a.tree, changes, messages, his)
            path_count, msg_count = len(changes), len(messages)
        else:
            found = []
            for k, p in enumerate(a.paths, 1):
                if not p or not p.strip():
                    raise ValueError(f"path {k} must not be empty")
                if CONTROL.search(p):
                    found.append(f"control character in a path name (path {k} of {len(a.paths)})")
                    continue
                has_key_name = bool(KEYS.search(p))
                safe_name = f"path {k} (contains a key shape)" if has_key_name else shown(p)
                if os.path.islink(p):
                    raise ValueError(f"not a regular file (symbolic link): {safe_name}")
                if not os.path.isfile(p):
                    raise ValueError(f"not a readable file: {safe_name}")
                if has_key_name:
                    found.append(f"key shape in a path name (path {k} of {len(a.paths)})")
                label = f"path {k} of {len(a.paths)}" if has_key_name else p
                with open(p, encoding="utf-8", errors="replace") as fh:
                    found += scan_text(label, fh.read())
            for k, m in enumerate(a.message, 1):
                found += scan_text(f"commit message {k}", m)
            path_count, msg_count = len(a.paths), len(a.message)
    except (OSError, ValueError) as exc:
        print(f"scan.py: {shown(_redact_keys(exc), '')}", file=sys.stderr)
        return 2

    if found:
        for item in found:
            print(shown(item, ""))
        return 1
    print(f"scan: {path_count} path(s), {msg_count} message(s): clean")
    return 0


if __name__ == "__main__":
    sys.exit(main())
