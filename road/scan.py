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
_FILE_AUTH = r"(?i:file://(?:[^/\s\"'<>|`\\]*+))"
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
    rf"|(?:(?:\.[\\/]++)*+\.\.{_WSEP})++(?i:users|home){_WSEP}{_USER}"
    rf"|(?:{_FILE_AUTH}[\\/]++(?:[?.][\\/]++)?|(?i:file://))(?i:[a-z][:|]){_WSEP}(?i:users){_WSEP}{_USER}"
    rf"|{_WIN_EXT}(?i:[a-z]:){_WSEP}(?i:users){_WSEP}{_USER}"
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

_SEG_EMPTY = 0
_SEG_DOT = 1
_SEG_DOTDOT = 2
_SEG_OTHER = 3
_QUOTE_PREFIX_STOP = frozenset(" \t\r\n\f\v\"'<>|`;,&()[]{}")
_UNQUOTED_STOP = frozenset("<>|`")
_DOTDOT_DELIM = frozenset(";)&]},:")
_UNQUOTED_PLAIN = re.compile(r'[^\s"\'<>|`\\/.;)&]},:]++')
_UNQUOTED_PLAIN_FAST = re.compile(r'[^\s"\'<>|`\\.;)&]},:]++')
_DQUOTE_PLAIN = re.compile(r'[^"\r\n\\/.]++')
_DQUOTE_PLAIN_FAST = re.compile(r'[^"\r\n\\.]++')
_SQUOTE_PLAIN = re.compile(r"[^'\r\n\\/.]++")
_SQUOTE_PLAIN_FAST = re.compile(r"[^'\r\n\\.]++")


def _opening_quote(text, idx, prev_idx, prev_q, prev_esc):
    """Find any shell quote (`\"` or `'`) opening the current word before `idx` (e.g. inside
    `\"HOME=/Users/...\"`, `\"--dir=/home/...\"`, or `\"/usr/bin:/Users/...\"`). Amortized O(N)
    across left-to-right matches by stopping at `prev_idx`."""
    j = idx - 1
    while j >= 0:
        if j == prev_idx:
            return prev_q, prev_esc
        ch = text[j]
        if ch in ("'", '"'):
            if ch == '"':
                bs = 0
                k = j - 1
                while k >= 0 and text[k] == "\\":
                    bs += 1
                    k -= 1
                return '"', (bs % 2 == 1)
            return "'", False
        if ch in _QUOTE_PREFIX_STOP or ch.isspace():
            return "", False
        j -= 1
    return "", False


