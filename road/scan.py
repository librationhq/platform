#!/usr/bin/env python3
"""road/scan.py: fast O(N) change scan for key shapes and personal home-directory paths, and safe
one-line output formatting (`shown`) called by `road/check-fast`, `road/decide.py`, and
`road/approval_status.py`.

Threat-Model Boundary (Founder Ruling E2 & #762):
  `road/scan.py` is a compact, auditable, strictly O(N)-CPU / O(N)-RAM fast guard against
  accidental personal home-directory leaks, standard encodings/URIs (RFC 3986 UTF-8
  percent-encoding, JSON/JS/Python string escapes including UTF-16 surrogate pairs and named
  `\\N{...}` escapes), and invisible Unicode/ANSI tricks in repository files, symlink targets,
  commit messages, and CI summaries. It is intentionally NOT a Turing-complete multi-language
  de-obfuscator for adversarial Ruby/Perl/cmd/shell polyglots — those are stopped by exact-head
  independent review and isolated execution runners. Safe CI/runner root exemptions fail closed
  using single-pass span masking with zero multi-language lexers.

The key and secret shapes (`KEYS`) are the landing tool's disclosure scan's (`tools/landing/scan.py`),
which leaves the tree. A finding never prints a matched secret or personal path.

ONE kind of path is not opened and not tested: one the CALLER says is the founder's own (`his`;
`road/check-fast` passes the path map's answer, class `WALL-FOUNDER`). Nothing here decides that
from a name: a folder that only looks like one of his is scanned like any other.
Standard library only; runs on Python 3.12+."""
import os
import re
import unicodedata
from urllib.parse import unquote

KEYS = re.compile(
    r"AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----|gh[pousr]_[A-Za-z0-9]{30,}"
    r"|xox[abpr]-[A-Za-z0-9-]{10,}|sk-[A-Za-z0-9]{32,}|AIza[0-9A-Za-z_-]{35}"
)
CONTROL = re.compile(r"[\x00-\x1f\x7f]")

# Mathematically equivalent O(N) fast-path prefilters.
_FAST_HINT = re.compile(r"[/\\~%]")
_RAW_HINT = re.compile(r"~|users|home", re.IGNORECASE)

# Stage 1: ANSI CSI/OSC/DCS/ESC/caret sequences + C0/C1 controls (incl. bare ESC, CR, NEL) +
# all Unicode Cf & Default-Ignorables (U+17B4..U+17B5, U+180B..U+180F, U+200B..U+200F,
# U+202A..U+202E, U+2060..U+206F, U+FE00..U+FE0F, U+FEFF, U+1BCA0..U+1BCA3, U+E0001..U+E01EF).
_ANSI_CSI_BODY = r"[\x30-\x3f]*+[\x20-\x2f]*+(?!\^\[\[)[\x40-\x7e]"
# Structured ANSI sequences that NEVER eat an ASCII letter or `.`/`/` after a bare `\x1b`:
# includes CSI, OSC, DCS/SOS/PM/APC, 3+-byte ISO-2022/DEC (`\x1b[\x20-\x2d]+[\x30-\x7e]`),
# 2-byte ESC+digit/punct (`\x1b[\x30-\x3f]`), C1 equivalents, and caret `^[[`.
_ANSI_STRUCT_PAT = (
    rf"(?:\x1b(?:\[{_ANSI_CSI_BODY}|\][^\x07\x1b\x9c\n]*+(?:\x07|\x1b\\|\x9c)"
    rf"|[PX^_][^\x1b\x9c\n]*+(?:\x1b\\|\x9c)|[\x20-\x24\x26-\x2d]++[\x30-\x5b\x5d-\x7d]|[\x30-\x3f])"
    rf"|\x9b{_ANSI_CSI_BODY}|\x9d[^\x07\x1b\x90\x98\x9b-\x9f\n]*+(?:\x9c|\x07|\x1b\\)"
    rf"|[\x90\x98\x9e\x9f][^\x1b\x90\x98\x9b-\x9f\n]*+(?:\x9c|\x1b\\)"
    rf"|\^\[\[{_ANSI_CSI_BODY})"
)
_ANSI_ESC_PAT = (
    rf"(?:{_ANSI_STRUCT_PAT}"
    rf"|\x1b(?:[\x20-\x2f]++[\x30-\x7e]|[\x40-\x4f\x51-\x57\x59-\x5a\x5c\x60-\x7e]))"
)
_ANSI_STRUCT_RE = re.compile(_ANSI_STRUCT_PAT)
_ANSI_ESC_RE = re.compile(_ANSI_ESC_PAT)
_UNICODE_INVIS_CLS = (
    r"\u00ad\u034f\u0600-\u0605\u061c\u06dd\u070f\u0890\u0891\u08e2"
    r"\u115f\u1160\u17b4\u17b5\u180b-\u180f\u200b-\u200f\u202a-\u202e\u2060-\u206f"
    r"\u3164\ufe00-\ufe0f\ufeff\uffa0\ufff9-\ufffb"
    r"\U000110bd\U000110cd\U00013430-\U0001343f\U0001bca0-\U0001bca3\U0001d173-\U0001d17a"
    r"\U000e0001-\U000e007f\U000e0100-\U000e01ef"
)
_INVIS_CTRL_CLS = rf"\x00-\x08\x0b-\x1f\x7f-\x9f{_UNICODE_INVIS_CLS}"
_PRE_ANSI_INVIS_CLS = rf"\x00-\x06\x08\x0b-\x1a\x1c-\x1f\x7f-\x8f\x91-\x97\x99\x9a{_UNICODE_INVIS_CLS}"
_PRE_ANSI_INVIS_RE = re.compile(rf"[{_PRE_ANSI_INVIS_CLS}]++")
_CSI_TAB_RE = re.compile(r"(?:\x1b\[|\x9b|\^\[\[)[\x20-\x3f\t]++")
_BARE_ESC_RE = re.compile(r"\x1b(?!(?:[\x20-\x24\x26-\x2d]++[\x30-\x5b\x5d-\x7d]|[\x30-\x3f\[P\]X_]))")
_OSC_DCS_RE = re.compile(r"\x1b[\]PX^_]|[\x90\x98\x9d-\x9f]")
_RAW_INVIS_RUN = re.compile(rf"(?:{_ANSI_STRUCT_PAT}|[{_INVIS_CTRL_CLS}])++")
_STRIP_ANY = re.compile(rf"(?:{_ANSI_ESC_PAT}|[{_INVIS_CTRL_CLS}])")
_STRIP_RUN = re.compile(rf"(?:{_ANSI_ESC_PAT}|[{_INVIS_CTRL_CLS}])++")
_ANSI_BOUNDARY = re.compile(
    r"(?:[\\/]{2}|[\\/]\.[\\/]|[\\/](?i:users|home|mnt|cygdrive|system|volumes|device|globalroot|unc|volume)(?=[\\/]|$)"
    r"|[\\/][A-Za-z][\\/](?:\.[\\/]|(?i:users)(?=[\\/]|$))"
    r"|[\\/]\?\?(?=[\\/])|~|[A-Za-z]:(?:[\\/]|\.[\\/]|(?i:users)[\\/])|(?i:file:)"
    r"|%[0-9A-Fa-f]|\\[uUxN/0-7]"
    r"|\.\.[\\/](?:[\\/]|\.[\\/]|(?i:users|home|mnt|cygdrive|system|volumes|[a-z][\\/])))"
)

