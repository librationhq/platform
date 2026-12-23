#!/usr/bin/env python3
"""road/scan.py: fast disclosure scan for credential shapes (#767) and home-directory paths (#762), plus
safe single-line output formatting (#959) called by road/check-fast and road/decide.py.

Every changed path is scanned: its name, its symlink target via os.readlink (never followed), or its contents
when it is a plain file in the tree (the net change, not each commit on the way to it), plus commit messages.
A path with a control character in its name is itself a finding and is not opened. Findings never print the
matched secret or home-directory path.

ONE kind of path is never opened, statted, readlinked, or tested: one the CALLER says is the founder's own
(`his`; road/check-fast passes the path map's answer, class WALL-FOUNDER). Nothing here decides that from a
name, and this module exports no `walled`/`WALLED` predicate.

Normalization is strictly single-pass O(N) (at most a handful of views per line): raw text, single-pass
simple ANSI CSI / closed OSC / format-invisible strip, and everyday 1-layer `%XX` / `\\xHH` / `\\uHHHH` /
JSON-escape decode followed by the same strip. Synthetic >=2-layer encodings, multi-family or unclosed VT500
steganography, NFKC fullwidth homoglyphs, and cross-token stitching are intentionally out of scope (OPEN in
#3876, Founder Ruling G0).

Standard library only; runs on Python 3.12 and Python 3.14."""
import os
import re
from urllib.parse import unquote

# All 9 credential shapes (#767: Gitleaks v8.30.0 / TruffleHog / OpenClaw).
KEYS = re.compile(
    r"AKIA[0-9A-Z]{16}"
    r"|-----BEGIN [A-Z ]*PRIVATE KEY-----"
    r"|gh[pousr]_[A-Za-z0-9]{30,}"
    r"|xox[abpr]-[A-Za-z0-9-]{10,}"
    r"|sk-[A-Za-z0-9]{32,}"
    r"|AIza[0-9A-Za-z_-]{35}"
    r"|sk-(?:proj|svcacct|service|admin)-(?:[A-Za-z0-9_-]{74}|[A-Za-z0-9_-]{58})"
    r"T3BlbkFJ(?:[A-Za-z0-9_-]{74}|[A-Za-z0-9_-]{58})(?![A-Za-z0-9_-])"
    r"|sk-ant-(?:api03|admin01)-[A-Za-z0-9_-]{93}AA(?![A-Za-z0-9_-])"
    r"|sk-ant-oat01-[A-Za-z0-9_-]{67,}"
)
CONTROL = re.compile(r"[\x00-\x1f\x7f]")

# Single-pass ANSI CSI / closed OSC / C0-C1 control / format-invisible stripping.
_CTRL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f\x9b\u00ad\u200b-\u200f\u2060\ufeff]")
_STRIP = re.compile(
    r"(?:\x1b\[|\x9b)[0-9;?]*[ -/]*[@-~]"
    r"|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)"
    r"|[\x00-\x08\x0b\x0c\x0e-\x1f\x7f\x9b\u00ad\u200b-\u200f\u2060\ufeff]+"
)

# Everyday 1-layer decode: \uHHHH, \xHH, \\ (grouped), \/, \", \', \n/\r/\t -> space, and %XX runs.
# Matching \\ as whole pairs preserves JSON-escaped Windows paths without corrupting \n/\r/\t prefixes.
_ESC = re.compile(r"(?:\\\\)+|\\(?:u[0-9a-fA-F]{4}|x[0-9a-fA-F]{2}|[/\"'nrt])|(?:%[0-9a-fA-F]{2})+")
_SIMPLE_ESC = {r"\\": "\\", r"\/": "/", r'\"': '"', r"\'": "'", r"\n": " ", r"\r": " ", r"\t": " "}
_MAYBE_HOME = re.compile(r"users|home", re.IGNORECASE)

