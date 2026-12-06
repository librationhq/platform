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
_PSEP = r"(?:\\?/)++(?:\.(?:\\?/)++)*+"
_WSEP = r"[\\/]++(?:\.[\\/]++)*+"
_FILE_AUTH = r"(?i:file:(?:\\?/){2}(?:[^/\s\"'<>|`\\]*+))"
_POSIX_ROOT = rf"(?:{_FILE_AUTH}{_PSEP}|(?<!:)(?:\\?/){{2,}}+(?:\.(?:\\?/)++)*+|\\?/(?:\.(?:\\?/)++)*+)"
_APFS_PREFIX = rf"(?i:System{_PSEP}Volumes{_PSEP}Data{_PSEP})"
_WSL_PREFIX = rf"(?i:mnt{_PSEP}[a-z]{_PSEP})"
_WIN_EXT = r"(?:[\\/]++(?:(?:\?{1,2}|\.)[\\/]++)?)?"
_UNC_HOST = r"[A-Za-z0-9._-]++"
_USER = r"(?:\.*+[\w-]|(?:\$?[\"'])++\.*+[\w-]|\{(?:[^\s<>|`\\/},]*+,|[^\s<>|`\\/}.]*+\.\.))"
_WSL2_UNC = (
    r"(?:(?<!:)[\\/]++(?:\?{1,2}|\.)[\\/]++(?i:UNC)[\\/]++|(?<!:)[\\/]{2,}+|(?i:file:[\\/]{2,}+))"
    rf"(?i:wsl(?:\.localhost|\$)){_WSEP}[^\s\"'<>|`\\/]++{_WSEP}"
    rf"(?:(?:(?i:mnt{_WSEP}[a-z]{_WSEP})?(?i:users))|(?i:home)){_WSEP}{_USER}"
)
_WIN_UNC = (
    rf"(?:(?<!:)[\\/]++(?:\?{{1,2}}|\.)[\\/]++(?i:UNC)[\\/]++{_UNC_HOST}{_WSEP}(?:(?i:[a-z]\$){_WSEP})?(?i:users|home)"
    rf"|(?i:file:[\\/]{{4,}}+){_UNC_HOST}{_WSEP}(?:(?i:[a-z]\$){_WSEP})?(?i:users|home)"
    rf"|(?i:file:[\\/]{{2,}}+){_UNC_HOST}{_WSEP}(?i:[a-z]\$){_WSEP}(?i:users|home)"
    rf"|(?<!:)[\\/]{{2,}}+{_UNC_HOST}{_WSEP}(?i:[a-z]\$){_WSEP}(?i:users|home)"
    rf"|\\{{2,}}+{_UNC_HOST}\\++(?:\.\\++)*+(?i:users|home)"
    rf"){_WSEP}{_USER}"
)
_TILDE_USER = (
    r"~(?:"
    rf"[A-Za-z][A-Za-z0-9._-]{{0,31}}+{_PSEP}(?:\.[\w.-]|[\w-]++(?:\.[A-Za-z]|/++[\w.-]))"
    rf"|{_PSEP}\.\.{_PSEP}{_USER}"
    r")"
)
_NON_FILE_URL = (
    r"(?i:(?!file:)[a-z][a-z0-9+.-]{0,15}+://)"
    r"(?:[^@\s\x00-\x1f\x7f/?#\\\[\]\"'<>|`,;()&{}:]++(?::[^@\s\x00-\x1f\x7f/?#\\\[\]\"'<>|`,;()&{}:]*+)?@)?"
    r"(?:\[[0-9A-Fa-f:.]++(?:%[A-Za-z0-9._-]++)?\]|[^\s\x00-\x1f\x7f/?#\\\[\]:\"'<>|`,;()&{}]++)(?::\d++)?"
    r"(?!\\|:[\\/])"
    r"(?:/(?![a-zA-Z]:[\\/])[^\s\x00-\x1f\x7f\"'<>|`\\?#=/,;()\[\]{}&:]*+)*+"
)
_ANSI_SGR = r"(?:\x1b|\\x1[bB]|\\u001[bB])\[[0-9;]*+m"
_MACOS_RUNNER = "/".join(("", "Users", "libration-ci"))
_PARENT_HOME = rf"\.\.{_WSEP}(?:{_APFS_PREFIX}(?i:users|home)|(?:{_WSL_PREFIX})?(?i:users)|(?i:home)){_WSEP}{_USER}"
PATH_START = re.compile(
    rf"(?=[/\\~A-Za-z\x1b])(?:(?<![\w./\\~])|(?<=\\[nrt])|{_ANSI_SGR})(?:"
    rf"(?P<runner>{_MACOS_RUNNER}(?=$|[\s/\\\"'<>|`;)&\]}}:,]))"
    rf"|(?P<home>"
    rf"{_POSIX_ROOT}(?:{_APFS_PREFIX}(?i:users|home)|(?:{_WSL_PREFIX})?(?i:users)|(?i:home)){_PSEP}{_USER}"
    rf"|{_APFS_PREFIX}(?i:users|home){_PSEP}{_USER}"
    rf"|(?:{_FILE_AUTH}[\\/]++(?:(?:\?{{1,2}}|\.)[\\/]++)?|(?i:file://))(?i:[a-z](?:[:|]|%3a)){_WSEP}(?i:users){_WSEP}{_USER}"
    rf"|{_WIN_EXT}(?i:[a-z]:){_WSEP}(?i:users){_WSEP}{_USER}"
    rf"|{_WSL2_UNC}"
    rf"|{_WIN_UNC}"
    rf"|{_TILDE_USER}"
    r")"
    rf"|{_NON_FILE_URL}"
    r")"
    rf"|(?P<home_p>\.\.(?:(?<![\w.~]\.\.)|(?<=\\[nrt]\.\.)){_WSEP}(?:{_APFS_PREFIX}(?i:users|home)|(?:{_WSL_PREFIX})?(?i:users)|(?i:home)){_WSEP}{_USER})"
    rf"|{_ANSI_SGR}(?P<home_pa>{_PARENT_HOME})"
    rf"|(?P<home_w>[\\/][A-Za-z]:{_WSEP}(?i:users){_WSEP}{_USER})"
)
RUNNER_SUBPATH = re.compile(r'[^\s"\'<>|`]*+')
PARENT_SEG = re.compile(r"[\\/]++\.\.(?![\w.-])")
CONTROL = re.compile(r"[\x00-\x1f\x7f]")
_CI_RUNNER_ROOT = "/".join(("", "home", "runner"))
_CI_WORK_PREFIX = _CI_RUNNER_ROOT + "/work/"

