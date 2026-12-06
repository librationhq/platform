#!/usr/bin/env python3
"""road/scan.py: the fast scan of a change for key shapes and home-directory paths, and how a text an
author chose is printed.

The key and secret shapes (`KEYS`) are the landing tool's disclosure scan's (`tools/landing/scan.py`), which
leaves the tree. Every changed path is scanned: its name, its contents when it is a plain file in the tree, or
its target (never followed) when it is a symbolic link (the net change, not each commit on the way to it). A
path with a control character in its name is itself a finding and is not opened. A home-directory finding names
the location and suggests a cure; the repository's own public macOS CI runner service account
(`/Users/libration-ci`, required by #657/#881/#916/#954 including `.github/workflows/runner-guest-jobs.yml`) is
the one non-personal macOS account path excluded from home-directory findings. The position in the list of
changed paths identifies unreadable files, unreadable link targets, and file names containing home-directory
paths.

ONE kind of path is not opened and not tested: one the CALLER says is the founder's own (`his`; road/check-fast
passes the path map's answer, class WALL-FOUNDER). Nothing here decides that from a name: a folder that only looks
like one of his is scanned like any other.
Standard library only; runs on Python 3.12."""
import os
import re

KEYS = re.compile(r"AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----|gh[pousr]_[A-Za-z0-9]{30,}"
                  r"|xox[abpr]-[A-Za-z0-9-]{10,}|sk-[A-Za-z0-9]{32,}|AIza[0-9A-Za-z_-]{35}")
# Punctuation can delimit a path unless it continues an ordinary path component or separator.
# Consume the route separator after a bracketed URL authority, where the closing bracket is URL syntax.
# Exclude only the exact dedicated public CI runner service account under macOS `/Users/` (`/Users/libration-ci`)
# when not traversing out of it via `..`. All quantifiers are linear/possessive to avoid ReDoS.
_PSEP = r"/++(?:\./++)*+"
_WSEP = r"[\\/]++(?:\.[\\/]++)*+"
_FILE_AUTH = r"(?i:file://(?:localhost|127\.0\.0\.1|\[[0-9a-fA-F:.]++\])?)"
_POSIX_ROOT = rf"(?:{_FILE_AUTH}{_PSEP}|(?<!:)/{{2,}}+(?:\./++)*+|/(?:\./++)*+)"
_APFS_PREFIX = rf"(?i:System{_PSEP}Volumes{_PSEP}Data{_PSEP})"
_WSL_PREFIX = rf"(?i:mnt{_PSEP}[a-z]{_PSEP})"
_WIN_EXT = r"(?:[\\/]{2,}+[?.][\\/]++)?"
_USER = r"\.*+[\w-]"
_TILDE_USER = (
    r"~[A-Za-z][A-Za-z0-9._-]{0,31}+"
    rf"{_PSEP}(?:\.[\w.-]|[\w-]++(?:\.[A-Za-z]|/++[\w.-]))"
)
PATH_START = re.compile(
    r"(?<![\w./\\~-])(?:"
    r"(?P<runner>/Users/libration-ci(?![\w.-]))"
    rf"|(?P<home>"
    rf"{_POSIX_ROOT}(?:(?:{_APFS_PREFIX}|{_WSL_PREFIX})?(?i:users)|(?:{_APFS_PREFIX})?(?i:home)){_PSEP}{_USER}"
    rf"|{_APFS_PREFIX}(?i:users|home){_PSEP}{_USER}"
    rf"|(?:\.\.{_WSEP})++(?i:users|home){_WSEP}{_USER}"
    rf"|(?:{_FILE_AUTH}(?:[\\/]++(?:[?.][\\/]++)?)?(?i:[a-z][:|])|{_WIN_EXT}(?i:[a-z]:)){_WSEP}(?i:users){_WSEP}{_USER}"
    rf"|{_TILDE_USER}"
    r")"
    r"|(?i:(?!file:)[a-z][a-z0-9+.-]*+://)(?:[^@\s/?#]++@)?\[[^\s/\[\]]++\]/++"
    r")"
)
RUNNER_SUBPATH = re.compile(r'[^\s"\'<>|`]*+')
PARENT_SEG = re.compile(r"[\\/]++\.\.(?![\w.-])")
CONTROL = re.compile(r"[\x00-\x1f\x7f]")
_CI_RUNNER_ROOT = "/".join(("", "home", "runner"))
_CI_WORK_PREFIX = _CI_RUNNER_ROOT + "/work/"