# Single-pass O(N) home-directory path matcher (#762):
# Strip non-file URLs, mailto: URIs, and bracketed IPv6 authorities first so web URLs
# containing /Users/ or /home/ never false-positive; then match real-world home paths.
_MAYBE_URL = re.compile(r"://|//\[|mailto:", re.IGNORECASE)
_URL = re.compile(
    r"(?<![A-Za-z0-9])(?!(?i:file):)[A-Za-z][A-Za-z0-9+.-]{1,15}://[^\s\"'<>|`\\,;)\]}]+"
    r"|(?<![A-Za-z0-9])(?i:mailto):[^\s\"'<>|`\\,;)\]}]+"
    r"|(?<![A-Za-z0-9:/])//\[[0-9A-Fa-f:.%]+\](?::\d+)?[^\s\"'<>|`\\,;)\]}]*"
)
_HOME_POSIX = re.compile(
    r"(?<![A-Za-z0-9])(?i:file)://(?:"
    r"(?:(?i:localhost))?/(?:(?:[A-Za-z]:|(?i:Volumes)/[^/\\\r\n\"'<>|`]{1,255}"
    r"|(?i:System/Volumes/Data)|(?i:private)|(?i:mnt|cygdrive)/[A-Za-z])[/\\])?"
    r"|(?i:wsl(?:\$|\.localhost))/[^/\\\s\"'<>|`]+/"
    r"|/{2,}[^/\\\s\"'<>|`]+[/\\](?:[A-Za-z]\$[/\\])?"
    r"|[^/\\\s\"'<>|`]+/(?:[A-Za-z]\$/)?"
    r")(?i:Users|home)[/\\]\.?[\w-]"
    r"|(?<![A-Za-z0-9_.~/])/+(?:"
    r"(?:Users/(?!libration-ci(?![\w.-]))|home/)"
    r"|(?:(?:Volumes/[^/\\\r\n\"'<>|`]{1,255}|System/Volumes/Data|private)/(?:Users|home)"
    r"|(?:mnt|cygdrive)/[A-Za-z]/(?i:Users|home))/"
    r")\.?[\w-]"
    r"|(?<![A-Za-z0-9:/])//[^/\\\s\"'<>|`\[\]]+/(?:[A-Za-z]\$/)?(?i:Users|home)/\.?[\w-]"
)
_HOME_DRIVE = re.compile(r"(?<![A-Za-z0-9_])[A-Za-z][:|](?:\.[/\\]+|[/\\]+)(?i:Users|home)[/\\]\.?[\w-]")
_HOME_UNC = re.compile(
    r"\\\\(?:[?.][/\\](?:(?i:GLOBALROOT)[/\\](?:\?\?[/\\])?)?(?:(?i:UNC|Device)[/\\])?[^/\\\s\"'<>|`]+[/\\]"
    r"|(?i:wsl(?:\$|\.localhost))[/\\][^/\\\s\"'<>|`]+[/\\]"
    r"|[^/\\\s\"'<>|`]+[/\\])(?:[A-Za-z]\$[/\\])?(?i:Users|home)[/\\]\.?[\w-]"
)