def _has_parent_traversal(text, start, init_q, escaped_open, init_seg, safe_seen):
    """Scan the shell-word path continuation starting at `start` and return True if any effective
    segment (under POSIX shell quote/escape concatenation or Windows backslash splitting) is `..`.
    Bounded to O(N) total steps across all matches sharing `safe_seen`."""
    n = len(text)
    pos = start
    if init_q == '"':
        q_state = 3 if escaped_open else 1
    elif init_q == "'":
        q_state = 2
    else:
        q_state = 0
    p_seg = init_seg
    w_seg = init_seg

    while pos < n:
        if safe_seen is not None:
            bit = 1 << ((q_state << 4) | (p_seg << 2) | w_seg)
            prev_mask = safe_seen.get(pos, 0)
            if prev_mask & bit:
                return False
            safe_seen[pos] = prev_mask | bit

        ch = text[pos]
        if q_state == 0:
            if ch.isspace() or ch in _UNQUOTED_STOP:
                return p_seg == _SEG_DOTDOT or w_seg == _SEG_DOTDOT
            if ch == '"':
                q_state = 1
                pos += 1
            elif ch == "'":
                q_state = 2
                pos += 1
            elif ch == "/":
                if p_seg == _SEG_DOTDOT or w_seg == _SEG_DOTDOT:
                    return True
                if safe_seen is None:
                    m = _UNQUOTED_PLAIN_FAST.match(text, pos)
                    pos = m.end() if m is not None else pos + 1
                    seg = _SEG_EMPTY if text[pos - 1] == "/" else _SEG_OTHER
                    p_seg = seg
                    w_seg = seg
                else:
                    p_seg = _SEG_EMPTY
                    w_seg = _SEG_EMPTY
                    pos += 1
            elif ch == ".":
                p_seg = p_seg + 1 if p_seg < _SEG_OTHER else _SEG_OTHER
                w_seg = w_seg + 1 if w_seg < _SEG_OTHER else _SEG_OTHER
                pos += 1
            elif ch == "\\":
                if w_seg == _SEG_DOTDOT:
                    return True
                if pos + 1 >= n or text[pos + 1] in "\r\n":
                    return p_seg == _SEG_DOTDOT
                nxt = text[pos + 1]
                if nxt == "/":
                    if p_seg == _SEG_DOTDOT:
                        return True
                    p_seg = _SEG_EMPTY
                elif nxt == ".":
                    p_seg = p_seg + 1 if p_seg < _SEG_OTHER else _SEG_OTHER
                else:
                    p_seg = _SEG_OTHER
                if nxt in "/\\":
                    w_seg = _SEG_EMPTY
                elif nxt == ".":
                    w_seg = _SEG_DOT
                else:
                    w_seg = _SEG_OTHER
                pos += 2
            elif ch in _DOTDOT_DELIM:
                if p_seg == _SEG_DOTDOT or w_seg == _SEG_DOTDOT:
                    return True
                p_seg = _SEG_OTHER
                w_seg = _SEG_OTHER
                pos += 1
            else:
                if safe_seen is None:
                    m = _UNQUOTED_PLAIN_FAST.match(text, pos)
                    pos = m.end() if m is not None else pos + 1
                    seg = _SEG_EMPTY if text[pos - 1] == "/" else _SEG_OTHER
                    p_seg = seg
                    w_seg = seg
                else:
                    m = _UNQUOTED_PLAIN.match(text, pos)
                    pos = m.end() if m is not None else pos + 1
                    p_seg = _SEG_OTHER
                    w_seg = _SEG_OTHER
        elif q_state == 2:
            if ch in "\r\n":
                return p_seg == _SEG_DOTDOT or w_seg == _SEG_DOTDOT
            if ch == "'":
                q_state = 0
                pos += 1
            elif ch == "/":
                if p_seg == _SEG_DOTDOT or w_seg == _SEG_DOTDOT:
                    return True
                if safe_seen is None:
                    m = _SQUOTE_PLAIN_FAST.match(text, pos)
                    pos = m.end() if m is not None else pos + 1
                    seg = _SEG_EMPTY if text[pos - 1] == "/" else _SEG_OTHER
                    p_seg = seg
                    w_seg = seg
                else:
                    p_seg = _SEG_EMPTY
                    w_seg = _SEG_EMPTY
                    pos += 1
            elif ch == "\\":
                if w_seg == _SEG_DOTDOT:
                    return True
                w_seg = _SEG_EMPTY
                p_seg = _SEG_OTHER
                pos += 1
            elif ch == ".":
                p_seg = p_seg + 1 if p_seg < _SEG_OTHER else _SEG_OTHER
                w_seg = w_seg + 1 if w_seg < _SEG_OTHER else _SEG_OTHER
                pos += 1
            else:
                if safe_seen is None:
                    m = _SQUOTE_PLAIN_FAST.match(text, pos)
                    pos = m.end() if m is not None else pos + 1
                    seg = _SEG_EMPTY if text[pos - 1] == "/" else _SEG_OTHER
                    p_seg = seg
                    w_seg = seg
                else:
                    m = _SQUOTE_PLAIN.match(text, pos)
                    pos = m.end() if m is not None else pos + 1
                    p_seg = _SEG_OTHER
                    w_seg = _SEG_OTHER
        else:
            if ch in "\r\n":
                return p_seg == _SEG_DOTDOT or w_seg == _SEG_DOTDOT
            if ch == '"':
                q_state = 0
                pos += 1
            elif ch == "/":
                if p_seg == _SEG_DOTDOT or w_seg == _SEG_DOTDOT:
                    return True
                if safe_seen is None:
                    m = _DQUOTE_PLAIN_FAST.match(text, pos)
                    pos = m.end() if m is not None else pos + 1
                    seg = _SEG_EMPTY if text[pos - 1] == "/" else _SEG_OTHER
                    p_seg = seg
                    w_seg = seg
                else:
                    p_seg = _SEG_EMPTY
                    w_seg = _SEG_EMPTY
                    pos += 1
            elif ch == ".":
                p_seg = p_seg + 1 if p_seg < _SEG_OTHER else _SEG_OTHER
                w_seg = w_seg + 1 if w_seg < _SEG_OTHER else _SEG_OTHER
                pos += 1
            elif ch == "\\":
                if w_seg == _SEG_DOTDOT:
                    return True
                if pos + 1 < n and text[pos + 1] not in "\r\n":
                    nxt = text[pos + 1]
                    if q_state == 3 and nxt == '"':
                        q_state = 0
                        pos += 2
                        continue
                    if nxt in '"\\$`':
                        p_seg = _SEG_OTHER
                        w_seg = _SEG_EMPTY if nxt == "\\" else _SEG_OTHER
                        pos += 2
                        continue
                p_seg = _SEG_OTHER
                w_seg = _SEG_EMPTY
                pos += 1
            else:
                if safe_seen is None:
                    m = _DQUOTE_PLAIN_FAST.match(text, pos)
                    pos = m.end() if m is not None else pos + 1
                    seg = _SEG_EMPTY if text[pos - 1] == "/" else _SEG_OTHER
                    p_seg = seg
                    w_seg = seg
                else:
                    m = _DQUOTE_PLAIN.match(text, pos)
                    pos = m.end() if m is not None else pos + 1
                    p_seg = _SEG_OTHER
                    w_seg = _SEG_OTHER

    return p_seg == _SEG_DOTDOT or w_seg == _SEG_DOTDOT