# Stage 2: RFC 3986 UTF-8 percent-encoding + unified JSON/JS/Python string escapes.
_PCT_RE = re.compile(r"%[0-9A-Fa-f]{2}")
_HAS_ESC_RE = re.compile(r"\\(?:[uUxN/abefnrtvE0-7])")
_WS_ESC_RE = re.compile(r"(?<!\\n)(?<!\\r)(?<!\\t)(?:\\[nrt])++(?=[/\\~.]|[A-Za-z]:)")
_ESC_RE = re.compile(
    r"\\(?:u([dD][89abAB][0-9A-Fa-f]{2})\\u([dD][cdefCDEF][0-9A-Fa-f]{2})"
    r"|u([0-9A-Fa-f]{4})|u\{([0-9A-Fa-f]++)\}|U([0-9A-Fa-f]{8})|x([0-9A-Fa-f]{2})"
    r"|N\{([A-Za-z0-9 -]{1,80})\}|([/\\abefnrtvE])|([0-3][0-7]{2}|[0-7]{1,2}))"
)
_ESC_SIMPLE = {
    "/": "/", "\\": "\\", "a": "\x07", "b": "\x08", "e": "\x1b", "E": "\x1b",
    "f": "\x0c", "n": "\n", "r": "\r", "t": "\t", "v": "\x0b",
}