def _decode_match(m):
    s = m.group(0)
    if s in _SIMPLE_ESC:
        return _SIMPLE_ESC[s]
    if s[0] == "%":
        return unquote(s)
    if s[1] == "\\":
        return "\\" * (len(s) // 2)
    return chr(int(s[2:], 16))


def _decode_once(text):
    if "\\" not in text:
        return unquote(text)
    return _ESC.sub(_decode_match, text)


def _views(text):
    """Return deduplicated single-pass normalized views of `text` (1 view on ordinary text, <= 6 worst case)."""
    views = [text]
    if _CTRL.search(text):
        for sep in ("", " "):
            stripped = _STRIP.sub(sep, text)
            if stripped not in views:
                views.append(stripped)
    if "%" in text or "\\" in text:
        decoded = _decode_once(text)
        if decoded not in views:
            views.append(decoded)
            if _CTRL.search(decoded):
                for sep in ("", " "):
                    stripped = _STRIP.sub(sep, decoded)
                    if stripped not in views:
                        views.append(stripped)
    return views


def _has_home_raw(text):
    if not _MAYBE_HOME.search(text):
        return False
    if _MAYBE_URL.search(text):
        text = _URL.sub(" ", text)
    if "/" in text and _HOME_POSIX.search(text):
        return True
    if (":" in text or "|" in text) and _HOME_DRIVE.search(text):
        return True
    return "\\\\" in text and bool(_HOME_UNC.search(text))


def _has_key(text):
    return any(KEYS.search(v) for v in _views(text))


def _has_obfuscated_key(text, sub):
    if _has_key(sub):
        return True
    views = _views(text)
    if len(views) == 1:
        return False
    raw_matches = [m.group(0) for m in KEYS.finditer(text)]
    return any([m.group(0) for m in KEYS.finditer(v)] != raw_matches for v in views[1:])


def has_home_path(text):
    """True when `text` contains a local or UNC/WSL/file:// home-directory path (raw, ANSI-wrapped, or 1-layer escaped)."""
    return any(_has_home_raw(v) for v in _views(str(text)))


def shown(text, also="\\|`"):
    """An author-chosen text (a file name, a status's words) as it may be printed on one line of a job's output
    or summary (#959): redacts home-directory paths (taking priority) and key shapes (raw, ANSI-wrapped, or
    1-layer escaped), escapes control/unprintable characters, `also`, and `<`/`>` (line B HTML protection), and
    neutralizes `##[` runner commands."""
    t = str(text)
    if has_home_path(t):
        return "[redacted home-directory path]"
    sub = KEYS.sub("[redacted]", t)
    if has_home_path(sub):
        return "[redacted home-directory path]"
    if _has_obfuscated_key(t, sub):
        return "[redacted]"
    out = "".join(
        c if c.isprintable() and c not in also and c not in "<>" else
        f"\\x{ord(c):02x}" if ord(c) < 256 else f"\\u{ord(c):04x}" if ord(c) < 65536 else f"\\U{ord(c):08x}"
        for c in sub
    )
    return out.replace("##[", "#\\x23[")


def scan_text(label, text):
    """-> findings for key shapes and home-directory paths in `text`; matched spans are never shown."""
    found = []
    for i, line in enumerate(text.split("\n"), 1):
        views = _views(line)
        if any(KEYS.search(v) for v in views):
            found.append(f"key shape at {label}:{i}")
        if any(_has_home_raw(v) for v in views):
            found.append(f"home-directory path at {label}:{i} (use a relative path or an environment variable)")
    return found


def scan_change(tree, changes, messages=(), his=lambda path: False):
    """changes: (status, path) of the change; messages: its commit messages; his(path): the caller's word that a
    path is the founder's own, the ONLY paths left unopened and untested. -> the findings, [] when clean."""
    found = []
    for k, (status, path) in enumerate(changes, 1):
        if his(path):
            continue
        place = f"changed path {k} of {len(changes)}"
        if CONTROL.search(path):
            found.append(f"control character in a path name ({place})")
            continue
        sub_p = KEYS.sub("[redacted]", path)
        if has_home_path(path) or has_home_path(sub_p) or _has_obfuscated_key(path, sub_p):
            file_label = name_label = place
        else:
            file_label = sub_p
            name_label = repr(file_label)
        found += scan_text(f"the name of {name_label}", path)
        if status[:1] != "D":
            full = os.path.join(tree, path)
            if os.path.islink(full):
                try:
                    target = os.readlink(full)
                except OSError:
                    found.append(f"could not read symlink target ({place})")
                else:
                    found += scan_text(f"the symlink target of {file_label}", target)
            elif os.path.isfile(full):
                try:
                    with open(full, encoding="utf-8", errors="replace") as fh:
                        contents = fh.read()
                except OSError:
                    found.append(f"could not read file contents ({place})")
                else:
                    found += scan_text(file_label, contents)
    for k, message in enumerate(messages, 1):
        found += scan_text(f"commit message {k}", message)
    return found