def _mask_ci_workspace(text):
    """Mask the documented GitHub Actions Ubuntu checkout root inside diagnostic output
    (`shown()` only; never `scan_text`/`scan_change`) when at a genuine path-start boundary
    and not traversing out via `..`, so CI failure tracebacks stay readable without leaking
    personal paths.

    Returns `(display_text, check_text)` where `display_text` uses `[ci-workspace]/` and
    `check_text` uses `ci_workspace/` (alphanumeric-ending) for genuinely masked prefixes so
    checkouts under `home/` or `users/` are not falsely redacted while spoofed literal
    `[ci-workspace]/home/...` inputs still redact. Returns `(None, None)` when an unmasked
    or parent-traversing home path requires redaction."""
    if _CI_WORK_PREFIX not in text:
        return text, text
    display_out, check_out = [], []
    pos = 0
    ci_count = 0
    safe_seen = None
    prev_idx = -1
    prev_q = ""
    prev_esc = False
    for match in PATH_START.finditer(text):
        idx = match.start()
        if idx < pos:
            continue
        if match.lastgroup != "home":
            continue
        if not text.startswith(_CI_WORK_PREFIX, idx):
            return None, None
        init_q, escaped_open = _opening_quote(text, idx, prev_idx, prev_q, prev_esc)
        prev_idx, prev_q, prev_esc = idx, init_q, escaped_open
        ci_count += 1
        if ci_count == 2:
            safe_seen = {}
        after = idx + len(_CI_WORK_PREFIX)
        if _has_parent_traversal(text, after, init_q, escaped_open, _SEG_EMPTY, safe_seen):
            return None, None
        display_out.append(text[pos:idx])
        check_out.append(text[pos:idx])
        cur = idx
        while text.startswith(_CI_WORK_PREFIX, cur):
            display_out.append("[ci-workspace]/")
            check_out.append("ci_workspace/")
            cur += len(_CI_WORK_PREFIX)
        pos = cur
    if pos == 0:
        return text, text
    display_out.append(text[pos:])
    check_out.append(text[pos:])
    return "".join(display_out), "".join(check_out)


def has_home_path(text):
    runner_count = 0
    safe_seen = None
    prev_idx = -1
    prev_q = ""
    prev_esc = False
    for match in PATH_START.finditer(text):
        kind = match.lastgroup
        if kind == "home":
            return True
        if kind == "runner":
            idx = match.start()
            init_q, escaped_open = _opening_quote(text, idx, prev_idx, prev_q, prev_esc)
            prev_idx, prev_q, prev_esc = idx, init_q, escaped_open
            runner_count += 1
            if runner_count == 2:
                safe_seen = {}
            if _has_parent_traversal(text, match.end(), init_q, escaped_open, _SEG_OTHER, safe_seen):
                return True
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
    display, check = _mask_ci_workspace(text)
    if display is None or has_home_path(check):
        return "[redacted home-directory path]"
    if display.isprintable() and "<" not in display and ">" not in display and not any(ch in display for ch in also):
        out = display
    else:
        out = "".join(c if c.isprintable() and c not in also and c not in "<>" else
                      f"\\x{ord(c):02x}" if ord(c) < 256 else f"\\u{ord(c):04x}" if ord(c) < 65536 else f"\\U{ord(c):08x}"
                      for c in display)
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