# Stage 3: Clean O(N) home-path matcher (linear/possessive quantifiers throughout).
_PSEP = r"/++(?:\./++)*+"
_WSEP = r"[\\/]++(?:\.[\\/]++)*+"
_USER = r"(?:\.?[\w][\w.-]*+)"
_HOME_USER_W = rf"(?:{_PSEP}{_USER}|{_WSEP}(?![nrt](?=$|[^\w./\\-])){_USER})"
_APFS = rf"(?i:System{_WSEP}Volumes{_WSEP}Data{_WSEP})"
_VOLUMES = rf"(?i:Volumes{_WSEP}[^\s\"'<>|`\\/]++(?: [^\s\"'<>|`\\/]++)*+{_WSEP})"
_WSL_MNT = rf"(?i:(?:(?:mnt|cygdrive){_WSEP})?[a-z]{_WSEP})"
_WSL_DISTRO = r"[^\s\"'<>|`\\/]++(?: [^\s\"'<>|`\\/]++)*+"
_UNC_HOST = r"(?:\[[0-9A-Fa-f:.]++(?:%[A-Za-z0-9._-]++)?\]|[A-Za-z0-9._-]++(?:@(?:(?i:SSL)|\d++))*+)"
_DAV_SHARE = rf"(?:(?i:DavWWWRoot){_WSEP})?(?:(?i:[a-z]\$){_WSEP})?"
_HOME_SHARE = r"(?i:users\$?|home[s\$]?)"
_FILE_SCHEME = r"(?i:(?:[a-z0-9+.-]{1,15}-)?file:)"
_FILE_STOP = r"(?i:file:(?:[\\/]|[a-z][:|]))"
_FILE_STOP_RE = re.compile(_FILE_STOP)
_DRIVE_STOP = r"[A-Za-z]:(?:[\\/]|\.[\\/]|(?i:users)[\\/])"
_DRIVE_USERS_RE = re.compile(rf"[A-Za-z]:(?:{_WSEP}|(?:\.[\\/]++)++)?(?i:users){_WSEP}{_USER}")
_NON_FILE_URL = (
    r"(?i:(?![a-z0-9+.-]{0,15}file:)[a-z][a-z0-9+.-]{0,15}+://)"
    r"(?:[A-Za-z0-9._%+-]++(?::[A-Za-z0-9._%+-]*+)?@)?"
    r"(?!(?i:wsl(?:\.localhost|\$)(?:[/:]|$)))"
    rf"(?:\[[0-9A-Fa-f:.]++(?:%[A-Za-z0-9._-]++)?\]|(?:(?!{_FILE_STOP})[A-Za-z0-9.-]|_(?=[A-Za-z0-9.-])(?!{_FILE_STOP}))++)(?::\d++)?"
    rf"(?:/(?!\\|{_DRIVE_STOP}|{_FILE_STOP})(?:(?!{_FILE_STOP}|{_DRIVE_STOP})[A-Za-z0-9._~%+@-])*+)*+"
)
_NON_FILE_URL_RE = re.compile(_NON_FILE_URL)
_TILDE_HOME = (
    rf"~(?:[^\W\d][\w.-]{{0,31}}+{_WSEP}"
    rf"(?:\.[\w.-]|[\w-]++(?:\.[^\W\d]|{_WSEP}[\w.-])|[^\W\d][\w-]{{2,}}+|[^\x00-\x7f][\w-]*+)"
    rf"|{_WSEP}(?:(?!\.\.{_WSEP})[^/\s\"'<>|`\\~]++{_WSEP})*+\.\.{_WSEP}(?:\.\.{_WSEP})*+{_USER})"
)
_FILE_URI_BODY = (
    rf"(?:[\\/]{{2,}}+(?i:wsl(?:\.localhost|\$)){_WSEP}{_WSL_DISTRO}{_WSEP}"
    rf"(?:(?i:mnt{_WSEP}[a-z]{_WSEP})?(?i:users)|(?i:home)){_WSEP}{_USER}"
    rf"|(?:[\\/]{{2}}[^/\s\"'<>|`\\]*+{_WSEP}|{_WSEP})"
    rf"(?:(?:{_APFS}|{_VOLUMES})(?i:users|home){_WSEP}{_USER}"
    rf"|(?:{_WSL_MNT})?(?i:users){_WSEP}{_USER}"
    rf"|(?i:home){_WSEP}{_USER}"
    rf"|{_TILDE_HOME}"
    rf"|(?:(?:\?{{1,2}}|\.)[\\/]++)?[A-Za-z][:|](?:{_WSEP}|(?:\.[\\/]++)++)?(?i:users){_WSEP}{_USER}"
    rf"|{_DAV_SHARE}{_HOME_SHARE}{_WSEP}{_USER}"
    rf"|(?:(?:\?{{1,2}}|\.)[\\/]++(?i:UNC)[\\/]++)?{_UNC_HOST}{_WSEP}{_DAV_SHARE}{_HOME_SHARE}{_WSEP}{_USER})"
    rf"|[A-Za-z][:|](?:{_WSEP}|(?:\.[\\/]++)++)?(?i:users){_WSEP}{_USER})"
)
_MACOS_RUNNER = "/".join(("", "Users", "libration-ci"))
_GHA_MACOS_RUNNER = "/".join(("", "Users", "runner"))
_CI_WORK_PREFIX = "/".join(("", "home", "runner", "work", ""))
_UNC_TAIL = (
    rf"(?:(?i:wsl(?:\.localhost|\$)){_WSEP}{_WSL_DISTRO}{_WSEP}(?:(?i:mnt{_WSEP}[a-z]{_WSEP})?(?i:users)|(?i:home))"
    rf"|{_UNC_HOST}{_WSEP}{_DAV_SHARE}{_HOME_SHARE}){_WSEP}{_USER}"
)

