#!/usr/bin/env python3
"""road/scan.py: the fast scan of a change for key shapes and home-directory paths, and how a text an
author chose is printed.

`KEYS` includes the shapes inherited from the landing tool (`tools/landing/scan.py`) and the harness vendor
formats documented below. Every changed path is scanned: its name, its contents when it is a plain file in the
tree, or its target (never followed) when it is a symbolic link (the net change, not each commit on the way to
it). A path with a control character in its name is itself a finding and is not opened. A home-directory finding
names the location and suggests a cure; the repository's own public macOS CI runner service account
(`/Users/libration-ci`, required by #657/#881/#916/#954 including `.github/workflows/runner-guest-jobs.yml`) is
the one non-personal macOS account path excluded from home-directory findings. The position in the list of
changed paths identifies unreadable files, unreadable link targets, and file names containing home-directory
paths; key shapes in other path labels are redacted in place.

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
# Punctuation can delimit a path unless it continues an ordinary path component or separator.
# Consume the route separator after a bracketed URL authority, where the closing bracket is URL syntax.
# Exclude only the exact dedicated public CI runner service account under macOS `/Users/` (`/Users/libration-ci`).
PATH_START = re.compile(
    r"(?<![\w./\\~-])(?:"
    r"(?P<home>(?:(?i:file://(?:localhost)?)?/(?:Users/+(?!libration-ci(?![\w.-]))|home/+)"
    r"|(?:(?i:file://(?:localhost)?)/)?(?i:[a-z]:[\\/]+Users[\\/]+))\.*[\w-])"
    r"|//(?:[^@\s/?#]+@)?\[[^\s/\[\]]+\]/+)"
)
CONTROL = re.compile(r"[\x00-\x1f\x7f]")


def has_home_path(text):
    return any(match.lastgroup == "home" for match in PATH_START.finditer(text))


def shown(text, also="\\|`"):
    """An author-chosen text (a file name, a status's words) as it may be printed on one line of a job's output
    or summary. Text containing a home-directory path is redacted in full. Elsewhere key shapes are redacted in
    place. A control or unprintable character and every character of `also` (a backslash, a pipe, a backtick)
    become escapes, so the text can neither end its line, nor begin a line of its own with `::`, nor close a
    table cell or a code span; an angle bracket is an escape too, so that no HTML of an author's renders in a
    job's summary (#959, line B: `<a href=...>the founder</a>`). The runner reads its older
    `##[name key=value;]data` form anywhere in a line, so the second `#` in `##[` becomes an escape."""
    text = str(text)
    if has_home_path(text):
        return "[redacted home-directory path]"
    text = KEYS.sub("[redacted]", text)
    out = "".join(c if c.isprintable() and c not in also and c not in "<>" else
                  f"\\x{ord(c):02x}" if ord(c) < 256 else f"\\u{ord(c):04x}" if ord(c) < 65536 else f"\\U{ord(c):08x}"
                  for c in text)
    return out.replace("##[", "#\\x23[")


def scan_text(label, text):
    """Report each finding by class and line number without the matched value."""
    found = []
    for i, line in enumerate(text.split("\n"), 1):
        if KEYS.search(line):
            found.append(f"key shape at {label}:{i}")
        if has_home_path(line):
            found.append(f"home-directory path at {label}:{i} (use a relative path or an environment variable)")
    return found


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
        if has_home_path(path):
            file_label = name_label = f"changed path {k} of {len(changes)}"
        else:
            file_label = KEYS.sub("[redacted]", path)
            name_label = repr(file_label)
        found += scan_text(f"the name of {name_label}", path)
        full = os.path.join(tree, path)
        if status[:1] != "D":
            if os.path.islink(full):
                try:
                    target = os.readlink(full)
                except OSError:
                    found.append(f"could not read link target (changed path {k} of {len(changes)})")
                else:
                    if CONTROL.search(target):
                        found.append(f"control character in the link target of {name_label}")
                    found += scan_text(f"the link target of {name_label}", target)
            elif os.path.isfile(full):
                try:
                    with open(full, encoding="utf-8", errors="replace") as fh:
                        contents = fh.read()
                except OSError:
                    found.append(f"could not read file contents (changed path {k} of {len(changes)})")
                else:
                    found += scan_text(file_label, contents)
    for k, message in enumerate(messages, 1):
        found += scan_text(f"commit message {k}", message)
    return found