_SEG_EMPTY = 1
_SEG_DOT = 2
_SEG_DOTDOT = 4
_SEG_OTHER = 8
_BIT_IDX = (0, 0, 1, 0, 2, 0, 0, 0, 3)

_Q_UNQUOTED = 0
_Q_DQUOTE = 1
_Q_SQUOTE = 2
_Q_ESC_DQUOTE = 3
_Q_ANSI_SQUOTE = 4
_Q_JSON_UNQUOTED = 5
_Q_TRIPLE_DQUOTE = 6
_Q_TRIPLE_SQUOTE = 7
_Q_JSON_SQUOTE = 8
_Q_STATE_COUNT = 9

_UNQUOTED_STOP = frozenset("<>|`")
_DOTDOT_DELIM = frozenset(";)&]:")
_UNQUOTED_PLAIN = re.compile(r'[^\s"\'<>|`\\/.;)&\]}{,:$]++')
_UNQUOTED_PLAIN_FAST = re.compile(r'[^\s"\'<>|`\\.;)&\]}{,:$]++')
_BRACE_PLAIN_COMMA = re.compile(r'[^\s"\'<>|`\\/.;)&\]}{,:$]++(?:,[^\s"\'<>|`\\/.;)&\]}{,:$]++)*+')
_DQUOTE_PLAIN = re.compile(r'[^"\r\n\\/.]++')
_DQUOTE_PLAIN_FAST = re.compile(r'[^"\r\n\\.]++')
_SQUOTE_PLAIN = re.compile(r"[^'\r\n\\/.]++")
_SQUOTE_PLAIN_FAST = re.compile(r"[^'\r\n\\.]++")
_JSON_SQUOTE_PLAIN_FAST = re.compile(r"[^'\"\r\n\\.]++")

_SCAN_UNQUOTED = re.compile(r'["\'\\$\r\n]')
_SCAN_DQUOTE = re.compile(r'["\\\r\n]')
_SCAN_JSON_DQUOTE = re.compile(r'["\'\\\r\n]')
_SCAN_SQUOTE = re.compile(r"['\\\r\n]")