PATH_START = re.compile(
    rf"(?=[/\\~A-Za-z.])(?:(?:(?<![\w./\\~])|(?<=_)(?=[/\\~A-Za-z])|(?<=~~)(?=[/\\A-Za-z]|~(?:[^\W\d]|[/\\]))|(?<=\\)(?=~))"
    rf"(?:"
    rf"(?P<safe>(?:{_MACOS_RUNNER}|{_GHA_MACOS_RUNNER})(?=$|[\s/\"'<>|`;)&\]}}:,\\])|{_CI_WORK_PREFIX})"
    rf"|(?P<home>"
    rf"(?:(?<=:)(?:/(?!\/)|/{{3,}}+|\\++|/[\\/]++(?<!//))|(?<!:)[\\/]++)(?:\.[\\/]++)*+"
    rf"(?:(?:{_APFS}|{_VOLUMES})(?i:users|home){_HOME_USER_W}|(?:{_WSL_MNT})?(?i:users){_WSEP}{_USER}|(?i:home){_HOME_USER_W})"
    rf"|(?:[\\/]++(?:\?{{1,2}}|\.)[\\/]++)?[A-Za-z]:(?:{_WSEP}|(?:\.[\\/]++)++)?(?i:users){_WSEP}{_USER}"
    rf"|(?:(?<=:)(?:(?:\\++|/{{3,}}+)(?:\?{{1,2}}|\.)[\\/]++(?i:UNC)[\\/]++|[\\/]{{2,}}+)"
    rf"|(?<!:)(?:[\\/]++(?:\?{{1,2}}|\.)[\\/]++(?i:UNC)[\\/]++|[\\/]{{2,}}+))"
    rf"(?i:wsl(?:\.localhost|\$)){_WSEP}{_WSL_DISTRO}{_WSEP}(?:(?i:mnt{_WSEP}[a-z]{_WSEP})?(?i:users)|(?i:home)){_WSEP}{_USER}"
    rf"|(?:(?<=:)(?:(?:\\++|/{{3,}}+)(?:\?{{1,2}}|\.)[\\/]++(?i:UNC)[\\/]++|\\{{2,}}+|/{{3,}}+)"
    rf"|(?<!:)(?:[\\/]++(?:\?{{1,2}}|\.)[\\/]++(?i:UNC)[\\/]++|[\\/]{{2,}}+))"
    rf"{_UNC_HOST}{_WSEP}{_DAV_SHARE}{_HOME_SHARE}{_WSEP}{_USER}"
    rf"|[\\/]++(?:(?:\?{{1,2}}|\.)[\\/]++)?(?:(?i:GLOBALROOT){_WSEP})?"
    rf"(?:(?i:Device){_WSEP}(?:(?i:Mup|LanmanRedirector){_WSEP}{_UNC_TAIL}"
    rf"|[A-Za-z0-9._-]++{_WSEP}(?:[A-Za-z0-9._-]++{_WSEP})?{_HOME_SHARE}{_WSEP}{_USER})"
    rf"|(?i:Volume)\{{[0-9A-Fa-f-]++\}}{_WSEP}{_HOME_SHARE}{_WSEP}{_USER})"
    rf"|{_TILDE_HOME})"
    rf"|{_NON_FILE_URL})"
    rf"|(?P<home_f>(?:(?<![A-Za-z0-9]){_FILE_SCHEME}|(?i:file:)(?=[\\/]{{2}})){_FILE_URI_BODY})"
    rf"|(?P<home_p>(?:(?<![\w.~])|(?<=_)|(?<=~~))\.\.{_WSEP}(?:(?:{_APFS}|{_VOLUMES})(?i:users|home)|(?:{_WSL_MNT})?(?i:users)|(?i:home)){_WSEP}{_USER})"
    rf"|(?P<home_w>[\\/][A-Za-z]:(?:{_WSEP}|(?:\.[\\/]++)++)?(?i:users){_WSEP}{_USER})"
    rf"|(?P<home_u>/\\{{2,}}+(?:(?:\?{{1,2}}|\.)[\\/]++(?i:UNC)[\\/]++)?{_UNC_TAIL}))"
)

# Stage 4: Strict fail-closed standalone-literal exemption rules.
# Stops before `-`, `@`, `_` immediately followed by `/` or `\` so a safe tail never swallows
# an adjacent PATH_START boundary (e.g. a safe root followed by `-/<root>/<acct>`).
_SAFE_TAIL_RE = re.compile(r"(?:[A-Za-z0-9./]|[-@_](?![/\\]))*+")
_SAFE_END_DELIM = frozenset(" \t\r\n\"'<>|`;)&]}:,")
_SAFE_QUOTE_AFTER = frozenset(" \t\r\n,)]};:")
_SAFE_QUOTE_BEFORE = frozenset(" \t\r\n([{=:,")
_TRAVERSAL_SEG_RE = re.compile(r"(?:^|/)\.\.?(?:/|$)")
_UNSAFE_EXEMPT_LINE_RE = re.compile(r'\.\.|\$\(|\$\{|\+|\?|\{(?![ \t]*"[A-Za-z0-9_.-]++"[ \t]*:)|""|\'\'|"\'|\'"')
_MD_BOLD_RE = re.compile(r"(?<!/)\*\*[A-Za-z][A-Za-z0-9 \u2192&-]*+\*\*(?!/)")
_MD_CODE_SPAN_RE = re.compile(r"(?:^|(?<=[\s(]))`[A-Za-z0-9._/@: -]++`(?=$|[\s.,;:)])")
_UNSAFE_MD_CHARS_RE = re.compile(r'["$|;&<>\\`%]')


