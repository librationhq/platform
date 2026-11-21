#!/usr/bin/env python3
"""road/scan.py: the scan of a change for key shapes (a fast check; called by road/check-fast), and how a text an
author chose is printed.

`KEYS` includes the shapes inherited from the landing tool and the harness vendor formats documented below.
Every changed path is scanned: its name, and its contents when it is a plain file in the tree (the net change,
not each commit on the way to it). A path with a control character in its name is itself a finding and is not
opened. A key shape is reported by location, with any matched value in the file name redacted.

ONE kind of path is not opened and not tested: one the CALLER says is the founder's own (`his`; road/check-fast
passes the path map's answer, class WALL-FOUNDER). Nothing here decides that from a name: a folder that only looks
like one of his is scanned like any other.
Standard library only; runs on Python 3.12."""
import os
import re

KEYS = re.compile(
    r"AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----|gh[pousr]_[A-Za-z0-9]{30,}"
    r"|xox[abpr]-[A-Za-z0-9-]{10,}|sk-[A-Za-z0-9]{32,}|AIza[0-9A-Za-z_-]{35}"
    # See the openai-api-key, anthropic-api-key, and anthropic-admin-api-key rules in Gitleaks v8.30.0.
    # TruffleHog's OpenAI detector (4ef51f69) also recognizes the service account prefix sk-service-.
    r"|sk-(?:proj|svcacct|service|admin)-(?:[A-Za-z0-9_-]{74}|[A-Za-z0-9_-]{58})"
    r"T3BlbkFJ(?:[A-Za-z0-9_-]{74}|[A-Za-z0-9_-]{58})(?![A-Za-z0-9_-])"
    r"|sk-ant-(?:api03|admin01)-[A-Za-z0-9_-]{93}AA(?![A-Za-z0-9_-])"
    # OpenClaw's validateAnthropicSetupToken (b8b06c48) uses this prefix and an 80-character minimum.
    r"|sk-ant-oat01-[A-Za-z0-9_-]{67,}"
)
CONTROL = re.compile(r"[\x00-\x1f\x7f]")


def shown(text, also="\\|`"):
    """An author-chosen text (a file name, a status's words) as it may be printed on one line of a job's output
    or summary. Key shapes are redacted. A control or unprintable character and every character of `also` (a
    backslash, a pipe, a backtick) become escapes, so the text can neither end its line, nor begin a line of
    its own with `::`, nor close a table cell or a code span. The runner reads `##[name key=value;]data`
    anywhere in a line, so the second `#` in `##[` becomes an escape."""
    text = KEYS.sub("[redacted]", str(text))
    out = "".join(c if c.isprintable() and c not in also else
                  f"\\x{ord(c):02x}" if ord(c) < 256 else f"\\u{ord(c):04x}" if ord(c) < 65536 else f"\\U{ord(c):08x}"
                  for c in text)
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
        redacted = KEYS.sub("[redacted]", path)
        if redacted != path:
            found.append(f"key shape at the name of {redacted!r}:1")
        full = os.path.join(tree, path)
        if status[:1] != "D" and os.path.isfile(full) and not os.path.islink(full):
            with open(full, encoding="utf-8", errors="replace") as fh:
                found += scan_text(redacted, fh.read())
    for k, message in enumerate(messages, 1):
        found += scan_text(f"commit message {k}", message)
    return found