class _QuoteScanner:
    """Lazy, monotonic, single-pass O(N) forward quote-context tracker."""

    __slots__ = ("_text", "_n", "_pos", "_state", "_json_dquote", "_next_tok")

    def __init__(self, text):
        self._text = text
        self._n = len(text)
        self._pos = 0
        self._state = _Q_UNQUOTED
        self._json_dquote = False
        self._next_tok = -1

    def _is_json_value_open(self, quote_idx):
        text = self._text
        j = quote_idx - 1
        while j >= 0 and text[j] in " \t":
            j -= 1
        if j < 0:
            return False
        ch = text[j]
        if ch == "[":
            return True
        if ch == ":":
            k = j - 1
            while k >= 0 and text[k] in " \t":
                k -= 1
            return k >= 0 and text[k] == '"'
        if ch == ",":
            k = j - 1
            while k >= 0 and text[k] in " \t":
                k -= 1
            return k >= 0 and text[k] in '"}]'
        return False

    def state_at(self, target):
        text = self._text
        n = self._n
        pos = self._pos
        state = self._state
        json_dquote = self._json_dquote
        next_tok = self._next_tok

        while pos < target:
            if next_tok < pos:
                if state == _Q_UNQUOTED:
                    m = _SCAN_UNQUOTED.search(text, pos)
                elif state in (_Q_SQUOTE, _Q_ANSI_SQUOTE, _Q_TRIPLE_SQUOTE):
                    m = _SCAN_SQUOTE.search(text, pos)
                elif state == _Q_JSON_SQUOTE or (json_dquote and state == _Q_DQUOTE):
                    m = _SCAN_JSON_DQUOTE.search(text, pos)
                else:
                    m = _SCAN_DQUOTE.search(text, pos)
                next_tok = m.start() if m is not None else n
            if next_tok >= target:
                pos = target
                break
            pos = next_tok
            ch = text[pos]
            if ch in "\r\n":
                state = _Q_UNQUOTED
                json_dquote = False
                pos += 1
            elif state == _Q_UNQUOTED:
                if ch == '"':
                    if text.startswith('"""', pos):
                        state = _Q_TRIPLE_DQUOTE
                        json_dquote = False
                        pos += 3
                    else:
                        state = _Q_DQUOTE
                        json_dquote = self._is_json_value_open(pos)
                        pos += 1
                elif ch == "'":
                    if text.startswith("'''", pos):
                        state = _Q_TRIPLE_SQUOTE
                        pos += 3
                    else:
                        state = _Q_SQUOTE
                        pos += 1
                elif ch == "$":
                    if pos + 1 < n and text[pos + 1] == "'":
                        state = _Q_ANSI_SQUOTE
                        pos += 2
                    else:
                        pos += 1
                else:
                    pos += 2 if pos + 1 < n and text[pos + 1] not in "\r\n" else 1
            elif state == _Q_SQUOTE or state == _Q_ANSI_SQUOTE:
                if ch == "'":
                    state = _Q_UNQUOTED
                    pos += 1
                else:
                    k = 1
                    while pos + k < n and text[pos + k] == "\\":
                        k += 1
                    if pos + k < n and text[pos + k] == "'":
                        if k % 2 == 0:
                            state = _Q_UNQUOTED
                        pos += k + 1
                    else:
                        pos += k
            elif state == _Q_TRIPLE_SQUOTE:
                if ch == "'":
                    if text.startswith("'''", pos):
                        state = _Q_UNQUOTED
                        pos += 3
                    else:
                        pos += 1
                else:
                    k = 1
                    while pos + k < n and text[pos + k] == "\\":
                        k += 1
                    if pos + k < n and text[pos + k] == "'":
                        pos += k + 1 if k % 2 == 1 else k
                    else:
                        pos += k
            elif state == _Q_TRIPLE_DQUOTE:
                if ch == '"':
                    if text.startswith('"""', pos):
                        state = _Q_UNQUOTED
                        pos += 3
                    else:
                        pos += 1
                else:
                    k = 1
                    while pos + k < n and text[pos + k] == "\\":
                        k += 1
                    if pos + k < n and text[pos + k] == '"':
                        pos += k + 1 if k % 2 == 1 else k
                    else:
                        pos += k
            elif state == _Q_JSON_SQUOTE:
                if ch == "'":
                    state = _Q_DQUOTE
                    pos += 1
                elif ch == '"':
                    state = _Q_UNQUOTED
                    json_dquote = False
                    pos += 1
                else:
                    k = 1
                    while pos + k < n and text[pos + k] == "\\":
                        k += 1
                    if pos + k < n and text[pos + k] == '"':
                        if k % 2 == 0:
                            state = _Q_UNQUOTED
                            json_dquote = False
                        pos += k + 1
                    elif pos + k < n and text[pos + k] == "'":
                        if k % 2 == 0:
                            state = _Q_DQUOTE
                        pos += k + 1
                    else:
                        pos += k
            else:
                # _Q_DQUOTE or _Q_ESC_DQUOTE
                if ch == '"':
                    state = _Q_UNQUOTED
                    json_dquote = False
                    pos += 1
                elif ch == "'":
                    prev_w = pos > 0 and (text[pos - 1].isalnum() or text[pos - 1] == "_")
                    next_w = pos + 1 < n and (text[pos + 1].isalnum() or text[pos + 1] == "_")
                    if not (prev_w and next_w):
                        state = _Q_JSON_SQUOTE
                    pos += 1
                else:
                    k = 1
                    while pos + k < n and text[pos + k] == "\\":
                        k += 1
                    if pos + k < n and text[pos + k] == '"':
                        if k % 2 == 0:
                            state = _Q_UNQUOTED
                            json_dquote = False
                        elif json_dquote and k % 4 == 1:
                            state = _Q_DQUOTE if state == _Q_ESC_DQUOTE else _Q_ESC_DQUOTE
                        pos += k + 1
                    else:
                        pos += k

        self._pos = pos
        self._state = state
        self._json_dquote = json_dquote
        self._next_tok = next_tok
        return state