class _ExemptCtx:
    """Lazy O(N) per-line state for Stage 4 standalone-literal exemption checks."""

    __slots__ = ("line_ok", "has_bt", "md_safe", "md_spans", "md_pos")

    def __init__(self, text):
        self.md_pos = 0
        self.md_spans = ()
        self.md_safe = False
        if _UNSAFE_EXEMPT_LINE_RE.search(text) is not None:
            self.line_ok = self.has_bt = False
            return
        # Clean standalone exempt lines never contain ANSI/control/invisible characters (except trailing CR).
        if _STRIP_ANY.search(text.rstrip("\r")) is not None:
            self.line_ok = self.has_bt = False
            return
        no_bold = _MD_BOLD_RE.sub("", text) if "**" in text else text
        self.line_ok = "*" not in no_bold
        self.has_bt = "`" in text
        if self.line_ok and self.has_bt:
            self.md_spans = tuple((m.start(), m.end()) for m in _MD_CODE_SPAN_RE.finditer(text))
            rem = _MD_CODE_SPAN_RE.sub("", no_bold)
            if "://" in rem:
                rem = _NON_FILE_URL_RE.sub("", rem)
            self.md_safe = _UNSAFE_MD_CHARS_RE.search(rem) is None

    def in_md_span(self, idx, end):
        spans, p = self.md_spans, self.md_pos
        while p < len(spans) and spans[p][1] <= idx:
            p += 1
        self.md_pos = p
        return p < len(spans) and spans[p][0] < idx and end < spans[p][1]


def _boundary_space(clean, offsets):
    """Insert a single space before strip offsets that start a home-path root after a word/path char."""
    b_parts, prev = [], 0
    n = len(clean)
    for off in offsets:
        if prev < off < n and (clean[off - 1].isalnum() or clean[off - 1] in "_./\\~"):
            if _ANSI_BOUNDARY.match(clean, off) is not None:
                b_parts.extend((clean[prev:off], " "))
                prev = off
    if prev == 0:
        return None
    b_parts.append(clean[prev:])
    return "".join(b_parts)


def _peel_and_strip(seed, esc_re, run_re):
    """Peel up to 12 layers of nested ANSI while preserving exact strip-site offsets in O(N),
    then strip remaining controls/invisibles in one O(N) pass. Returns [clean, spaced, b_text]."""
    cur, marks = seed, []
    for _ in range(12):
        parts, new_marks = [], []
        pos = out_len = mi = 0
        n_marks = len(marks)
        matched = False
        for m in esc_re.finditer(cur):
            matched = True
            s, e = m.start(), m.end()
            while mi < n_marks and marks[mi] <= s:
                if marks[mi] >= pos:
                    new_marks.append(out_len + (marks[mi] - pos))
                mi += 1
            if s > pos:
                parts.append(cur[pos:s])
                out_len += s - pos
            new_marks.append(out_len)
            while mi < n_marks and marks[mi] <= e:
                mi += 1
            pos = e
        if not matched:
            break
        while mi < n_marks:
            if marks[mi] >= pos:
                new_marks.append(out_len + (marks[mi] - pos))
            mi += 1
        if pos < len(cur):
            parts.append(cur[pos:])
        cur = "".join(parts)
        marks = new_marks

    # Final O(N) strip of any remaining controls/invisibles, merging preserved ANSI marks.
    parts, final_marks = [], []
    pos = out_len = mi = 0
    n_marks = len(marks)
    has_rem = False
    for m in run_re.finditer(cur):
        has_rem = True
        s, e = m.start(), m.end()
        while mi < n_marks and marks[mi] <= s:
            if marks[mi] >= pos:
                final_marks.append(out_len + (marks[mi] - pos))
            mi += 1
        if s > pos:
            parts.append(cur[pos:s])
            out_len += s - pos
        final_marks.append(out_len)
        while mi < n_marks and marks[mi] <= e:
            mi += 1
        pos = e
    if has_rem:
        while mi < n_marks:
            if marks[mi] >= pos:
                final_marks.append(out_len + (marks[mi] - pos))
            mi += 1
        if pos < len(cur):
            parts.append(cur[pos:])
        clean = "".join(parts)
    else:
        clean = cur
        final_marks = marks

    out = [clean]
    if final_marks:
        b_text = _boundary_space(clean, final_marks)
        if b_text is not None and b_text != clean:
            out.append(b_text)
    spaced = run_re.sub(" ", seed)
    if spaced != clean and spaced not in out:
        out.append(spaced)
    return out


