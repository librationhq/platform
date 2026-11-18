#!/usr/bin/env python3
"""road/scan.py: the scan of a change for key shapes and for walled paths (a fast check; called by road/check-fast).

Two rules carried over from the landing tool's disclosure scan (`tools/landing/scan.py`, `tools/landing/__init__.py`),
which leaves the tree: the key and secret shapes (`KEYS`) and the founder's walled paths (`WALLED`), with how that
scan read them: a path is tested whole and in the parts a control character splits it into; a path holding a
control character is itself a finding; a finding never shows a matched span or a walled path's name (a walled
path is named by its place in the list, a key shape by file and line number).
One change from the copy: WALLED is read in any letter case, as the path map reads its wall rules, because the
code-owner file cannot (GitHub reads it with exact case).

A walled path is never opened: only its name is tested. Content is read from the tree as it stands, for the
changed files that exist as plain files; it reads the net change, not each commit on the way to it.
Standard library only; runs on Python 3.12."""
import os
import re

KEYS = re.compile(r"AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----|gh[pousr]_[A-Za-z0-9]{30,}"
                  r"|xox[abpr]-[A-Za-z0-9-]{10,}|sk-[A-Za-z0-9]{32,}|AIza[0-9A-Za-z_-]{35}")
WALLED = re.compile(r"(^|/)sheets/|exchange/founder-lane/|exchange/sealed-lane/|DOSSIER"
                    r"|crucible/ANSWERS|(^|/)\.env", re.IGNORECASE)
CONTROL = re.compile(r"[\x00-\x1f\x7f]")


def shown(text, also="\\|`"):
    """An author-chosen text (a file name, a status's words) as it may be printed on one line of a job's output
    or summary: a control or unprintable character and every character of `also` (a backslash, a pipe, a
    backtick) become escapes, so the text can neither end its line, nor begin a line of its own with `::`, nor
    close a table cell or a code span."""
    return "".join(c if c.isprintable() and c not in also else
                   f"\\x{ord(c):02x}" if ord(c) < 256 else f"\\u{ord(c):04x}" if ord(c) < 65536 else f"\\U{ord(c):08x}"
                   for c in str(text))


def walled(path):
    return any(WALLED.search(part) for part in CONTROL.split(path))


def scan_text(label, text):
    """-> findings `key shape at <label>:<line>`; the span is never shown."""
    return [f"key shape at {label}:{i}" for i, line in enumerate(text.split("\n"), 1) if KEYS.search(line)]


def scan_change(tree, changes, messages=()):
    """changes: (status, path) of the change; messages: its commit messages. -> the findings, [] when clean."""
    found = []
    for k, (status, path) in enumerate(changes, 1):
        if walled(path):
            found.append(f"walled path (changed path {k} of {len(changes)}, status {status})")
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
