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
import json
import os
import re

KEYS = re.compile(r"AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----|gh[pousr]_[A-Za-z0-9]{30,}"
                  r"|xox[abpr]-[A-Za-z0-9-]{10,}|sk-[A-Za-z0-9]{32,}|AIza[0-9A-Za-z_-]{35}")
# Punctuation can delimit a path unless it continues an ordinary path component or separator.
# Consume the route separator after a bracketed URL authority, where the closing bracket is URL syntax.
# Exclude only the exact dedicated public CI runner service account under macOS `/Users/` (`/Users/libration-ci`)
# when not traversing out of it via `..`. All quantifiers are linear/possessive to avoid ReDoS.
_EMPTY_Q = r"(?:\.|\"\"|''|\$''|\\\"\\\"|\\'\\')"
_PSEP = rf"(?:\\?/)++(?:{_EMPTY_Q}(?:\\?/)++)*+"
_WSEP = r"[\\/]++(?:\.[\\/]++)*+"
_FILE_SCHEME = r"(?i:(?:[a-z0-9+.-]{1,15}-)?file:)"
_FILE_AUTH = rf"(?:{_FILE_SCHEME}(?:\\?/){{2}}(?:[^/\s\"'<>|`\\]*+))"
_POSIX_ROOT = (
    rf"(?:{_FILE_AUTH}{_PSEP}"
    rf"|{_FILE_SCHEME}{_PSEP}"
    rf"|(?<=:)(?:\\?/){{3,}}+(?:\.(?:\\?/)++)*+(?:{_EMPTY_Q}(?:\\?/)++){{0,4}}+"
    rf"|(?<!:)(?:\\?/){{2,}}+(?:\.(?:\\?/)++)*+(?:{_EMPTY_Q}(?:\\?/)++){{0,4}}+"
    rf"|\\?/(?:\.(?:\\?/)++)*+(?:{_EMPTY_Q}(?:\\?/)++){{0,4}}+)"
)
_APFS_PREFIX = rf"(?i:System{_PSEP}Volumes{_PSEP}Data{_PSEP})"
_WSL_PREFIX = rf"(?i:(?:(?:mnt|cygdrive){_PSEP})?[a-z]{_PSEP})"
_WIN_EXT = r"(?:[\\/]++(?:(?:\?{1,2}|\.)[\\/]++)?)?"
_UNC_HOST = r"[A-Za-z0-9._-]++"
_BRACE_USER = (
    r"\{(?:"
    r"(?:[^\s<>|`\\/},]++|\\[^\r\n])*+,"
    r"|(?:[^\s<>|`\\/}.]++|\\[^\r\n])*+\.\."
    r")"
)
_GLOB_USER = r"\[(?:\[:[a-z]++:\]|[^\]\s/\\]|\\[^\r\n])++\]"
_EXTGLOB_USER = r"[?*@+!]\([^)\r\n/\\]++\)"
_USER_ATOM = rf"(?:[\w-]|%[0-9A-Fa-f]{{2}}|{_GLOB_USER}|{_EXTGLOB_USER}|[?*])"
_QDOT_PREFIX = r"(?:\$?\\{0,2}\"\.++\\{0,2}\"|\$?'\.++')++"
_USER = (
    rf"(?:\.*+{_USER_ATOM}"
    rf"|{_QDOT_PREFIX}(?:{_USER_ATOM}|{_BRACE_USER})"
    rf"|\.?\\{{1,2}}[\w-]"
    rf"|\\{{1,2}}\.{_USER_ATOM}"
    rf"|\$'(?:\\(?:x[0-9A-Fa-f]{{1,2}}|u[0-9A-Fa-f]{{4}}|U[0-9A-Fa-f]{{8}}|[0-7]{{1,3}}|[^\r\n.])|\.*+[\w-])"
    rf"|\.?(?:\$?\\{{0,2}}[\"'])++(?:\.?\\{{1,2}}[\w-]|\.*+{_USER_ATOM}|{_BRACE_USER})"
    rf"|\.?{_BRACE_USER})"
)
_WSL2_DISTRO = r"[^\s\"'<>|`\\/]++(?: [^\s\"'<>|`\\/]++)*+"
_WSL2_UNC = (
    r"(?:(?<!:)[\\/]++(?:\?{1,2}|\.)[\\/]++(?i:UNC)[\\/]++|(?<!:)[\\/]{2,}+|(?i:file:[\\/]{2,}+))"
    rf"(?i:wsl(?:(?:\.|%2e)localhost|\$|%24)){_WSEP}{_WSL2_DISTRO}{_WSEP}"
    rf"(?:(?:(?i:mnt{_WSEP}[a-z]{_WSEP})?(?i:users))|(?i:home)){_WSEP}{_USER}"
)
_WIN_UNC = (
    rf"(?:(?<!:)[\\/]++(?:\?{{1,2}}|\.)[\\/]++(?i:UNC)[\\/]++"
    rf"|(?i:file:[\\/]{{2,}}+)"
    rf"|(?<!:)[\\/]{{2,}}+)"
    rf"{_UNC_HOST}{_WSEP}(?:(?i:[a-z]\$){_WSEP})?(?i:users\$?|home){_WSEP}{_USER}"
)
_WIN_NT_DEV = (
    rf"(?:[\\/]++(?:(?:\?{{1,2}}|\.)[\\/]++)?(?:(?i:GLOBALROOT){_WSEP})?)"
    rf"(?:(?i:Device){_WSEP}(?:(?i:Mup|LanmanRedirector){_WSEP}{_UNC_HOST}{_WSEP}(?:(?i:[a-z]\$){_WSEP})?|[A-Za-z0-9._-]++{_WSEP})"
    rf"|(?i:Volume)\{{[0-9A-Fa-f-]++\}}{_WSEP})(?i:users\$?|home){_WSEP}{_USER}"
)
_FILE_URI_BODY = (
    rf"(?:(?:(?:\\?/){{2}}[^/\s\"'<>|`\\]*+{_PSEP}|{_PSEP})"
    rf"(?:{_APFS_PREFIX}(?i:users|home)|(?:{_WSL_PREFIX})?(?i:users)|(?i:home)){_PSEP}{_USER}"
    rf"|(?:(?:\\?/){{2}}[^/\s\"'<>|`\\]*+[\\/]++(?:(?:\?{{1,2}}|\.)[\\/]++)?|[\\/]*+)(?i:[a-z](?:[:|]|%3a|%7c)){_WSEP}(?i:users){_WSEP}{_USER}"
    rf"|[\\/]{{2,}}+(?:(?:\?{{1,2}}|\.)[\\/]++(?i:UNC)[\\/]++)?(?i:wsl(?:(?:\.|%2e)localhost|\$|%24)){_WSEP}{_WSL2_DISTRO}{_WSEP}"
    rf"(?:(?:(?i:mnt{_WSEP}[a-z]{_WSEP})?(?i:users))|(?i:home)){_WSEP}{_USER}"
    rf"|[\\/]{{2,}}+(?:(?:\?{{1,2}}|\.)[\\/]++(?i:UNC)[\\/]++)?{_UNC_HOST}{_WSEP}(?:(?i:[a-z]\$){_WSEP})?(?i:users\$?|home){_WSEP}{_USER})"
)
_TQ = r"(?:\$?\\{0,2}[\"'])"
_TILDE_DOTDOT = (
    r"(?:"
    rf"{_TQ}{{0,2}}\.\.{_TQ}{{0,2}}"
    rf"|{_TQ}{{0,2}}\\?\.\\{{1,2}}\.{_TQ}{{0,2}}"
    rf"|{_TQ}{{0,2}}\\{{1,2}}\.\\{{0,2}}\.{_TQ}{{0,2}}"
    rf"|{_TQ}{{0,2}}\\?\.{_TQ}{{1,2}}\\?\.{_TQ}{{0,2}}"
    r"|\$'(?:\\(?:[xX]0*+2[eE]|u0*+2[eE]|0*+56)|\.)++'"
    r"|\.(?:\?|\[(?:\[:[a-z]++:\]|[^\]\s/\\~])++\]|[?*@+!]\([^)\r\n/\\~]*+\))"
    r"|(?:[?*\[]|[?*@+!]\([^)\r\n/\\~]*+\))\."
    r"|\$\([^\r\n)~]++\)"
    r"|`[^\r\n`~]++`"
    r")"
)
_TILDE_SEG_ATOM = (
    r"(?:[^\s\"'<>|`\\/~{]++"
    r"|\"[^\r\n\"/~]++\""
    r"|'[^\r\n'/~]++'"
    r"|\"\"|''"
    r"|\\[^\r\n/~])"
)
_TILDE_PLAIN_SEG = rf"(?!{_TILDE_DOTDOT}(?:\\?/|$)){_TILDE_SEG_ATOM}++"
_TILDE_BRACE = (
    r"(?:\$?\\{0,2}[\"'])*+\.?\{(?:"
    r"(?:[^\s<>|`\\/},~]++|\\[^\r\n~])*+,"
    r"|(?:[^\s<>|`\\/}.~]++|\\[^\r\n~])*+\.\."
    r")"
)
_TILDE_USER = (
    r"~(?:"
    rf"[A-Za-z][A-Za-z0-9._-]{{0,31}}+{_PSEP}(?:\.[\w.-]|[\w-]++(?:\.[A-Za-z]|{_PSEP}[\w.-]))"
    rf"|{_PSEP}(?:{_TILDE_PLAIN_SEG}{_PSEP})*+"
    rf"(?:{_TILDE_DOTDOT}{_PSEP}(?:{_TILDE_DOTDOT}{_PSEP})*+{_USER}|{_TILDE_BRACE})"
    r")"
)
_FILE_STOP = r"(?i:file:(?:[\\/]|[a-z](?:[:|]|%3a|%7c)))"
_NON_FILE_URL = (
    r"(?i:(?!file:|[a-z0-9+.-]{1,15}-file:)[a-z][a-z0-9+.-]{0,15}+://)"
    r"(?:[A-Za-z0-9._%+-]++(?::[A-Za-z0-9._%+-]*+)?@)?"
    r"(?:\[[0-9A-Fa-f:.]++(?:%[A-Za-z0-9._-]++)?\]|(?:[A-Za-z0-9.-]++|_(?=[A-Za-z0-9.-]))++)(?::\d++)?"
    r"(?!\\|:[\\/])"
    rf"(?:/(?!{_FILE_STOP})(?:~(?=[A-Za-z0-9._-]))?(?:(?![a-zA-Z]:[\\/]|{_FILE_STOP})(?:[A-Za-z0-9.%+@-]|_(?=[A-Za-z0-9.%+@-])))*+)*+"
)
_ANSI_CSI_BODY = r"[\x30-\x3f]*+[\x20-\x2f]*+[\x40-\x7e]"
_ANSI_ESC_PREFIX = r"(?:x1[bB]|u001[bB]|u\{0*+1[bB]\}|U0000001[bB]|0{0,2}33|[eE])"
_ANSI_ESC_OSC_STOP = (
    rf"(?:x07|u0007|u\{{0*+7\}}|U00000007|0{{0,2}}7|a"
    rf"|x9[08b-fB-F]|u009[08b-fB-F]|u\{{0*+9[08b-fB-F]\}}|U0000009[08b-fB-F]"
    rf"|{_ANSI_ESC_PREFIX})"
)
_ANSI_ESC_OSC_TERM = (
    rf"(?:\\{{1,2}}(?:x07|u0007|u\{{0*+7\}}|U00000007|0{{0,2}}7|a"
    rf"|x9[cC]|u009[cC]|u\{{0*+9[cC]\}}|U0000009[cC]"
    rf"|{_ANSI_ESC_PREFIX}\\{{1,2}})"
    rf"|\x07|\x9c|\x1b\\)"
)
_ANSI_ESC_PAT = (
    rf"(?:"
    rf"\x1b(?:\[{_ANSI_CSI_BODY}"
    rf"|\][^\x07\x1b\x9c\r\n]*+(?:\x07|\x1b\\|\x9c)"
    rf"|[PX^_][^\x1b\x9c\r\n]*+(?:\x1b\\|\x9c)"
    rf"|[\x20-\x2f]*+[\x30-\x7e])"
    rf"|\x9b{_ANSI_CSI_BODY}"
    rf"|\x9d[^\x07\x1b\x90\x98\x9b-\x9f\r\n]*+(?:\x9c|\x07|\x1b\\)"
    rf"|[\x90\x98\x9e\x9f][^\x1b\x90\x98\x9b-\x9f\r\n]*+(?:\x9c|\x1b\\)"
    rf"|\^\[(?:\[{_ANSI_CSI_BODY}"
    rf"|\](?:[^\x07\r\n^]++|\^(?!\[|G))*+(?:\^G|\^\[\\|\x07)"
    rf"|[()][A-Za-z0-9])"
    rf"|\\{{1,2}}(?=[xXuU03eE])(?:"
    rf"{_ANSI_ESC_PREFIX}"
    rf"(?:\[{_ANSI_CSI_BODY}"
    rf"|\](?:[^\x07\x1b\x9c\\\r\n]++|\\+(?=\\)|\\(?!\\?{_ANSI_ESC_OSC_STOP}))*+{_ANSI_ESC_OSC_TERM}"
    rf"|[PX^_](?:[^\x1b\x9c\\\r\n]++|\\+(?=\\)|\\(?!\\?{_ANSI_ESC_OSC_STOP}))*+{_ANSI_ESC_OSC_TERM}"
    rf"|[()*+][A-Za-z0-9]|[78DEHM=>c])"
    rf"|(?:x9[bB]|u009[bB]|u\{{0*+9[bB]\}}|U0000009[bB]){_ANSI_CSI_BODY}"
    rf"|(?:x9[dD]|u009[dD]|u\{{0*+9[dD]\}}|U0000009[dD])(?:[^\x07\x1b\x9c\\\r\n]++|\\+(?=\\)|\\(?!\\?{_ANSI_ESC_OSC_STOP}))*+{_ANSI_ESC_OSC_TERM}"
    rf"|(?:x9[08eEfF]|u009[08eEfF]|u\{{0*+9[08eEfF]\}}|U0000009[08eEfF])(?:[^\x1b\x9c\\\r\n]++|\\+(?=\\)|\\(?!\\?{_ANSI_ESC_OSC_STOP}))*+{_ANSI_ESC_OSC_TERM}"
    rf")"
    rf")"
)
_ANSI_ESC = re.compile(_ANSI_ESC_PAT)
_C1_CTRL = re.compile(r"[\x80-\x9f]")
_INVIS_CTRL_CLS = (
    r"\x00-\x08\x0b\x0c\x0e-\x1a\x1c-\x1f\x7f-\x84\x86-\x9f"
    r"\u00ad\u034f\u061c\u180e\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufe00-\ufe0f\ufeff"
)
_INVIS_CTRL = re.compile(rf"[{_INVIS_CTRL_CLS}]")
_STRIP_ANY = re.compile(rf"(?:{_ANSI_ESC_PAT}|[{_INVIS_CTRL_CLS}])")
_STRIP_RUN = re.compile(rf"(?:{_ANSI_ESC_PAT}|[{_INVIS_CTRL_CLS}])++")
_PARENT_DOTDOT = rf"(?:\.\.{_WSEP}|(?:\\{{1,2}}\.\\{{0,2}}\.|\.\\{{1,2}}\.){_PSEP})"
_ANSI_PATH_BOUNDARY = re.compile(
    rf"(?:[\\/]{{2,}}|[\\/](?i:users|home|mnt|cygdrive|system|device|unc|volume)\b"
    rf"|[\\/][A-Za-z][\\/](?i:users)\b"
    rf"|[\\/]\?\?(?=[\\/])"
    rf"|(?i:System){_WSEP}(?i:Volumes){_WSEP}(?i:Data){_WSEP}"
    rf"|[\\/]\.[\\/]|~|[A-Za-z]:[\\/]|(?i:file:)|{_PARENT_DOTDOT})"
)
_MACOS_RUNNER = "/".join(("", "Users", "libration-ci"))
_JSON_WS_LB = (
    r"(?:(?<=\\[nrtfbv0])"
    r"|(?<=\\\^@)"
    r"|(?<=\\x(?:0[0-9a-fA-F]|1[0-9a-fA-F]|20|7[fF]|85|[aA]0))"
    r"|(?<=\\u00(?:0[0-9a-fA-F]|1[0-9a-fA-F]|20|7[fF]|85|[aA]0))"
    r"|(?<=\\u1680)"
    r"|(?<=\\u20(?:0[0-9aAbB]|2[89fF]|5[fF]))"
    r"|(?<=\\u3000)"
    r"|(?<=\\u[fF][eE][fF]{2})"
    r"|(?<=\\U000000(?:0[0-9a-fA-F]|1[0-9a-fA-F]|20|7[fF]|85|[aA]0))"
    r"|(?<=\\U00001680)"
    r"|(?<=\\U000020(?:0[0-9aAbB]|2[89fF]|5[fF]))"
    r"|(?<=\\U00003000))"
)
PATH_START = re.compile(
    rf"(?=[/\\~A-Za-z])(?<!\\)(?:(?<![\w./~])|(?<=_)|(?<=~~)|(?<=[\w]~)|(?<![/~])(?=~)|{_JSON_WS_LB})(?:"
    rf"(?P<runner>{_MACOS_RUNNER}(?=$|[\s/\\\"'<>|`;)&\]}}:,]))"
    rf"|(?P<home>"
    rf"{_POSIX_ROOT}(?:{_APFS_PREFIX}(?i:users|home)|(?:{_WSL_PREFIX})?(?i:users)|(?i:home)){_PSEP}{_USER}"
    rf"|{_APFS_PREFIX}(?i:users|home){_PSEP}{_USER}"
    rf"|(?:{_FILE_AUTH}[\\/]++(?:(?:\?{{1,2}}|\.)[\\/]++)?|{_FILE_SCHEME}[\\/]*+)(?i:[a-z](?:[:|]|%3a|%7c)){_WSEP}(?i:users){_WSEP}{_USER}"
    rf"|{_WIN_EXT}(?i:[a-z]:){_WSEP}(?i:users){_WSEP}{_USER}"
    rf"|{_WSL2_UNC}"
    rf"|{_WIN_UNC}"
    rf"|{_WIN_NT_DEV}"
    rf"|{_TILDE_USER}"
    r")"
    rf"|{_NON_FILE_URL}"
    r")"
    rf"|(?P<home_f>(?=[fF])(?:(?<![A-Za-z0-9_])|{_JSON_WS_LB})(?i:file:){_FILE_URI_BODY})"
    rf"|(?P<home_p>(?=\.\.|\\{{1,2}}\.|\.\\)(?:(?<![\w.~])|(?<=_)|(?<=~~)|(?<=[\w]~)|{_JSON_WS_LB}){_PARENT_DOTDOT}"
    rf"(?:{_APFS_PREFIX}(?i:users|home)|(?:{_WSL_PREFIX})?(?i:users)|(?i:home)){_WSEP}{_USER})"
    rf"|(?P<home_w>[\\/][A-Za-z]:{_WSEP}(?i:users){_WSEP}{_USER})"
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

_UNQUOTED_PLAIN = re.compile(rf'[^\s{_INVIS_CTRL_CLS}\x1b\x85"\'<>|`\\/.;()&\[\]}}{{,:$%?*]++')
_UNQUOTED_PLAIN_FAST = re.compile(rf'[^\s{_INVIS_CTRL_CLS}\x1b\x85"\'<>|`\\.;()&\[\]}}{{,:$%?*]++')
_NON_PLAIN = frozenset('"\'<>|`\\.;()&[]}{,:$%?*')

_ESCAPED_DOT_RE = re.compile(
    r"(?i:\\(?:x\{?0*+2e\}?|u\{?0*+2e\}?|U0*+2e|o\{0*+56\}|0*+56|N\{FULL STOP\})"
    r"|%2(?:52)*+e|%(?:c0|e0%80)%ae|%25(?:c0%25|e0%2580%25)ae"
    r"|&#(?:0*+46|x0*+2e)(?:;|\b)|&period;)"
)
_DOT_SPLIT_RE = re.compile(
    rf'\.[\\"\'`{{}}$(),^%!\[\]?*;|><&{_INVIS_CTRL_CLS}\x1b\x85]'
    rf'|[\\"\'{{}}$(),^%!\[\]?;|><&{_INVIS_CTRL_CLS}\x1b\x85]\.'
    r'|`\.(?![ \t])|\s\.\s|(?<=[/.\"\'\\{},\]?])[?*\[]|[?*@+!]\('
)
_RISKY_BACKTICK_RE = re.compile(r"``|(?<![\s(])`(?!$|\s|[.,;:)\]]{1,2}(?:$|\s))")
_HAS_DECODE_ESC_RE = re.compile(r"\\(?:[uUx/]|[0-1][0-7]{2}|[1-7][0-7])")
_ESC_DECODE_RE = re.compile(
    r"\\(?:"
    r"u00([0-7][0-9A-Fa-f])"
    r"|u\{0*+([0-7]?[0-9A-Fa-f])\}"
    r"|U000000([0-7][0-9A-Fa-f])"
    r"|x([0-7][0-9A-Fa-f])"
    r"|(/)"
    r"|([0-1][0-7]{2}|[1-7][0-7]?)"
    r"|(u00[aA]0|u1680|u20(?:0[0-9aAbB]|2[89fF]|5[fF])|u3000|u[fF][eE][fF]{2}"
    r"|U00001680|U000020(?:0[0-9aAbB]|2[89fF]|5[fF])|U00003000)"
    r")"
)
_SHELL_SEG_Q_RE = re.compile(
    r"(?<=[/\\])"
    r"(?:[A-Za-z0-9._-]++|\$?\\?\"[A-Za-z0-9._-]*+\\?\"|\$?'[A-Za-z0-9._-]*+')++"
    r"(?=[/\\])"
)
_SEG_QUOTE_STRIP_RE = re.compile(r"\$?\\?\"([A-Za-z0-9._-]*+)\\?\"|\$?'([A-Za-z0-9._-]*+)'")
_SHELL_DIR_BS_RE = re.compile(r"(?<=/)(?:\\{0,2}[A-Za-z]){3,8}(?=/)")
_SHELL_BRACE_SEG_RE = re.compile(r"(?<=[/\\])[^/\s\\{]*+\{[^/\s\\]++(?=[/\\])")
_SHELL_ROOT_DIRS = frozenset({"users", "home", "system", "volumes", "data", "mnt", "cygdrive"})
_JS_REGEX_KEYWORDS = frozenset({
    "return", "typeof", "case", "yield", "await", "throw", "void", "in", "of", "delete", "new", "else", "do",
})
_QUAD_DQ_COMMENT_TAIL = re.compile(r"[ \t]*#[^\r\n\"']*\Z")
_QUAD_DQ_PY_ASSIGN = re.compile(r"[ \t]+=[ \t]+\Z")
_SCAN_OUTSIDE = re.compile(r'["\'{\\#/`]')
_SCAN_DQUOTE = re.compile(r'["\\\n$`]')
_SCAN_TRIPLE_DQUOTE = re.compile(r'["\\]')
_SCAN_JSON_DQUOTE = re.compile(r'["\'\\\n$`#/]')
_SCAN_SQUOTE = re.compile(r"['\\\n`]")
_SCAN_TRIPLE_SQUOTE = re.compile(r"['\\]")

_P_OUTSIDE = 0
_P_IN_DQUOTE = 1
_P_IN_SQUOTE = 2
_P_IN_TRIPLE_DQUOTE = 3
_P_IN_TRIPLE_SQUOTE = 4
_P_POISONED = 5


def _inner_opposite_quote(*_args, **_kwargs):
    return None


def _has_py_ft_prefix(text, pos):
    p = pos - 1
    has_ft = False
    while p >= 0 and text[p] in "rRuUbBfFtT":
        if text[p] in "fFtT":
            has_ft = True
        p -= 1
    return has_ft and (p < 0 or not (text[p].isalnum() or text[p] == "_"))


def _scan_js_regex_slash(text, pos, lim, target, in_json=False):
    if pos > 0:
        prev_ch = text[pos - 1]
        if prev_ch.isalpha():
            w = pos - 1
            lo = pos - 7 if pos > 7 else 0
            while w > lo and (text[w - 1].isalnum() or text[w - 1] == "_"):
                w -= 1
            if (w > 0 and (text[w - 1].isalnum() or text[w - 1] == "_")) or text[w:pos] not in _JS_REGEX_KEYWORDS:
                return False, pos + 1
        elif prev_ch.isdigit() or prev_ch in "_.":
            return False, pos + 1
    j = pos + 1
    in_cls = False
    first_q = -1
    while j < lim:
        c = text[j]
        if c == "\\":
            if in_json and j + 1 < lim and text[j + 1] == '"':
                if first_q == -1:
                    first_q = j
                j += 2
                continue
            j += 2
            continue
        if in_cls:
            if c == "]":
                in_cls = False
            elif c in ('"', "'") and first_q == -1:
                first_q = j
            j += 1
            continue
        if c == "[":
            in_cls = True
            j += 1
            continue
        if c in ('"', "'"):
            if first_q == -1:
                first_q = j
            j += 1
            continue
        if c == "/":
            if first_q != -1:
                return True, target
            return False, j
        j += 1
    if first_q == -1:
        return False, lim
    if in_cls and text.find("/", first_q + 1, lim) != -1:
        return True, target
    return False, first_q


class _ScanCtx:
    """Lazy, strictly O(N) per-text context with a forward-only 6-state fail-closed prefix cursor."""

    __slots__ = (
        "text", "n", "last_dot1", "last_dot_dd", "_next_dot_split",
        "last_dollar", "last_backtick", "_next_risky_bt", "_next_nl",
        "dot_escape", "first_dquote", "last_dquote",
        "first_squote", "last_squote", "checked_plain_until",
        "pos", "state", "seen_lbrace", "outside_since",
        "in_json_str", "json_esc_dq_open", "json_sq_open",
        "quad_dq_closed", "_json_obj_valid",
    )

    def __init__(self, text):
        self.text = text
        self.n = len(text)
        last1 = text.rfind(".")
        self.last_dot1 = last1
        self.last_dot_dd = text.rfind("..") if last1 > 0 else -1
        self._next_dot_split = -1
        self.last_dollar = text.rfind("$")
        self.last_backtick = text.rfind("`")
        self._next_risky_bt = self.n if self.last_backtick < 0 else -1
        self._next_nl = -1
        self.dot_escape = bool(_ESCAPED_DOT_RE.search(text))
        fdq = text.find('"')
        self.first_dquote = fdq if fdq >= 0 else self.n
        self.last_dquote = text.rfind('"') if fdq >= 0 else -1
        fsq = text.find("'")
        self.first_squote = fsq if fsq >= 0 else self.n
        self.last_squote = text.rfind("'") if fsq >= 0 else -1
        self.checked_plain_until = -1
        self.pos = 0
        self.state = _P_OUTSIDE
        self.seen_lbrace = False
        self.outside_since = 0
        self.in_json_str = False
        self.json_esc_dq_open = False
        self.json_sq_open = False
        self.quad_dq_closed = False
        self._json_obj_valid = None

    def has_dot_risk_from(self, pos):
        if pos <= self.last_dot_dd:
            return True
        if pos <= self.last_dollar:
            return True
        if self.last_backtick >= pos:
            if self.last_backtick > pos and (
                self.text[pos] != "`"
                or self.first_dquote < pos
                or self.first_squote < pos
                or self.last_squote > pos
            ):
                return True
            if self._next_risky_bt < pos:
                m = _RISKY_BACKTICK_RE.search(self.text, pos)
                self._next_risky_bt = m.start() if m is not None else self.n
            if self._next_risky_bt < self.n:
                return True
        if self._next_dot_split < pos:
            m = _DOT_SPLIT_RE.search(self.text, pos)
            self._next_dot_split = m.start() if m is not None else self.n
        return self._next_dot_split < self.n

    def is_valid_json_obj(self):
        if self._json_obj_valid is None:
            s = self.text.strip()
            if s.startswith("{") and s.endswith("}"):
                try:
                    obj = json.loads(s)
                except (ValueError, RecursionError):
                    self._json_obj_valid = False
                else:
                    self._json_obj_valid = isinstance(obj, dict)
            else:
                self._json_obj_valid = False
        return self._json_obj_valid

    def advance_to(self, target):
        if self.pos > target:
            return _P_POISONED
        text = self.text
        n = self.n
        pos = self.pos
        state = self.state
        seen_lbrace = self.seen_lbrace
        outside_since = self.outside_since
        in_json_str = self.in_json_str
        json_esc_dq_open = self.json_esc_dq_open
        json_sq_open = self.json_sq_open
        quad_dq_closed = self.quad_dq_closed

        while pos < target:
            if state == _P_POISONED:
                pos = target
                break
            if state == _P_OUTSIDE:
                m = _SCAN_OUTSIDE.search(text, pos, target)
                if m is None:
                    pos = target
                    break
                pos = m.start()
                ch = text[pos]
                if ch == "{":
                    seen_lbrace = True
                    pos += 1
                elif ch == "#":
                    nl = text.find("\n", pos + 1, target)
                    end_comment = nl if nl != -1 else target
                    if text.find('"', pos + 1, end_comment) != -1 or text.find("'", pos + 1, end_comment) != -1:
                        state = _P_POISONED
                        pos = target
                        break
                    pos = (nl + 1) if nl != -1 else target
                elif ch == "/":
                    if pos + 1 < n and text[pos + 1] == "*":
                        end_c = text.find("*/", pos + 2, target)
                        end_span = end_c if end_c != -1 else target
                        if text.find('"', pos + 2, end_span) != -1 or text.find("'", pos + 2, end_span) != -1:
                            state = _P_POISONED
                            pos = target
                            break
                        pos = (end_c + 2) if end_c != -1 else target
                    elif pos + 1 < n and text[pos + 1] == "/" and (pos == 0 or text[pos - 1] != ":"):
                        nl = text.find("\n", pos + 2, target)
                        end_comment = nl if nl != -1 else target
                        if text.find('"', pos + 2, end_comment) != -1 or text.find("'", pos + 2, end_comment) != -1:
                            state = _P_POISONED
                            pos = target
                            break
                        pos = (nl + 1) if nl != -1 else target
                    else:
                        if self._next_nl < pos + 1:
                            nl = text.find("\n", pos + 1)
                            self._next_nl = nl if nl != -1 else n
                        lim = self._next_nl if self._next_nl < target else target
                        poison, pos = _scan_js_regex_slash(text, pos, lim, target)
                        if poison:
                            state = _P_POISONED
                            break
                elif ch == "`":
                    bt_end = text.find("`", pos + 1, target)
                    if bt_end == -1:
                        state = _P_POISONED
                        pos = target
                        break
                    if (
                        text.find('"', pos + 1, bt_end) != -1
                        or text.find("'", pos + 1, bt_end) != -1
                        or text.find("\\", pos + 1, bt_end) != -1
                    ):
                        state = _P_POISONED
                        pos = target
                        break
                    pos = bt_end + 1
                elif ch == "\\":
                    pos += 2 if pos + 1 < n else 1
                elif ch == '"':
                    if _has_py_ft_prefix(text, pos):
                        state = _P_POISONED
                        pos = target
                        break
                    if text.startswith('"""', pos):
                        state = _P_IN_TRIPLE_DQUOTE
                        pos += 3
                    else:
                        if seen_lbrace and self.is_valid_json_obj():
                            j = pos - 1
                            while j >= outside_since and text[j] in " \t\r\n":
                                j -= 1
                            if j >= outside_since and text[j] == ":":
                                k = j - 1
                                while k >= 0 and text[k] in " \t\r\n":
                                    k -= 1
                                in_json_str = k >= 0 and text[k] == '"'
                            else:
                                in_json_str = False
                        else:
                            in_json_str = False
                        json_esc_dq_open = False
                        json_sq_open = False
                        state = _P_IN_DQUOTE
                        pos += 1
                else:
                    if (pos > 0 and text[pos - 1] == "$") or _has_py_ft_prefix(text, pos):
                        state = _P_POISONED
                        pos = target
                        break
                    if text.startswith("'''", pos):
                        state = _P_IN_TRIPLE_SQUOTE
                        pos += 3
                    else:
                        state = _P_IN_SQUOTE
                        pos += 1
            elif state == _P_IN_SQUOTE:
                m = _SCAN_SQUOTE.search(text, pos, target)
                if m is None:
                    pos = target
                    break
                pos = m.start()
                if text[pos] != "'":
                    state = _P_POISONED
                    pos = target
                    break
                state = _P_OUTSIDE
                pos += 1
                outside_since = pos
            elif state == _P_IN_TRIPLE_SQUOTE:
                m = _SCAN_TRIPLE_SQUOTE.search(text, pos, target)
                if m is None:
                    pos = target
                    break
                pos = m.start()
                if text[pos] == "\\":
                    state = _P_POISONED
                    pos = target
                    break
                k = 1
                while pos + k < n and text[pos + k] == "'":
                    k += 1
                if k == 3:
                    state = _P_OUTSIDE
                    pos += 3
                    outside_since = pos
                else:
                    state = _P_POISONED
                    pos = target
                    break
            elif state == _P_IN_TRIPLE_DQUOTE:
                m = _SCAN_TRIPLE_DQUOTE.search(text, pos, target)
                if m is None:
                    pos = target
                    break
                pos = m.start()
                if text[pos] == "\\":
                    state = _P_POISONED
                    pos = target
                    break
                k = 1
                while pos + k < n and text[pos + k] == '"':
                    k += 1
                if k == 3:
                    state = _P_OUTSIDE
                    pos += 3
                    outside_since = pos
                elif k == 4:
                    quad_dq_closed = True
                    state = _P_OUTSIDE
                    pos += 4
                    outside_since = pos
                else:
                    state = _P_POISONED
                    pos = target
                    break
            else:
                if not in_json_str:
                    m = _SCAN_DQUOTE.search(text, pos, target)
                    if m is None:
                        pos = target
                        break
                    pos = m.start()
                    ch = text[pos]
                    if ch in ("\n", "`", "\\"):
                        state = _P_POISONED
                        pos = target
                        break
                    if ch == "$":
                        if pos + 1 < n and text[pos + 1] in ("(", "{"):
                            state = _P_POISONED
                            pos = target
                            break
                        pos += 1
                    else:
                        state = _P_OUTSIDE
                        pos += 1
                        outside_since = pos
                else:
                    m = _SCAN_JSON_DQUOTE.search(text, pos, target)
                    if m is None:
                        pos = target
                        break
                    pos = m.start()
                    ch = text[pos]
                    if ch in ("\n", "`", "#"):
                        state = _P_POISONED
                        pos = target
                        break
                    if ch == "$":
                        if pos + 1 < n and text[pos + 1] in ("(", "{"):
                            state = _P_POISONED
                            pos = target
                            break
                        pos += 1
                    elif ch == "/":
                        if pos + 1 < n and text[pos + 1] == "*":
                            state = _P_POISONED
                            pos = target
                            break
                        if pos + 1 < n and text[pos + 1] == "/" and (pos == 0 or text[pos - 1] != ":"):
                            state = _P_POISONED
                            pos = target
                            break
                        if self._next_nl < pos + 1:
                            nl = text.find("\n", pos + 1)
                            self._next_nl = nl if nl != -1 else n
                        lim = self._next_nl if self._next_nl < target else target
                        poison, pos = _scan_js_regex_slash(text, pos, lim, target, in_json=True)
                        if poison:
                            state = _P_POISONED
                            break
                    elif ch == '"':
                        state = _P_OUTSIDE
                        in_json_str = False
                        json_esc_dq_open = False
                        json_sq_open = False
                        pos += 1
                        outside_since = pos
                    elif ch == "'":
                        if not json_esc_dq_open:
                            if (pos > 0 and text[pos - 1] == "$") or _has_py_ft_prefix(text, pos):
                                state = _P_POISONED
                                pos = target
                                break
                            json_sq_open = not json_sq_open
                        pos += 1
                    else:
                        if json_sq_open or pos + 1 >= n:
                            state = _P_POISONED
                            pos = target
                            break
                        nxt = text[pos + 1]
                        if nxt in ("\\", "u", "U", "n", "r"):
                            state = _P_POISONED
                            pos = target
                            break
                        if nxt == '"':
                            if _has_py_ft_prefix(text, pos):
                                state = _P_POISONED
                                pos = target
                                break
                            json_esc_dq_open = not json_esc_dq_open
                        pos += 2

        self.pos = pos
        self.state = state
        self.seen_lbrace = seen_lbrace
        self.outside_since = outside_since
        self.in_json_str = in_json_str
        self.json_esc_dq_open = json_esc_dq_open
        self.json_sq_open = json_sq_open
        self.quad_dq_closed = quad_dq_closed
        return _P_POISONED if pos > target else state


def _has_parent_traversal(text, idx, after, initial_seg, ctx):
    """Stateless, strictly O(N) closed-allowlist parent-traversal check for exempted runner/CI
    prefixes. Rejects (returns True) unless the plain path tail has no `..` segment AND either
    no subsequent dot-risk/dot-escapes remain or the token strictly matches one of the standalone
    quoted/backtick/unquoted positive allowlist forms."""
    if after < ctx.checked_plain_until:
        return False

    n = ctx.n
    pos = after
    seg = initial_seg
    while pos < n:
        ch = text[pos]
        if ch == ".":
            if seg == _SEG_EMPTY:
                seg = _SEG_DOT
            elif seg == _SEG_DOT:
                seg = _SEG_DOTDOT
            else:
                seg = _SEG_OTHER
            pos += 1
        elif ch == "/":
            if seg == _SEG_DOTDOT:
                return True
            m = _UNQUOTED_PLAIN_FAST.match(text, pos)
            pos = m.end()
            seg = _SEG_EMPTY if text[pos - 1] == "/" else _SEG_OTHER
        elif ch in _NON_PLAIN or ch < " " or "\x7f" <= ch <= "\x9f" or ch.isspace() or _INVIS_CTRL.match(ch) is not None:
            break
        else:
            m = _UNQUOTED_PLAIN_FAST.match(text, pos)
            if m is None:
                break
            pos = m.end()
            seg = _SEG_EMPTY if text[pos - 1] == "/" else _SEG_OTHER

    if seg == _SEG_DOTDOT:
        return True

    end = pos
    if end == n:
        if end > ctx.checked_plain_until:
            ctx.checked_plain_until = end
        return False

    ch_end = text[end]
    if (
        ch_end in "?*[($"
        or (ch_end < " " and ch_end not in "\t\n\r")
        or "\x7f" <= ch_end <= "\x9f"
        or _INVIS_CTRL.match(ch_end) is not None
    ):
        return True

    if seg == _SEG_DOT:
        if ch_end not in (" ", "\t", "\r", "\n"):
            return True
        if not ctx.dot_escape and end > ctx.last_dot1 and not ctx.has_dot_risk_from(end):
            if end > ctx.checked_plain_until:
                ctx.checked_plain_until = end
            return False
        return True

    if not ctx.dot_escape and not ctx.has_dot_risk_from(end):
        if end > ctx.checked_plain_until:
            ctx.checked_plain_until = end
        return False

    # Closed positive allowlist when dot-risk or dot-escapes appear at/after `end`.
    # Allow Case 1: Standalone quoted token (`"..."`, `'...'`, or JSON `\"...\"`).
    qkind = None
    if ch_end == '"' or ch_end == "'":
        qkind = ch_end
        close_end = end + 1
    elif ch_end == "\\" and end + 1 < n and text[end + 1] == '"':
        qkind = '\\"'
        close_end = end + 2

    if qkind is not None:
        if (
            close_end == n
            or text[close_end] in (" ", "\t")
            or (text[close_end] == "," and close_end + 1 < n and text[close_end + 1] in (" ", "\t"))
        ):
            tok_start = idx
            if idx > 0 and text[idx - 1] == "=":
                j = idx - 2
                while j >= 0 and text[j].isascii() and (text[j].isalnum() or text[j] == "_"):
                    j -= 1
                var_start = j + 1
                if var_start <= idx - 2 and not text[var_start].isdigit():
                    tok_start = var_start

            qlen = len(qkind)
            open_pos = tok_start - qlen
            if (
                open_pos >= 0
                and text[open_pos:tok_start] == qkind
                and (open_pos == 0 or text[open_pos - 1] in (" ", "\t"))
            ):
                st = ctx.advance_to(open_pos)
                if qkind == '"':
                    if st == _P_OUTSIDE and (
                        not ctx.quad_dq_closed
                        or (
                            ctx.last_dquote < close_end
                            and _QUAD_DQ_COMMENT_TAIL.match(text, close_end) is not None
                            and _QUAD_DQ_PY_ASSIGN.search(text, ctx.outside_since, open_pos) is not None
                        )
                    ):
                        if end > ctx.checked_plain_until:
                            ctx.checked_plain_until = end
                        return False
                elif qkind == "'":
                    if (
                        (st == _P_OUTSIDE and not ctx.quad_dq_closed)
                        or (st == _P_IN_DQUOTE and ctx.in_json_str and not ctx.json_esc_dq_open and not ctx.json_sq_open)
                    ):
                        if end > ctx.checked_plain_until:
                            ctx.checked_plain_until = end
                        return False
                else:  # '\\"'
                    if st == _P_IN_DQUOTE and ctx.in_json_str and not ctx.json_esc_dq_open and not ctx.json_sq_open:
                        if end > ctx.checked_plain_until:
                            ctx.checked_plain_until = end
                        return False
        return True

    # Allow Case 1b: Standalone symmetric backtick inline-code span outside quotes.
    if ch_end == "`":
        close_end = end + 1
        if (
            close_end == n
            or text[close_end] in (" ", "\t")
            or (text[close_end] in (",", ".") and (close_end + 1 == n or text[close_end + 1] in (" ", "\t")))
        ):
            if idx > 0 and text[idx - 1] == "`" and (idx == 1 or text[idx - 2] in (" ", "\t", "(")):
                if ctx.advance_to(idx - 1) == _P_OUTSIDE and not ctx.quad_dq_closed:
                    if end > ctx.checked_plain_until:
                        ctx.checked_plain_until = end
                    return False
        return True

    # Allow Case 2: Standalone unquoted token delimited by space/tab.
    if ch_end in (" ", "\t") and (idx == 0 or text[idx - 1] in (" ", "\t", "=", ":")):
        if ctx.advance_to(idx) == _P_OUTSIDE and not ctx.quad_dq_closed:
            if end > ctx.checked_plain_until:
                ctx.checked_plain_until = end
            return False

    return True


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
    if _ANSI_ESC.search(text) is not None or _INVIS_CTRL.search(text) is not None or "\x85" in text:
        return None, None
    display_out, check_out = [], []
    pos = 0
    ctx = None
    for match in PATH_START.finditer(text):
        kind = match.lastgroup
        if kind is None or kind == "runner":
            continue
        idx = match.start(kind)
        if idx < pos:
            continue
        if not text.startswith(_CI_WORK_PREFIX, idx):
            return None, None
        if ctx is None:
            ctx = _ScanCtx(text)
        after = idx + len(_CI_WORK_PREFIX)
        if _has_parent_traversal(text, idx, after, _SEG_EMPTY, ctx):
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


def _has_home_path_raw(text):
    ctx = None
    for match in PATH_START.finditer(text):
        kind = match.lastgroup
        if kind is None:
            continue
        if kind != "runner":
            return True
        idx = match.start("runner")
        if ctx is None:
            ctx = _ScanCtx(text)
        if _has_parent_traversal(text, idx, match.end(), _SEG_OTHER, ctx):
            return True
    return False


def _build_ansi_clean_and_spaced(text):
    clean_parts = []
    ansi_offsets = []
    pos = 0
    clean_len = 0
    for m in _STRIP_RUN.finditer(text):
        s, e = m.start(), m.end()
        if s > pos:
            clean_parts.append(text[pos:s])
            clean_len += s - pos
        ansi_offsets.append(clean_len)
        pos = e
    if pos < len(text):
        clean_parts.append(text[pos:])
    clean = "".join(clean_parts)

    spaced_parts = []
    prev = 0
    skip_until = 0
    for off in ansi_offsets:
        if off < skip_until:
            continue
        if off > prev and (clean[off - 1].isalnum() or clean[off - 1] in "_./\\~"):
            bm = _ANSI_PATH_BOUNDARY.match(clean, off)
            if bm is not None:
                spaced_parts.append(clean[prev:off])
                spaced_parts.append(" ")
                prev = off
                skip_until = bm.end()
    if prev == 0:
        return clean, None
    spaced_parts.append(clean[prev:])
    return clean, "".join(spaced_parts)


def _decode_esc_match(m):
    hx = m.group(1) or m.group(2) or m.group(3) or m.group(4)
    if hx is not None:
        return chr(int(hx, 16))
    if m.group(5) is not None:
        return "/"
    oct_s = m.group(6)
    if oct_s is not None:
        val = int(oct_s, 8)
        if 0x20 <= val <= 0x7E:
            return chr(val)
        if 0x09 <= val <= 0x0D:
            return " "
        return m.group(0)
    return " "


def _strip_seg_quotes_bs(s):
    if "\\" in s:
        s = s.replace("\\", "")
    if '"' in s or "'" in s:
        s = _SEG_QUOTE_STRIP_RE.sub(lambda m: m.group(1) if m.group(1) is not None else m.group(2), s)
    return s


def _unwrap_seg_quotes(m):
    g = m.group(0)
    if '"' not in g and "'" not in g:
        return g
    cleaned = _SEG_QUOTE_STRIP_RE.sub(lambda x: x.group(1) if x.group(1) is not None else x.group(2), g)
    return cleaned if cleaned else g


def _unwrap_dir_bs(m):
    g = m.group(0)
    if "\\" in g:
        cleaned = g.replace("\\", "")
        if cleaned.lower() in _SHELL_ROOT_DIRS:
            return cleaned
    return g


def _expand_brace_once(seg):
    i = seg.find("{")
    if i < 0:
        return None
    depth = 0
    parts = []
    start = i + 1
    close = -1
    for j in range(i, len(seg)):
        c = seg[j]
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                parts.append(seg[start:j])
                close = j
                break
        elif c == "," and depth == 1:
            parts.append(seg[start:j])
            start = j + 1
    if close < 0 or len(parts) < 2:
        return None
    return seg[:i], parts, seg[close + 1:]


def _unwrap_brace_seg(m):
    seg = m.group(0)
    if "," not in seg or "}" not in seg:
        return seg
    expanded = _expand_brace_once(seg)
    if expanded is None:
        return seg
    pre, parts, suf = expanded
    pre_c = _strip_seg_quotes_bs(pre)
    suf_c = _strip_seg_quotes_bs(suf)
    if len(pre_c) + len(suf_c) > 8:
        return seg
    for p in parts:
        if "{" in p and "," in p and "}" in p:
            sub = _expand_brace_once(p)
            if sub is not None:
                sp, sparts, ss = sub
                sp_c = _strip_seg_quotes_bs(sp)
                ss_c = _strip_seg_quotes_bs(ss)
                if len(pre_c) + len(sp_c) + len(ss_c) + len(suf_c) <= 8:
                    for item in sparts:
                        if len(item) <= 32:
                            cand = pre_c + sp_c + _strip_seg_quotes_bs(item) + ss_c + suf_c
                            if cand.lower() in _SHELL_ROOT_DIRS:
                                return cand
                continue
        if len(p) <= 32:
            cand = pre_c + _strip_seg_quotes_bs(p) + suf_c
            if cand.lower() in _SHELL_ROOT_DIRS:
                return cand
    return seg


def _unwrap_shell_tokens(text):
    s = text
    if ("/" in s or "\\" in s) and ('"' in s or "'" in s):
        s = _SHELL_SEG_Q_RE.sub(_unwrap_seg_quotes, s)
    if "\\" in s and "/" in s:
        s = _SHELL_DIR_BS_RE.sub(_unwrap_dir_bs, s)
    if "{" in s and "," in s and "}" in s and ("/" in s or "\\" in s):
        s = _SHELL_BRACE_SEG_RE.sub(_unwrap_brace_seg, s)
    return s


def _has_home_path_core(text):
    if _has_home_path_raw(text):
        return True
    if '"' in text or "'" in text or "\\" in text or "{" in text:
        unwrapped = _unwrap_shell_tokens(text)
        if unwrapped != text and _has_home_path_raw(unwrapped):
            return True
    return False


def _has_home_path_no_json(text):
    if _has_home_path_core(text):
        return True
    work = text.replace("\x85", " ") if "\x85" in text else text
    if work is not text and _has_home_path_core(work):
        return True
    if _STRIP_ANY.search(work) is not None:
        clean, clean_spaced = _build_ansi_clean_and_spaced(work)
        if _has_home_path_core(clean):
            return True
        if _has_home_path_core(_STRIP_RUN.sub(" ", work)):
            return True
        if clean_spaced is not None and _has_home_path_core(clean_spaced):
            return True
    return False


def _has_home_path_in_json(text, depth=0):
    if "\\" not in text:
        return False
    s = text.strip()
    if s and (s[0], s[-1]) in (("{", "}"), ("[", "]"), ('"', '"')):
        try:
            obj = json.loads(s)
        except (ValueError, RecursionError):
            obj = None
        if obj is not None:
            stack = [obj]
            while stack:
                cur = stack.pop()
                if isinstance(cur, str):
                    if _has_home_path_no_json(cur):
                        return True
                    if depth < 3 and _has_home_path_in_json(cur, depth + 1):
                        return True
                elif isinstance(cur, dict):
                    for k, v in cur.items():
                        if isinstance(k, str):
                            if _has_home_path_no_json(k):
                                return True
                            if depth < 3 and _has_home_path_in_json(k, depth + 1):
                                return True
                        if isinstance(v, (str, dict, list)):
                            stack.append(v)
                elif isinstance(cur, list):
                    for v in cur:
                        if isinstance(v, (str, dict, list)):
                            stack.append(v)
    if _HAS_DECODE_ESC_RE.search(text) is not None:
        decoded = _ESC_DECODE_RE.sub(_decode_esc_match, text)
        if decoded != text and _has_home_path_no_json(decoded):
            return True
    return False


def has_home_path(text):
    if _has_home_path_no_json(text):
        return True
    return _has_home_path_in_json(text)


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