def _strip_compact(text, include_btext_canon=False):
    """Stage 1: Strip ANSI escapes, C0/C1 controls (incl. CR, NEL, bare ESC, TAB inside CSI),
    and Unicode Cf/Default-Ignorables. Returns (canonical_for_frontier, all_variants_to_check)
    so the Stage 1 x Stage 2 frontier stays strictly tiny (1-3 canonical strings per step) with
    zero cap-saturation blind spots."""
    if _STRIP_ANY.search(text) is None:
        return (), ()
    all_out, seen = [], {text}
    canon, canon_seen = [], {text}

    def add(v):
        if v not in seen:
            seen.add(v)
            all_out.append(v)

    def add_canon(v):
        add(v)
        if v not in canon_seen:
            canon_seen.add(v)
            canon.append(v)

    def emit(seed, record_canon=False):
        primary = _peel_and_strip(seed, _ANSI_ESC_RE, _STRIP_RUN)
        for v in primary:
            add(v)
        if record_canon and primary:
            add_canon(primary[0])
            if include_btext_canon and len(primary) > 1:
                add_canon(primary[1])
        if _BARE_ESC_RE.search(seed) is not None and _RAW_INVIS_RUN.search(seed) is not None:
            bare = _peel_and_strip(seed, _ANSI_STRUCT_RE, _RAW_INVIS_RUN)
            for v in bare:
                add(v)
            if record_canon and bare:
                add_canon(bare[0])
                if include_btext_canon and len(bare) > 1:
                    add_canon(bare[1])

    # Determine deepest pre-cleaned seed (non-ANSI invisibles, CSI TAB, and CSI BEL/ST).
    pre_clean = _PRE_ANSI_INVIS_RE.sub("", text) if _PRE_ANSI_INVIS_RE.search(text) is not None else text
    if "\t" in pre_clean and ("\x1b[" in pre_clean or "\x9b" in pre_clean or "^[[" in pre_clean):
        pre_clean = _CSI_TAB_RE.sub(lambda m: m.group(0).replace("\t", ""), pre_clean)
    bel_clean = pre_clean
    if ("\x07" in pre_clean or "\x9c" in pre_clean) and (
        "\x1b[" in pre_clean or "\x9b" in pre_clean or "^[[" in pre_clean
    ):
        bel_clean = pre_clean.replace("\x07", "").replace("\x9c", "")

    # Pass 1: primary peel preserving OSC/DCS \x07/\x9c terminators.
    emit(text, record_canon=(pre_clean == text and bel_clean == text))
    # Pass 2: pre-strip non-ANSI C0/C1/DEL/CR/NEL/Unicode invisibles (+ TAB inside CSI).
    # Skip redundant intermediate peel if bel_clean strictly supersedes it (no OSC/DCS present).
    if pre_clean != text and (bel_clean == pre_clean or _OSC_DCS_RE.search(pre_clean) is not None):
        add(pre_clean)
        if _STRIP_ANY.search(pre_clean) is not None:
            emit(pre_clean, record_canon=(bel_clean == pre_clean))
        else:
            add_canon(pre_clean)
    # Pass 3: strip VT100 BEL (\x07) / C1 ST (\x9c) inside CSI when CSI + BEL/ST co-occur.
    if bel_clean != pre_clean:
        add(bel_clean)
        if _STRIP_ANY.search(bel_clean) is not None:
            emit(bel_clean, record_canon=True)
        else:
            add_canon(bel_clean)
    return canon, all_out


def _decode_esc_match(m):
    if m.group(1) is not None:
        hi, lo = int(m.group(1), 16), int(m.group(2), 16)
        return chr(0x10000 + ((hi - 0xD800) << 10) + (lo - 0xDC00))
    hx = m.group(3) or m.group(5) or m.group(6)
    if hx is None and m.group(4) is not None:
        hx = m.group(4).lstrip("0") or "0"
        if len(hx) > 6:
            return m.group(0)
    if hx is not None:
        cp = int(hx, 16)
        return chr(cp) if cp <= 0x10FFFF and not (0xD800 <= cp <= 0xDFFF) else m.group(0)
    if m.group(7) is not None:
        try:
            return unicodedata.lookup(m.group(7))
        except KeyError:
            return m.group(0)
    if m.group(8) is not None:
        return _ESC_SIMPLE[m.group(8)]
    if m.group(9) is not None and (val := int(m.group(9), 8)) <= 0xFF:
        return chr(val)
    return m.group(0)


def _decode_stage2_fp(text, checked):
    """Stage 2: Combined bounded fixed-point decoder alternating RFC 3986 UTF-8 percent-decoding
    and JSON/JS/Python string-escape decoding (up to 3 iterations x 3 passes each), checking
    every intermediate string with allow_exempt=False. Returns (hit, final_or_none)."""
    cur = text
    for _ in range(3):
        prev = cur
        if "%" in cur and _PCT_RE.search(cur) is not None:
            for _ in range(3):
                dec = unquote(cur, errors="replace")
                if dec == cur:
                    break
                cur = dec
                if cur not in checked:
                    checked.add(cur)
                    if _has_home_path_raw(cur):
                        return True, cur
                if "%" not in cur or _PCT_RE.search(cur) is None:
                    break
        if "\\" in cur and _HAS_ESC_RE.search(cur) is not None:
            if "\\n" in cur or "\\r" in cur or "\\t" in cur:
                ws = _WS_ESC_RE.sub(" ", cur)
                if ws != cur and ws not in checked:
                    checked.add(ws)
                    if _has_home_path_raw(ws):
                        return True, ws
            for _ in range(3):
                dec = _ESC_RE.sub(_decode_esc_match, cur)
                if dec == cur:
                    break
                cur = dec
                if cur not in checked:
                    checked.add(cur)
                    if _has_home_path_raw(cur):
                        return True, cur
                if "\\" not in cur or _HAS_ESC_RE.search(cur) is None:
                    break
        if cur == prev:
            break
    return False, (cur if cur != text else None)