def _inner_opposite_quote(text, idx, outer_state, cache=None):
    """If an exempted token inside an outer quote is preceded within the same non-whitespace
    token (e.g. after `HOME=`, `--dir=`, `X=\\"`) by an opening opposite quote delimiter,
    return that inner quote state so cross-quote traversals are also checked. Bounded to
    O(N) total backward steps across calls sharing `cache`."""
    if idx <= 0:
        return None
    if outer_state in (_Q_DQUOTE, _Q_ESC_DQUOTE, _Q_TRIPLE_DQUOTE):
        want_squote = True
    elif outer_state in (_Q_SQUOTE, _Q_ANSI_SQUOTE, _Q_TRIPLE_SQUOTE, _Q_JSON_SQUOTE):
        want_squote = False
    else:
        return None

    stop_idx = cache[0] if (cache is not None and cache[1] == outer_state) else -1
    j = idx - 1
    res = None
    while j >= 0:
        if j == stop_idx:
            res = cache[2]
            break
        ch = text[j]
        if ch.isspace():
            break
        if want_squote:
            if ch == "'":
                if j >= 1 and text[j - 1] == "$":
                    res = _Q_ANSI_SQUOTE
                elif outer_state == _Q_ESC_DQUOTE:
                    res = _Q_JSON_SQUOTE
                else:
                    res = _Q_SQUOTE
                break
            if ch == '"':
                if outer_state == _Q_ESC_DQUOTE and j >= 1 and text[j - 1] == "\\":
                    j -= 2
                    continue
                break
        else:
            if ch == '"':
                res = _Q_DQUOTE
                break
            if ch == "'":
                break
        j -= 1

    if cache is not None:
        cache[0] = idx
        cache[1] = outer_state
        cache[2] = res
    return res


def _step_dot(mask):
    return ((mask & 3) << 1) | (_SEG_OTHER if (mask & 12) else 0)