def _mask_ci_workspace(text):
    """Mask the documented GitHub Actions Ubuntu checkout root inside diagnostic output
    (`shown()` only; never `scan_text`/`scan_change`) when it does not traverse out via `..`,
    so CI failure tracebacks stay readable without leaking personal paths."""
    if _CI_WORK_PREFIX not in text:
        return text
    out, pos, n = [], 0, len(text)
    while pos < n:
        idx = text.find(_CI_WORK_PREFIX, pos)
        if idx == -1:
            out.append(text[pos:])
            break
        out.append(text[pos:idx])
        after = idx + len(_CI_WORK_PREFIX)
        if idx > 0 and text[idx - 1] in ("'", '"'):
            q = text[idx - 1]
            q_pos = text.find(q, after)
            nl_pos = text.find("\n", after)
            end = n if q_pos == -1 else q_pos
            if nl_pos != -1 and nl_pos < end:
                end = nl_pos
            if q_pos != -1 and q_pos == end and q_pos + 1 < n and text[q_pos + 1] in "/\\":
                end = RUNNER_SUBPATH.match(text, q_pos + 1).end()
        else:
            end = RUNNER_SUBPATH.match(text, after).end()
        if PARENT_SEG.search(text, idx + len(_CI_RUNNER_ROOT), end):
            out.append(_CI_WORK_PREFIX)
        else:
            out.append("[ci-workspace]/")
        pos = after
    return "".join(out)


def has_home_path(text):
    checked_runner_until = 0
    for match in PATH_START.finditer(text):
        kind = match.lastgroup
        if kind == "home":
            return True
        if kind == "runner":
            end = match.end()
            if end < checked_runner_until:
                continue
            if match.start() > 0 and text[match.start() - 1] in ("'", '"'):
                q = text[match.start() - 1]
                q_pos = text.find(q, end)
                nl_pos = text.find("\n", end)
                scan_end = len(text) if q_pos == -1 else q_pos
                if nl_pos != -1 and nl_pos < scan_end:
                    scan_end = nl_pos
                if q_pos != -1 and q_pos == scan_end:
                    after_q = q_pos + 1
                    if after_q < len(text) and text[after_q] in "/\\":
                        scan_end = RUNNER_SUBPATH.match(text, after_q).end()
                    else:
                        scan_end = after_q
                if PARENT_SEG.search(text, end, scan_end):
                    return True
                checked_runner_until = scan_end
            elif end < len(text) and text[end] in "/\\":
                token_end = RUNNER_SUBPATH.match(text, end).end()
                if PARENT_SEG.search(text, end, token_end):
                    return True
                checked_runner_until = token_end
    return False


def shown(text, also="\\|`"):
    """An author-chosen text (a file name, a status's words) as it may be printed on one line of a job's output
    or summary. Text containing a home-directory path is redacted. A control or unprintable character and every
    character of `also` (a backslash, a pipe, a backtick) become escapes, so the text can neither end its line,
    nor begin a line of its own with `::`, nor close a table cell or a code span; an angle bracket is an escape
    too, so that no HTML of an author's renders in a job's summary (#959, line B: `<a href=...>the founder</a>`).
    And it never holds `##[`: the runner reads its older command form `##[name key=value;]data` ANYWHERE in a
    line, so the second `#` of those three characters becomes an escape."""
    text = str(text)
    masked = _mask_ci_workspace(text)
    if has_home_path(masked):
        return "[redacted home-directory path]"
    out = "".join(c if c.isprintable() and c not in also and c not in "<>" else
                  f"\\x{ord(c):02x}" if ord(c) < 256 else f"\\u{ord(c):04x}" if ord(c) < 65536 else f"\\U{ord(c):08x}"
                  for c in masked)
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
        file_label, name_label = path, repr(path)
        if has_home_path(path):
            file_label = name_label = f"changed path {k} of {len(changes)}"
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