def _safe_match_end(text, match):
    return _SAFE_TAIL_RE.match(text, match.end("safe")).end()


def _check_safe_exempt(text, match, ctx):
    """Stage 4: Fail-closed O(1)-amortized standalone-literal check for safe CI/runner roots.
    Returns (is_exempt, end)."""
    end = _safe_match_end(text, match)
    if not ctx.line_ok:
        return False, end
    root = match.group("safe")
    idx = match.start("safe")
    if end < len(text):
        ch_end = text[end]
        if ch_end == "\\":
            if (
                end + 1 >= len(text)
                or text[end + 1] not in "nrt"
                or (end + 2 < len(text) and text[end + 2].isalnum())
            ):
                return False, end
        elif ch_end == ":":
            # Reject adjacent Windows drive / drive-relative user paths or file: URIs.
            if end >= 2 and text[end - 2] in "/.-_@" and _DRIVE_USERS_RE.match(text, end - 1) is not None:
                return False, end
            if end >= 4 and text[end - 4 : end].lower() == "file" and _FILE_STOP_RE.match(text, end - 4) is not None:
                return False, end
        elif ch_end not in _SAFE_END_DELIM:
            return False, end
        elif ch_end in ('"', "'") and end + 1 < len(text) and text[end + 1] not in _SAFE_QUOTE_AFTER:
            return False, end
    if idx >= 2 and text[idx - 1] in ('"', "'") and text[idx - 2] not in _SAFE_QUOTE_BEFORE:
        return False, end
    subpath = text[match.end("safe") : end]
    if subpath and _TRAVERSAL_SEG_RE.search(subpath) is not None:
        return False, end
    if ctx.has_bt:
        # Command substitution is forbidden for hosted CI/runner roots; only allow plain
        # Markdown inline-code spans wrapping the repo's documented macOS runner account.
        if root != _MACOS_RUNNER or not ctx.md_safe or not ctx.in_md_span(idx, end):
            return False, end
    return True, end


def _has_home_path_raw(text):
    """Strict O(N) raw matcher with allow_exempt=False (used on all decoded/stripped/masked strings)."""
    if not _RAW_HINT.search(text):
        return False
    pos, n = 0, len(text)
    while pos < n and (match := PATH_START.search(text, pos)) is not None:
        if match.lastgroup is not None:
            return True
        pos = max(match.end(), pos + 1)
    return False


def _scan_raw_safe_spans(text):
    """Single-pass O(N) raw scan advancing past each verified safe span.
    Returns (unsafe_found, safe_spans_list)."""
    if not _RAW_HINT.search(text):
        return False, ()
    ctx = None
    spans = []
    pos, n = 0, len(text)
    while pos < n and (match := PATH_START.search(text, pos)) is not None:
        kind = match.lastgroup
        if kind is None:
            pos = max(match.end(), pos + 1)
            continue
        if kind != "safe":
            return True, ()
        if ctx is None:
            ctx = _ExemptCtx(text)
        ok, end = _check_safe_exempt(text, match, ctx)
        if not ok:
            return True, ()
        spans.append((match.start("safe"), end))
        pos = max(end, pos + 1)
    return False, spans


def _mask_spans(text, spans):
    """Replace verified raw safe spans with `/ci-safe` in O(N) time and O(N) RAM."""
    parts, pos = [], 0
    for s, e in spans:
        if s > pos:
            parts.append(text[pos:s])
        parts.append("/ci-safe")
        pos = e
    if pos < len(text):
        parts.append(text[pos:])
    return "".join(parts)