def _has_parent_traversal(text, start, init_state, init_seg, safe_seen, fast_spans=None):
    """Scan the shell-word path continuation starting at `start` and return True if any effective
    segment (under POSIX shell quote/escape concatenation, ANSI-C `$'...'`, Python triple-quoted
    strings, JSON-encoded shell escapes, bash brace expansion, or Windows backslash splitting)
    is `..`. Bounded to O(N) total steps across all matches sharing `safe_seen` and `fast_spans`."""
    n = len(text)
    pos = start
    q_state = init_state
    p_seg = init_seg
    w_seg = init_seg
    brace_stack = []

    while pos < n:
        if fast_spans is not None and not ((p_seg | w_seg) & _SEG_DOTDOT):
            sp = fast_spans[q_state]
            if sp is not None and sp[0] <= pos < sp[1]:
                pos = sp[1]
                seg = _SEG_EMPTY if text[pos - 1] == "/" else _SEG_OTHER
                p_seg = seg
                w_seg = seg
                if pos >= n:
                    break

        if safe_seen is not None:
            in_brace = 1 if (brace_stack and (brace_stack[-1][0] != _SEG_EMPTY or brace_stack[-1][1] != _SEG_EMPTY)) else 0
            if (p_seg & (p_seg - 1)) == 0 and (w_seg & (w_seg - 1)) == 0:
                bit = 1 << ((q_state << 5) | (in_brace << 4) | (_BIT_IDX[p_seg] << 2) | _BIT_IDX[w_seg])
                prev_mask = safe_seen.get(pos, 0)
                if prev_mask & bit:
                    return False
                safe_seen[pos] = prev_mask | bit
            else:
                key = (pos, q_state, in_brace, p_seg, w_seg)
                if key in safe_seen:
                    return False
                safe_seen[key] = True

        ch = text[pos]
        if q_state == _Q_UNQUOTED or q_state == _Q_JSON_UNQUOTED:
            if ch.isspace() or ch in _UNQUOTED_STOP:
                if (p_seg | w_seg) & _SEG_DOTDOT:
                    return True
                for _bp, _bw, op, ow in brace_stack:
                    if (op | ow) & _SEG_DOTDOT:
                        return True
                return False
            if ch == '"':
                if q_state == _Q_JSON_UNQUOTED:
                    if (p_seg | w_seg) & _SEG_DOTDOT:
                        return True
                    for _bp, _bw, op, ow in brace_stack:
                        if (op | ow) & _SEG_DOTDOT:
                            return True
                    return False
                if text.startswith('"""', pos):
                    q_state = _Q_TRIPLE_DQUOTE
                    pos += 3
                else:
                    q_state = _Q_DQUOTE
                    pos += 1
            elif ch == "'":
                if q_state == _Q_JSON_UNQUOTED:
                    q_state = _Q_JSON_SQUOTE
                    pos += 1
                elif text.startswith("'''", pos):
                    q_state = _Q_TRIPLE_SQUOTE
                    pos += 3
                else:
                    q_state = _Q_SQUOTE
                    pos += 1
            elif ch == "$":
                if pos + 1 < n and text[pos + 1] == "'":
                    q_state = _Q_ANSI_SQUOTE
                    pos += 2
                else:
                    p_seg = _SEG_OTHER
                    w_seg = _SEG_OTHER
                    pos += 1
            elif ch == "/":
                if (p_seg | w_seg) & _SEG_DOTDOT:
                    return True
                m = _UNQUOTED_PLAIN_FAST.match(text, pos)
                end = m.end() if m is not None else pos + 1
                if fast_spans is not None and end > pos + 1:
                    fast_spans[q_state] = (pos, end)
                pos = end
                seg = _SEG_EMPTY if text[pos - 1] == "/" else _SEG_OTHER
                p_seg = seg
                w_seg = seg
            elif ch == ".":
                p_seg = _step_dot(p_seg)
                w_seg = _step_dot(w_seg)
                pos += 1
            elif ch == "\\":
                if q_state == _Q_JSON_UNQUOTED:
                    k = 1
                    while pos + k < n and text[pos + k] == "\\":
                        k += 1
                    if pos + k >= n or text[pos + k] in "\r\n":
                        return bool((p_seg | w_seg) & _SEG_DOTDOT)
                    nxt = text[pos + k]
                    if nxt == '"':
                        if k % 2 == 0:
                            return bool((p_seg | w_seg) & _SEG_DOTDOT)
                        if k % 4 == 1:
                            if k >= 2:
                                if w_seg & _SEG_DOTDOT:
                                    return True
                                p_seg = _SEG_OTHER
                                w_seg = _SEG_EMPTY
                            q_state = _Q_ESC_DQUOTE
                            pos += k + 1
                            continue
                        if w_seg & _SEG_DOTDOT:
                            return True
                        p_seg = _SEG_OTHER
                        w_seg = _SEG_OTHER
                        pos += k + 1
                        continue
                    if w_seg & _SEG_DOTDOT:
                        return True
                    if k % 4 == 2:
                        # JSON `\\` decodes to an odd number of literal shell backslashes escaping `nxt`
                        if nxt == "/":
                            if k == 2 and (p_seg & _SEG_DOTDOT):
                                return True
                            p_seg = _SEG_EMPTY
                            w_seg = _SEG_EMPTY
                        elif nxt == ".":
                            p_seg = _step_dot(p_seg) if k == 2 else _SEG_OTHER
                            w_seg = _SEG_DOT
                        else:
                            p_seg = _SEG_OTHER
                            w_seg = _SEG_OTHER
                        pos += k + 1
                        continue
                    if k % 4 == 0:
                        # JSON `\\\\` decodes to an even number of shell backslashes; `nxt` is unescaped
                        p_seg = _SEG_OTHER
                        w_seg = _SEG_EMPTY
                        pos += k
                        continue
                    # Odd k in JSON: last `\` + `nxt` is a JSON escape
                    if k == 1 and nxt in "nrt":
                        return bool((p_seg | w_seg) & _SEG_DOTDOT)
                    if nxt == "/":
                        if k == 1 and (p_seg & _SEG_DOTDOT):
                            return True
                        p_seg = _SEG_EMPTY
                        w_seg = _SEG_EMPTY
                    elif k == 1 and nxt == ".":
                        p_seg = _step_dot(p_seg)
                        w_seg = _SEG_DOT
                    else:
                        p_seg = _SEG_OTHER
                        w_seg = _SEG_OTHER
                    pos += k + 1
                    continue
                if w_seg & _SEG_DOTDOT:
                    return True
                if pos + 1 >= n or text[pos + 1] in "\r\n":
                    return bool(p_seg & _SEG_DOTDOT)
                nxt = text[pos + 1]
                if nxt == "/":
                    if p_seg & _SEG_DOTDOT:
                        return True
                    p_seg = _SEG_EMPTY
                elif nxt == ".":
                    p_seg = _step_dot(p_seg)
                else:
                    p_seg = _SEG_OTHER
                if nxt in "/\\":
                    w_seg = _SEG_EMPTY
                elif nxt == ".":
                    w_seg = _SEG_DOT
                else:
                    w_seg = _SEG_OTHER
                pos += 2
            elif ch == "{":
                brace_stack.append([p_seg, w_seg, 0, 0])
                pos += 1
            elif ch == ",":
                if brace_stack:
                    frame = brace_stack[-1]
                    frame[2] |= p_seg
                    frame[3] |= w_seg
                    p_seg = frame[0]
                    w_seg = frame[1]
                else:
                    if (p_seg | w_seg) & _SEG_DOTDOT:
                        return True
                    p_seg = _SEG_EMPTY
                    w_seg = _SEG_EMPTY
                pos += 1
            elif ch == "}":
                if brace_stack:
                    frame = brace_stack.pop()
                    p_seg = frame[2] | p_seg
                    w_seg = frame[3] | w_seg
                else:
                    if (p_seg | w_seg) & _SEG_DOTDOT:
                        return True
                    p_seg = _SEG_OTHER
                    w_seg = _SEG_OTHER
                pos += 1
            elif ch in _DOTDOT_DELIM:
                if (p_seg | w_seg) & _SEG_DOTDOT:
                    return True
                p_seg = _SEG_OTHER
                w_seg = _SEG_OTHER
                pos += 1
            else:
                if brace_stack:
                    m = _BRACE_PLAIN_COMMA.match(text, pos)
                    if m is not None and m.end() > pos + 1:
                        end = m.end()
                        if text.find(",", pos, end) != -1:
                            frame = brace_stack[-1]
                            frame[2] |= _SEG_OTHER
                            frame[3] |= _SEG_OTHER
                        pos = end
                        p_seg = _SEG_OTHER
                        w_seg = _SEG_OTHER
                        continue
                m = _UNQUOTED_PLAIN_FAST.match(text, pos)
                end = m.end() if m is not None else pos + 1
                if fast_spans is not None and end > pos + 1:
                    fast_spans[q_state] = (pos, end)
                pos = end
                seg = _SEG_EMPTY if text[pos - 1] == "/" else _SEG_OTHER
                p_seg = seg
                w_seg = seg
        elif q_state in (_Q_SQUOTE, _Q_ANSI_SQUOTE, _Q_TRIPLE_SQUOTE, _Q_JSON_SQUOTE):
            if ch in "\r\n":
                return bool((p_seg | w_seg) & _SEG_DOTDOT)
            if ch == "'":
                if q_state == _Q_TRIPLE_SQUOTE:
                    if text.startswith("'''", pos):
                        q_state = _Q_UNQUOTED
                        pos += 3
                    else:
                        p_seg = _SEG_OTHER
                        w_seg = _SEG_OTHER
                        pos += 1
                elif q_state == _Q_JSON_SQUOTE:
                    q_state = _Q_JSON_UNQUOTED
                    pos += 1
                else:
                    q_state = _Q_UNQUOTED
                    pos += 1
            elif q_state == _Q_JSON_SQUOTE and ch == '"':
                q_state = _Q_UNQUOTED
                pos += 1
            elif ch == "/":
                if (p_seg | w_seg) & _SEG_DOTDOT:
                    return True
                pat = _JSON_SQUOTE_PLAIN_FAST if q_state == _Q_JSON_SQUOTE else _SQUOTE_PLAIN_FAST
                m = pat.match(text, pos)
                end = m.end() if m is not None else pos + 1
                if fast_spans is not None and end > pos + 1:
                    fast_spans[q_state] = (pos, end)
                pos = end
                seg = _SEG_EMPTY if text[pos - 1] == "/" else _SEG_OTHER
                p_seg = seg
                w_seg = seg
            elif ch == "\\":
                if w_seg & _SEG_DOTDOT:
                    return True
                k = 1
                while pos + k < n and text[pos + k] == "\\":
                    k += 1
                if pos + k < n and text[pos + k] == "'":
                    if k % 2 == 1:
                        p_seg = _SEG_OTHER
                        w_seg = _SEG_OTHER
                        pos += k + 1
                    elif q_state == _Q_TRIPLE_SQUOTE:
                        p_seg = _SEG_OTHER
                        w_seg = _SEG_EMPTY
                        pos += k
                    else:
                        q_state = _Q_JSON_UNQUOTED if q_state == _Q_JSON_SQUOTE else _Q_UNQUOTED
                        p_seg = _SEG_OTHER
                        w_seg = _SEG_EMPTY
                        pos += k + 1
                    continue
                if q_state == _Q_JSON_SQUOTE and pos + k < n and text[pos + k] == '"':
                    if k % 2 == 0:
                        q_state = _Q_UNQUOTED
                        p_seg = _SEG_OTHER
                        w_seg = _SEG_EMPTY
                    else:
                        p_seg = _SEG_OTHER
                        w_seg = _SEG_OTHER
                    pos += k + 1
                    continue
                p_seg = _SEG_OTHER
                w_seg = _SEG_EMPTY
                pos += k
            elif ch == ".":
                p_seg = _step_dot(p_seg)
                w_seg = _step_dot(w_seg)
                pos += 1
            else:
                pat = _JSON_SQUOTE_PLAIN_FAST if q_state == _Q_JSON_SQUOTE else _SQUOTE_PLAIN_FAST
                m = pat.match(text, pos)
                end = m.end() if m is not None else pos + 1
                if fast_spans is not None and end > pos + 1:
                    fast_spans[q_state] = (pos, end)
                pos = end
                seg = _SEG_EMPTY if text[pos - 1] == "/" else _SEG_OTHER
                p_seg = seg
                w_seg = seg
        else:
            # _Q_DQUOTE, _Q_ESC_DQUOTE, or _Q_TRIPLE_DQUOTE
            if ch in "\r\n":
                return bool((p_seg | w_seg) & _SEG_DOTDOT)
            if ch == '"':
                if q_state == _Q_TRIPLE_DQUOTE:
                    if text.startswith('"""', pos):
                        q_state = _Q_UNQUOTED
                        pos += 3
                    else:
                        p_seg = _SEG_OTHER
                        w_seg = _SEG_OTHER
                        pos += 1
                else:
                    q_state = _Q_UNQUOTED
                    pos += 1
            elif ch == "/":
                if (p_seg | w_seg) & _SEG_DOTDOT:
                    return True
                m = _DQUOTE_PLAIN_FAST.match(text, pos)
                end = m.end() if m is not None else pos + 1
                if fast_spans is not None and end > pos + 1:
                    fast_spans[q_state] = (pos, end)
                pos = end
                seg = _SEG_EMPTY if text[pos - 1] == "/" else _SEG_OTHER
                p_seg = seg
                w_seg = seg
            elif ch == ".":
                p_seg = _step_dot(p_seg)
                w_seg = _step_dot(w_seg)
                pos += 1
            elif ch == "\\":
                if w_seg & _SEG_DOTDOT:
                    return True
                k = 1
                while pos + k < n and text[pos + k] == "\\":
                    k += 1
                if pos + k < n and text[pos + k] == '"':
                    if k % 2 == 0:
                        if q_state == _Q_TRIPLE_DQUOTE:
                            p_seg = _SEG_OTHER
                            w_seg = _SEG_EMPTY
                            pos += k
                            continue
                        q_state = _Q_UNQUOTED
                        p_seg = _SEG_OTHER
                        w_seg = _SEG_EMPTY
                    elif q_state == _Q_ESC_DQUOTE and k % 4 == 1:
                        if k >= 2:
                            p_seg = _SEG_OTHER
                            w_seg = _SEG_EMPTY
                        q_state = _Q_JSON_UNQUOTED
                    else:
                        p_seg = _SEG_OTHER
                        w_seg = _SEG_OTHER
                    pos += k + 1
                else:
                    p_seg = _SEG_OTHER
                    w_seg = _SEG_EMPTY
                    pos += k
            else:
                m = _DQUOTE_PLAIN_FAST.match(text, pos)
                end = m.end() if m is not None else pos + 1
                if fast_spans is not None and end > pos + 1:
                    fast_spans[q_state] = (pos, end)
                pos = end
                seg = _SEG_EMPTY if text[pos - 1] == "/" else _SEG_OTHER
                p_seg = seg
                w_seg = seg

    if (p_seg | w_seg) & _SEG_DOTDOT:
        return True
    for _bp, _bw, op, ow in brace_stack:
        if (op | ow) & _SEG_DOTDOT:
            return True
    return False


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
    scan_calls = 0
    safe_seen = None
    fast_spans = None
    q_scanner = None
    opp_cache = None
    for match in PATH_START.finditer(text):
        kind = match.lastgroup
        if kind is None or kind == "runner":
            continue
        idx = match.start(kind)
        if idx < pos:
            continue
        if not text.startswith(_CI_WORK_PREFIX, idx):
            return None, None
        if q_scanner is None:
            q_scanner = _QuoteScanner(text)
            fast_spans = [None] * _Q_STATE_COUNT
            opp_cache = [-1, -1, None]
        init_state = q_scanner.state_at(idx)
        scan_calls += 1
        if scan_calls == 2:
            safe_seen = {}
        after = idx + len(_CI_WORK_PREFIX)
        if _has_parent_traversal(text, after, init_state, _SEG_EMPTY, safe_seen, fast_spans):
            return None, None
        inner_state = _inner_opposite_quote(text, idx, init_state, opp_cache)
        if inner_state is not None:
            scan_calls += 1
            if safe_seen is None:
                safe_seen = {}
            if _has_parent_traversal(text, after, inner_state, _SEG_EMPTY, safe_seen, fast_spans):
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
    scan_calls = 0
    safe_seen = None
    fast_spans = None
    q_scanner = None
    opp_cache = None
    for match in PATH_START.finditer(text):
        kind = match.lastgroup
        if kind is None:
            continue
        if kind != "runner":
            return True
        idx = match.start("runner")
        if q_scanner is None:
            q_scanner = _QuoteScanner(text)
            fast_spans = [None] * _Q_STATE_COUNT
            opp_cache = [-1, -1, None]
        init_state = q_scanner.state_at(idx)
        scan_calls += 1
        if scan_calls == 2:
            safe_seen = {}
        after = match.end()
        if _has_parent_traversal(text, after, init_state, _SEG_OTHER, safe_seen, fast_spans):
            return True
        inner_state = _inner_opposite_quote(text, idx, init_state, opp_cache)
        if inner_state is not None:
            scan_calls += 1
            if safe_seen is None:
                safe_seen = {}
            if _has_parent_traversal(text, after, inner_state, _SEG_OTHER, safe_seen, fast_spans):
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