def has_home_path(text):
    """Return True if `text` contains a personal home-directory path (or a non-standalone,
    traversing, or obfuscated CI/runner path)."""
    if not _FAST_HINT.search(text):
        return False
    unsafe, safe_spans = _scan_raw_safe_spans(text)
    if unsafe:
        return True
    base = _mask_spans(text, safe_spans) if safe_spans else text

    # Globally deduplicated, strictly bounded alternating Stage 1 (S) <-> Stage 2 (D) closure
    # (all checks run with allow_exempt=False). Because there are only two canonical fixed-point
    # operators (D = combined pct/esc fixed point, S = deepest Stage 1 strip), the full 4-step
    # closure (D->S->D->S and S->D->S->D) is algebraically bounded to a tiny constant number of
    # passes with zero cap-saturation blind spots and strict O(N) CPU & O(N) RAM.
    checked = {base}
    stripped_done = set()
    decoded_done = set()

    def apply_strip(s, include_btext=False):
        if s in stripped_done or _STRIP_ANY.search(s) is None:
            return False, ()
        stripped_done.add(s)
        canon, variants = _strip_compact(s, include_btext_canon=include_btext)
        for v in variants:
            if v not in checked:
                checked.add(v)
                if _has_home_path_raw(v):
                    return True, ()
        return False, canon

    def apply_decode(s):
        if s in decoded_done or ("%" not in s and "\\" not in s):
            return False, None
        decoded_done.add(s)
        return _decode_stage2_fp(s, checked)

    # Path A (Decode-first): D(base) -> S -> D -> S
    hit, d1 = apply_decode(base)
    if hit:
        return True
    if d1 is not None:
        hit, s_after_d1 = apply_strip(d1, include_btext=True)
        if hit:
            return True
        for s1 in s_after_d1:
            hit, d2 = apply_decode(s1)
            if hit:
                return True
            if d2 is not None:
                hit, _ = apply_strip(d2)
                if hit:
                    return True

    # Path B (Strip-first): S(base) -> D -> S -> D
    hit, s0_list = apply_strip(base, include_btext=True)
    if hit:
        return True
    for s0 in s0_list:
        hit, d1b = apply_decode(s0)
        if hit:
            return True
        if d1b is not None:
            hit, s2_list = apply_strip(d1b, include_btext=True)
            if hit:
                return True
            for s2 in s2_list:
                hit, _ = apply_decode(s2)
                if hit:
                    return True
    return False


def _mask_ci_workspace(text):
    """Stage 5 helper: Single-pass O(N) masking of clean standalone CI workspace prefixes in
    diagnostic output (`shown()` only) to `[ci-workspace]/`, using `ci_workspace/` in the
    post-mask check text so nested repo directories stay readable while spoofed literal prefixes
    still redact. Returns `(None, None)` to fail closed."""
    if _CI_WORK_PREFIX not in text:
        return text, text
    if _STRIP_ANY.search(text) is not None or "\\" in text or _PCT_RE.search(text) is not None:
        return None, None
    display_out, check_out = [], []
    out_pos = pos = 0
    n, ctx = len(text), None
    while pos < n and (match := PATH_START.search(text, pos)) is not None:
        kind = match.lastgroup
        if kind is None:
            pos = max(match.end(), pos + 1)
            continue
        if kind != "safe":
            return None, None
        ctx = ctx or _ExemptCtx(text)
        ok, end = _check_safe_exempt(text, match, ctx)
        if not ok:
            return None, None
        if match.group("safe") == _CI_WORK_PREFIX:
            idx = match.start("safe")
            if idx >= out_pos:
                display_out.append(text[out_pos:idx])
                check_out.append(text[out_pos:idx])
                cur = idx
                while text.startswith(_CI_WORK_PREFIX, cur):
                    display_out.append("[ci-workspace]/")
                    check_out.append("ci_workspace/")
                    cur += len(_CI_WORK_PREFIX)
                out_pos = cur
                pos = max(end, cur)
                continue
        pos = max(end, pos + 1)
    if out_pos == 0:
        return text, text
    display_out.append(text[out_pos:])
    check_out.append(text[out_pos:])
    return "".join(display_out), "".join(check_out)


def shown(text, also="\\|`"):
    """An author-chosen text (a file name, a status's words) as it may be printed on one line of a
    job's output or summary. Personal home-directory paths are redacted; standalone CI workspace
    roots are masked to `[ci-workspace]/`. Control/unprintable characters, every character of
    `also`, and angle brackets become escapes, and `##[` is neutralized to `#\\x23[`."""
    text = str(text)
    display, check = _mask_ci_workspace(text)
    if display is None or has_home_path(check):
        return "[redacted home-directory path]"
    if display.isprintable() and "<" not in display and ">" not in display and not any(ch in display for ch in also):
        out = display
    else:
        out = "".join(
            c if c.isprintable() and c not in also and c not in "<>" else
            f"\\x{ord(c):02x}" if ord(c) < 256 else f"\\u{ord(c):04x}" if ord(c) < 65536 else f"\\U{ord(c):08x}"
            for c in display
        )
    return out.replace("##[", "#\\x23[")


def scan_text(label, text):
    """Report each finding by class and line number without echoing the matched value."""
    found = []
    for i, line in enumerate(text.split("\n"), 1):
        if KEYS.search(line):
            found.append(f"key shape at {label}:{i}")
        if has_home_path(line):
            found.append(f"home-directory path at {label}:{i} (use a relative path or an environment variable)")
    return found


def scan_change(tree, changes, messages=(), his=lambda path: False):
    """changes: (status, path) of the change; messages: its commit messages; his(path): the caller's
    word that a path is the founder's own, the ONLY paths left unopened and untested. -> findings."""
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
