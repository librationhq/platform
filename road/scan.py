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
_VOLUMES_PREFIX = rf"(?i:Volumes{_PSEP}[^\s\"'<>|`\\/]++(?: [^\s\"'<>|`\\/]++)*+{_PSEP})"
_WSL_PREFIX = rf"(?i:(?:(?:mnt|cygdrive){_PSEP})?[a-z]{_PSEP})"
_WIN_EXT = r"(?:[\\/]++(?:(?:\?{1,2}|\.)[\\/]++)?)?"
_UNC_HOST = r"(?:\[[0-9A-Fa-f:.]++(?:%[A-Za-z0-9._-]++)?\]|[A-Za-z0-9._-]++)"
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
    rf"(?:(?:{_APFS_PREFIX}|{_VOLUMES_PREFIX})(?i:users|home)|(?:{_WSL_PREFIX})?(?i:users)|(?i:home)){_PSEP}{_USER}"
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
    r"\u00ad\u034f\u0600-\u0605\u061c\u06dd\u070f\u0890\u0891\u08e2"
    r"\u115f\u1160\u180b-\u180e\u200b-\u200f\u202a-\u202e\u2060-\u206f"
    r"\u3164\ufe00-\ufe0f\ufeff\uffa0\ufff9-\ufffb"
    r"\U000110bd\U000110cd\U00013430-\U0001343f\U0001bca0-\U0001bca3\U0001d173-\U0001d17a"
    r"\U000e0001\U000e0020-\U000e007f\U000e0100-\U000e01ef"
)
_INVIS_CTRL = re.compile(rf"[{_INVIS_CTRL_CLS}]")
_STRIP_ANY = re.compile(rf"(?:{_ANSI_ESC_PAT}|[{_INVIS_CTRL_CLS}])")
_STRIP_RUN = re.compile(rf"(?:{_ANSI_ESC_PAT}|[{_INVIS_CTRL_CLS}])++")
_PARENT_DOTDOT = rf"(?:\.\.{_WSEP}|(?:\\{{1,2}}\.\\{{0,2}}\.|\.\\{{1,2}}\.){_PSEP})"
_ANSI_PATH_BOUNDARY = re.compile(
    rf"(?:[\\/]{{2,}}|[\\/](?i:users|home|mnt|cygdrive|system|volumes|device|unc|volume)\b"
    rf"|[\\/][A-Za-z][\\/](?i:users)\b"
    rf"|[\\/][\"'\\{{$[]|[\\/][A-Za-z]{{1,4}}[\"'\\{{[@]|[\"'{{][\\/]"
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
    rf"{_POSIX_ROOT}(?:(?:{_APFS_PREFIX}|{_VOLUMES_PREFIX})(?i:users|home)|(?:{_WSL_PREFIX})?(?i:users)|(?i:home)){_PSEP}{_USER}"
    rf"|{_APFS_PREFIX}(?i:users|home){_PSEP}{_USER}"
    rf"|(?:{_FILE_AUTH}[\\/]++(?:(?:\?{{1,2}}|\.)[\\/]++)?|{_FILE_SCHEME}[\\/]*+)(?i:[a-z](?:[:|]|%3a|%7c)){_WSEP}(?i:users){_WSEP}{_USER}"
    rf"|{_WIN_EXT}(?i:[a-z]:){_WSEP}(?i:users){_WSEP}{_USER}"
    rf"|\\(?i:users){_WSEP}{_USER}"
    rf"|{_WSL2_UNC}"
    rf"|{_WIN_UNC}"
    rf"|{_WIN_NT_DEV}"
    rf"|{_TILDE_USER}"
    r")"
    rf"|{_NON_FILE_URL}"
    r")"
    rf"|(?P<home_f>(?=[fF])(?:(?<![A-Za-z0-9_])|{_JSON_WS_LB})(?i:file:){_FILE_URI_BODY})"
    rf"|(?P<home_p>(?=\.\.|\\{{1,2}}\.|\.\\)(?:(?<![\w.~])|(?<=_)|(?<=~~)|(?<=[\w]~)|{_JSON_WS_LB}){_PARENT_DOTDOT}"
    rf"(?:(?:{_APFS_PREFIX}|{_VOLUMES_PREFIX})(?i:users|home)|(?:{_WSL_PREFIX})?(?i:users)|(?i:home)){_WSEP}{_USER})"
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
_HAS_DECODE_ESC_RE = re.compile(r"\\(?:[uUx/abfv0-7])")
_ESC_DECODE_RE = re.compile(
    r"\\(?:"
    r"u([0-9A-Fa-f]{4})"
    r"|u\{0*+([0-9A-Fa-f]{1,6})\}"
    r"|U([0-9A-Fa-f]{8})"
    r"|x([0-9A-Fa-f]{2})"
    r"|([/\\abfv])"
    r"|([0-3][0-7]{2}|[0-7]{1,2})"
    r")"
)
_ESC_SIMPLE_MAP = {
    "/": "/",
    "\\": "\\",
    "a": "\x07",
    "b": "\x08",
    "f": "\x0c",
    "v": "\x0b",
}
_FILE_URI_SPAN_RE = re.compile(r'(?<![A-Za-z0-9_])(?i:(?:[a-z0-9+.-]{1,15}-)?file:[^\s"\'<>|`]++)')
_PCT_ASCII_RE = re.compile(r"%([0-7][0-9A-Fa-f])")

_SAFE_PREFIX_BAD_RE = re.compile(r'["\'`\\#<>{}$\r\n]|/\*|(?<!:)//')
_SAFE_DQ_ATOM_RE = re.compile(r'"(?:\$[A-Za-z_][A-Za-z0-9_]*|[A-Za-z0-9._-]+)"')
_QUAD_DQ_SAFE_PREFIX = re.compile(
    r'[ \t]*[A-Za-z_][A-Za-z0-9_]*[ \t]*=[ \t]*"""[^"\\`\r\n$]*""""'
    r'[ \t]*;[ \t]*[A-Za-z_][A-Za-z0-9_]*[ \t]*=[ \t]*'
)
_QUAD_DQ_SAFE_TAIL = re.compile(r"[ \t]+#[ \t]+[^\r\n\"']*")

_RAW_TOK_RE = re.compile(r"[^\s<>;&\r\n]++")
_WIN_PATH_CHECK_RE = re.compile(
    r"^(?:[A-Za-z]:\\|\\\\|\\(?:\?{1,2}|\.)\\|\\(?i:users|home|device|globalroot)\\|\\(?i:volume)\{)"
)
_EMPTY_BRACE_RE = re.compile(r"\{,+\}")
_BRACE_RANGE_RE = re.compile(r"([A-Za-z])\.\.([A-Za-z])(?:\.\.(-?[1-9][0-9]?))?")
_SHELL_ROOT_DIRS = ("users", "home", "system", "volumes", "data", "mnt", "cygdrive")
_POSIX_CHAR_CLASSES = {
    "alpha": frozenset("abcdefghijklmnopqrstuvwxyz"),
    "lower": frozenset("abcdefghijklmnopqrstuvwxyz"),
    "upper": frozenset("abcdefghijklmnopqrstuvwxyz"),
    "alnum": frozenset("abcdefghijklmnopqrstuvwxyz0123456789"),
}
_ANSI_C_SIMPLE = {
    "a": "\x07",
    "b": "\x08",
    "e": "\x1b",
    "E": "\x1b",
    "f": "\x0c",
    "n": "\n",
    "r": "\r",
    "t": "\t",
    "v": "\x0b",
    "\\": "\\",
    "'": "'",
    '"': '"',
    "?": "?",
}


def _inner_opposite_quote(*_args, **_kwargs):
    return None


class _ScanCtx:
    """Lazy, strictly O(N) per-text context with a forward-only closed positive safe-prefix cursor."""

    __slots__ = (
        "text", "n", "last_dot1", "last_dot_dd", "_next_dot_split",
        "last_dollar", "last_backtick", "_next_risky_bt",
        "dot_escape", "first_dquote", "last_dquote",
        "first_squote", "last_squote", "checked_plain_until",
        "safe_pos", "safe_poisoned",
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
        self.dot_escape = bool(_ESCAPED_DOT_RE.search(text))
        fdq = text.find('"')
        self.first_dquote = fdq if fdq >= 0 else self.n
        self.last_dquote = text.rfind('"') if fdq >= 0 else -1
        fsq = text.find("'")
        self.first_squote = fsq if fsq >= 0 else self.n
        self.last_squote = text.rfind("'") if fsq >= 0 else -1
        self.checked_plain_until = -1
        self.safe_pos = 0
        self.safe_poisoned = False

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

    def prefix_is_safe(self, target):
        if self.safe_poisoned or target < self.safe_pos:
            return False
        text = self.text
        pos = self.safe_pos
        while pos < target:
            m = _SAFE_PREFIX_BAD_RE.search(text, pos, target)
            if m is None:
                self.safe_pos = target
                return True
            bad = m.start()
            if text[bad] == '"' and (bad == 0 or text[bad - 1] in " \t=:"):
                am = _SAFE_DQ_ATOM_RE.match(text, bad, target)
                if am is not None:
                    end_a = am.end()
                    if end_a == target or text[end_a] in " \t=:":
                        pos = end_a
                        continue
            self.safe_poisoned = True
            self.safe_pos = target
            return False
        self.safe_pos = target
        return True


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
    # Allow Case 1: Standalone quoted token (`"..."` or `'...'`).
    if ch_end == '"' or ch_end == "'":
        qkind = ch_end
        close_end = end + 1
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

            open_pos = tok_start - 1
            if (
                open_pos >= 0
                and text[open_pos] == qkind
                and (open_pos == 0 or text[open_pos - 1] in (" ", "\t"))
            ):
                if ctx.prefix_is_safe(open_pos):
                    if end > ctx.checked_plain_until:
                        ctx.checked_plain_until = end
                    if close_end > ctx.safe_pos:
                        ctx.safe_pos = close_end
                    return False
                if (
                    qkind == '"'
                    and ctx.last_dquote < close_end
                    and _QUAD_DQ_SAFE_PREFIX.fullmatch(text, 0, open_pos) is not None
                    and _QUAD_DQ_SAFE_TAIL.fullmatch(text, close_end) is not None
                    and PARENT_SEG.search(text, close_end) is None
                ):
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
                if ctx.prefix_is_safe(idx - 1):
                    if end > ctx.checked_plain_until:
                        ctx.checked_plain_until = end
                    if close_end > ctx.safe_pos:
                        ctx.safe_pos = close_end
                    return False
        return True

    # Allow Case 2: Standalone unquoted token delimited by space/tab.
    if ch_end in (" ", "\t") and (idx == 0 or text[idx - 1] in (" ", "\t", "=", ":")):
        if ctx.prefix_is_safe(idx):
            if end > ctx.checked_plain_until:
                ctx.checked_plain_until = end
            if end > ctx.safe_pos:
                ctx.safe_pos = end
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
    if (
        text.lstrip()[:1] in ("{", "[")
        or '\\"' in text
        or "\\/" in text
        or _ANSI_ESC.search(text) is not None
        or _INVIS_CTRL.search(text) is not None
        or "\x85" in text
    ):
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


_FAST_HOME_HINT = re.compile(r"[/\\~%]")
_RAW_HOME_HINT = re.compile(r"~|users|home", re.IGNORECASE)


def _has_home_path_raw(text):
    if not _RAW_HOME_HINT.search(text):
        return False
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
        cp = int(hx, 16)
        if cp <= 0x10FFFF and not (0xD800 <= cp <= 0xDFFF):
            return chr(cp)
        return m.group(0)
    simple = m.group(5)
    if simple is not None:
        return _ESC_SIMPLE_MAP[simple]
    oct_s = m.group(6)
    if oct_s is not None:
        val = int(oct_s, 8)
        if val <= 0xFF:
            return chr(val)
    return m.group(0)


def _brace_body_has_hint(body):
    if "/" in body or "\\" in body or ".." in body:
        return True
    low = body.lower()
    return "users" in low or "home" in low or "volumes" in low or "system" in low


def _find_innermost_brace(s):
    stack = []
    first_found = None
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c == "\\":
            i += 2
            continue
        if c == '"':
            j = i + 1
            while j < n:
                if s[j] == "\\":
                    j += 2
                    continue
                if s[j] == '"':
                    break
                j += 1
            i = j + 1
            continue
        if c == "'":
            j = i + 1
            if i > 0 and s[i - 1] == "$":
                while j < n:
                    if s[j] == "\\":
                        j += 2
                        continue
                    if s[j] == "'":
                        break
                    j += 1
            else:
                j = s.find("'", j)
                if j < 0:
                    break
            i = j + 1
            continue
        if c == "{":
            stack.append([i, False, False])
        elif c == ",":
            if stack:
                stack[-1][1] = True
        elif c == "}":
            if stack:
                open_idx, has_comma, has_child = stack.pop()
                if has_comma or (not has_child and _BRACE_RANGE_RE.fullmatch(s, open_idx + 1, i) is not None):
                    if stack:
                        stack[-1][2] = True
                    if not has_child:
                        if _brace_body_has_hint(s[open_idx + 1 : i]):
                            return open_idx, i, has_comma
                        if first_found is None:
                            first_found = (open_idx, i, has_comma)
        i += 1
    return first_found


def _split_brace_items(body):
    items = []
    start = 0
    i = 0
    n = len(body)
    while i < n:
        c = body[i]
        if c == "\\":
            i += 2
            continue
        if c == '"':
            j = i + 1
            while j < n:
                if body[j] == "\\":
                    j += 2
                    continue
                if body[j] == '"':
                    break
                j += 1
            i = j + 1
            continue
        if c == "'":
            j = i + 1
            if i > 0 and body[i - 1] == "$":
                while j < n:
                    if body[j] == "\\":
                        j += 2
                        continue
                    if body[j] == "'":
                        break
                    j += 1
            else:
                j = body.find("'", j)
                if j < 0:
                    break
            i = j + 1
            continue
        if c == ",":
            items.append(body[start:i])
            start = i + 1
        i += 1
    items.append(body[start:])
    return items


def _prioritize_brace_items(items, max_cands):
    if len(items) <= max_cands:
        return items
    b0, b1, b2 = [], [], []
    for it in items:
        low = it.lower().replace('"', "").replace("'", "").replace("\\", "")
        if "/" in low or "\\" in low or ".." in low or low in _SHELL_ROOT_DIRS:
            b0.append(it)
            if len(b0) >= max_cands:
                return b0
        elif not low or (len(low) <= 6 and any(low in r or r in low for r in _SHELL_ROOT_DIRS)):
            if len(b1) < max_cands:
                b1.append(it)
        elif len(b2) < max_cands:
            b2.append(it)
    return (b0 + b1 + b2)[:max_cands]


def _collapse_empty_braces(tok):
    if "{," not in tok:
        return tok
    for _ in range(4):
        nxt = _EMPTY_BRACE_RE.sub("", tok)
        if nxt == tok:
            break
        tok = nxt
    return tok


def _expand_shell_braces(tok):
    if "{" not in tok or "}" not in tok:
        return [tok]
    tok = _collapse_empty_braces(tok)
    if "{" not in tok or "}" not in tok:
        return [tok]
    max_cands = 32
    byte_budget = max(8192, 2 * len(tok))
    work_budget = max(65_536, 4 * len(tok))
    total_work = 0
    cands = [tok]
    for _ in range(16):
        next_cands = []
        seen = set()
        total_bytes = 0
        changed = False
        for cur in cands:
            found = _find_innermost_brace(cur) if ("{" in cur and "}" in cur) else None
            if found is None:
                if cur not in seen:
                    seen.add(cur)
                    next_cands.append(cur)
                    total_bytes += len(cur)
                continue
            changed = True
            o, cl, has_comma = found
            pre = cur[:o]
            body = cur[o + 1 : cl]
            suf = cur[cl + 1 :]
            if has_comma:
                items = _prioritize_brace_items(_split_brace_items(body), max_cands)
            else:
                rm = _BRACE_RANGE_RE.fullmatch(body)
                if rm is None:
                    items = [body]
                else:
                    a, b = ord(rm.group(1)), ord(rm.group(2))
                    step = abs(int(rm.group(3))) if rm.group(3) else 1
                    if a <= b:
                        items = [chr(v) for v in range(a, b + 1, step)][:max_cands]
                    else:
                        items = [chr(v) for v in range(a, b - 1, -step)][:max_cands]
            for it in items:
                if len(next_cands) >= max_cands:
                    break
                nc = pre + it + suf
                if nc in seen:
                    continue
                if total_bytes + len(nc) > byte_budget or total_work + len(nc) > work_budget:
                    break
                seen.add(nc)
                next_cands.append(nc)
                total_bytes += len(nc)
                total_work += len(nc)
            if len(next_cands) >= max_cands or total_bytes >= byte_budget or total_work >= work_budget:
                break
        if not changed or not next_cands:
            break
        cands = next_cands
        if total_work >= work_budget:
            break
    return cands


def _expand_segment_braces(tok):
    """Expand braces inside individual path segments independently so decoy braces in earlier
    segments never exhaust the expansion budget of a root-directory segment."""
    if "{" not in tok or "}" not in tok or ("/" not in tok and "\\" not in tok):
        return None
    tok = _collapse_empty_braces(tok)
    if "{" not in tok or "}" not in tok:
        return tok
    sep = "/" if "/" in tok else "\\"
    parts = tok.split(sep)
    if len(parts) < 2:
        return None
    changed = False
    seen_real = 0
    last_idx = len(parts) - 1
    for idx in range(last_idx):
        seg = parts[idx]
        if not seg or seg == ".":
            continue
        seen_real += 1
        if seen_real > 8:
            break
        if "{" in seg and "}" in seg and len(seg) <= 512:
            for sc in _expand_shell_braces(seg):
                u = _unquote_shell_word(sc)
                low = u.lower()
                if low in _SHELL_ROOT_DIRS:
                    parts[idx] = "Users" if low == "users" else low
                    changed = True
                    break
                gm = _match_root_glob_or_extglob(u)
                if gm is not None:
                    parts[idx] = gm
                    changed = True
                    break
    return sep.join(parts) if changed else None


def _decode_ansi_c_quote(s, start):
    n = len(s)
    i = start
    out = []
    while i < n:
        c = s[i]
        if c == "'":
            return "".join(out), i + 1
        if c == "\\" and i + 1 < n:
            nxt = s[i + 1]
            if nxt in _ANSI_C_SIMPLE:
                out.append(_ANSI_C_SIMPLE[nxt])
                i += 2
                continue
            if nxt == "x":
                j = i + 2
                end = min(n, j + 2)
                while j < end and s[j] in "0123456789abcdefABCDEF":
                    j += 1
                if j > i + 2:
                    out.append(chr(int(s[i + 2 : j], 16)))
                    i = j
                    continue
            elif nxt == "u":
                j = i + 2
                end = min(n, j + 4)
                while j < end and s[j] in "0123456789abcdefABCDEF":
                    j += 1
                if j > i + 2:
                    cp = int(s[i + 2 : j], 16)
                    if not (0xD800 <= cp <= 0xDFFF):
                        out.append(chr(cp))
                        i = j
                        continue
            elif nxt == "U":
                j = i + 2
                end = min(n, j + 8)
                while j < end and s[j] in "0123456789abcdefABCDEF":
                    j += 1
                if j > i + 2:
                    cp = int(s[i + 2 : j], 16)
                    if cp <= 0x10FFFF and not (0xD800 <= cp <= 0xDFFF):
                        out.append(chr(cp))
                        i = j
                        continue
            elif "0" <= nxt <= "7":
                j = i + 1
                end = min(n, j + 3)
                while j < end and "0" <= s[j] <= "7":
                    j += 1
                out.append(chr(int(s[i + 1 : j], 8) & 0xFF))
                i = j
                continue
            out.append(nxt)
            i += 2
            continue
        out.append(c)
        i += 1
    return None, start


def _unquote_shell_word(word):
    if '"' not in word and "'" not in word and "\\" not in word:
        return word
    # Preserve Windows backslashes when stripping quotes yields a drive/UNC/drive-relative root.
    if "\\" in word and ('"' in word or "'" in word):
        no_q = word.replace('"', "").replace("'", "")
        if _WIN_PATH_CHECK_RE.match(no_q) is not None:
            return no_q
    n = len(word)
    i = 0
    out = []
    while i < n:
        c = word[i]
        if c == "$" and i + 1 < n and word[i + 1] == "'":
            decoded, nxt_i = _decode_ansi_c_quote(word, i + 2)
            if decoded is not None:
                out.append(decoded)
                i = nxt_i
                continue
        if (c == "$" and i + 1 < n and word[i + 1] == '"') or c == '"':
            j = i + 2 if c == "$" else i + 1
            buf = []
            closed = False
            while j < n:
                ch = word[j]
                if ch == "\\" and j + 1 < n and word[j + 1] in '"\\$`':
                    buf.append(word[j + 1])
                    j += 2
                    continue
                if ch == '"':
                    closed = True
                    j += 1
                    break
                buf.append(ch)
                j += 1
            if closed:
                out.append("".join(buf))
                i = j
                continue
        if c == "'":
            j = word.find("'", i + 1)
            if j != -1:
                out.append(word[i + 1 : j])
                i = j + 1
                continue
        if c == "\\" and i + 1 < n:
            out.append(word[i + 1])
            i += 2
            continue
        out.append(c)
        i += 1
    return "".join(out)


def _parse_glob_bracket(seg, i):
    n = len(seg)
    j = i + 1
    negated = False
    if j < n and seg[j] in "^!":
        negated = True
        j += 1
    start_body = j
    chars = set()
    closed = False
    while j < n:
        if seg[j] == "]" and j > start_body:
            closed = True
            j += 1
            break
        if seg[j : j + 2] == "[:":
            end_cls = seg.find(":]", j + 2)
            if end_cls != -1:
                cls_name = seg[j + 2 : end_cls]
                if cls_name in _POSIX_CHAR_CLASSES:
                    chars.update(_POSIX_CHAR_CLASSES[cls_name])
                j = end_cls + 2
                continue
        if j + 2 < n and seg[j + 1] == "-" and seg[j + 2] != "]":
            lo, hi = ord(seg[j]), ord(seg[j + 2])
            if lo <= hi and hi - lo <= 64:
                for cp in range(lo, hi + 1):
                    chars.add(chr(cp).lower())
            j += 3
            continue
        chars.add(seg[j].lower())
        j += 1
    if not closed or not chars:
        return None, i
    return ("cls", chars, negated), j


def _split_extglob_alts(body):
    alts = []
    start = 0
    depth = 0
    in_cls = False
    for idx, ch in enumerate(body):
        if in_cls:
            if ch == "]":
                in_cls = False
            continue
        if ch == "[":
            in_cls = True
        elif ch == "(":
            depth += 1
        elif ch == ")" and depth > 0:
            depth -= 1
        elif ch == "|" and depth == 0:
            alts.append(body[start:idx])
            start = idx + 1
            if len(alts) >= 15:
                break
    alts.append(body[start:])
    return alts


def _parse_glob_tokens(seg, ext_depth=3):
    tokens = []
    i = 0
    n = len(seg)
    while i < n:
        c = seg[i]
        if ext_depth > 0 and c in "?*@+!" and i + 1 < n and seg[i + 1] == "(":
            depth = 1
            j = i + 2
            while j < n and depth > 0:
                if seg[j] == "(":
                    depth += 1
                elif seg[j] == ")":
                    depth -= 1
                j += 1
            if depth != 0:
                return None
            body = seg[i + 2 : j - 1]
            alts = []
            for raw_alt in _split_extglob_alts(body):
                alt_toks = _parse_glob_tokens(raw_alt, ext_depth - 1)
                if alt_toks is not None:
                    alts.append(alt_toks)
            if not alts:
                return None
            tokens.append(("ext", c, alts))
            i = j
        elif c == "[":
            tok, nxt = _parse_glob_bracket(seg, i)
            if tok is None:
                return None
            tokens.append(tok)
            i = nxt
        elif c == "?":
            tokens.append(("qmark",))
            i += 1
        elif c == "*":
            return None
        else:
            tokens.append(("lit", c.lower()))
            i += 1
    return tokens


def _match_tokens_sub(tokens, target, start):
    """Match `tokens` starting at `target[start:]`, returning `{end_pos: max_constrained}`
    for every prefix of `target[start:]` matched by `tokens`. Bounded because `len(target) <= 8`."""
    n = len(target)
    states = {start: 0}
    for tok in tokens:
        if not states:
            break
        kind = tok[0]
        nxt = {}
        if kind == "lit":
            ch = tok[1]
            for pos, con in states.items():
                if pos < n and target[pos] == ch:
                    nc = con + 1
                    if nc > nxt.get(pos + 1, -1):
                        nxt[pos + 1] = nc
        elif kind == "cls":
            _, chars, negated = tok
            bonus = 1 if (not negated and len(chars) <= 2) else 0
            for pos, con in states.items():
                if pos < n and (target[pos] in chars) != negated:
                    nc = con + bonus
                    if nc > nxt.get(pos + 1, -1):
                        nxt[pos + 1] = nc
        elif kind == "qmark":
            for pos, con in states.items():
                if pos < n and con > nxt.get(pos + 1, -1):
                    nxt[pos + 1] = con
        else:  # ("ext", op, alts)
            _, op, alts = tok
            if op == "@":
                for pos, con in states.items():
                    for alt in alts:
                        for ep, ac in _match_tokens_sub(alt, target, pos).items():
                            nc = con + ac
                            if nc > nxt.get(ep, -1):
                                nxt[ep] = nc
            elif op == "?":
                for pos, con in states.items():
                    if con > nxt.get(pos, -1):
                        nxt[pos] = con
                    for alt in alts:
                        for ep, ac in _match_tokens_sub(alt, target, pos).items():
                            nc = con + ac
                            if nc > nxt.get(ep, -1):
                                nxt[ep] = nc
            elif op == "+" or op == "*":
                for pos, con in states.items():
                    reach = {pos: 0}
                    frontier = [pos]
                    allow_empty = False
                    while frontier:
                        p = frontier.pop()
                        c0 = reach[p]
                        for alt in alts:
                            for ep, ac in _match_tokens_sub(alt, target, p).items():
                                if ep == p:
                                    allow_empty = True
                                    continue
                                nc = c0 + ac
                                if nc > reach.get(ep, -1):
                                    reach[ep] = nc
                                    frontier.append(ep)
                    for ep, ac in reach.items():
                        if op == "+" and ep == pos and not allow_empty:
                            continue
                        nc = con + ac
                        if nc > nxt.get(ep, -1):
                            nxt[ep] = nc
            elif op == "!":
                for pos, con in states.items():
                    excl = set()
                    for alt in alts:
                        excl.update(_match_tokens_sub(alt, target, pos).keys())
                    for ep in range(pos, n + 1):
                        if ep not in excl and con > nxt.get(ep, -1):
                            nxt[ep] = con
        states = nxt
    return states


def _match_glob_tokens_target(tokens, target):
    """Bounded DP over short root-directory names (len <= 8), returning max constrained
    character count if `tokens` matches `target`, else -1."""
    return _match_tokens_sub(tokens, target, 0).get(len(target), -1)


def _match_root_glob_or_extglob(seg):
    if len(seg) > 64 or not ("[" in seg or "(" in seg or "?" in seg):
        return None
    tokens = _parse_glob_tokens(seg)
    if not tokens:
        return None
    for target in _SHELL_ROOT_DIRS:
        con = _match_glob_tokens_target(tokens, target)
        if con >= 2:
            return "Users" if target == "users" else target
    return None


def _expand_root_globs(word):
    if ("[" not in word and "(" not in word and "?" not in word) or ("/" not in word and "\\" not in word):
        return word
    sep = "/" if "/" in word else "\\"
    parts = word.split(sep)
    changed = False
    seen_real = 0
    last_idx = len(parts) - 1
    for idx in range(last_idx):
        seg = parts[idx]
        if not seg or seg == ".":
            continue
        seen_real += 1
        if seen_real > 5:
            break
        if "[" in seg or "(" in seg or "?" in seg:
            matched = _match_root_glob_or_extglob(seg)
            if matched is not None:
                parts[idx] = matched
                changed = True
    return sep.join(parts) if changed else word


def _trim_shell_token(tok):
    lo = 0
    hi = len(tok)
    while hi > lo and tok[hi - 1] in ",:;":
        if tok[hi - 1] == ":" and hi - lo == 2 and tok[lo].isalpha():
            break
        hi -= 1
    if hi <= lo:
        return ""
    if tok[hi - 1] in "}])" or tok[lo] in "({":
        sub = tok[lo:hi]
        c_lb = sub.count("{")
        c_rb = sub.count("}")
        c_ls = sub.count("[")
        c_rs = sub.count("]")
        c_lp = sub.count("(")
        c_rp = sub.count(")")
        while hi > lo:
            last = tok[hi - 1]
            if last == "}" and c_rb > c_lb:
                c_rb -= 1
                hi -= 1
            elif last == "]" and c_rs > c_ls:
                c_rs -= 1
                hi -= 1
            elif last == ")" and c_rp > c_lp:
                c_rp -= 1
                hi -= 1
            else:
                break
        while hi > lo:
            first = tok[lo]
            if first == "(" and c_lp > c_rp:
                c_lp -= 1
                lo += 1
            elif first == "{" and c_lb > c_rb:
                c_lb -= 1
                lo += 1
            else:
                break
    return tok[lo:hi]


def _has_home_path_in_file_uri_pct(text):
    if "%" not in text or "file:" not in text.lower():
        return False
    for m in _FILE_URI_SPAN_RE.finditer(text):
        span = m.group(0)
        if "%" not in span:
            continue
        if span.endswith(")"):
            hi = len(span)
            c_lp = span.count("(")
            c_rp = span.count(")")
            while hi > 0 and span[hi - 1] == ")" and c_rp > c_lp:
                c_rp -= 1
                hi -= 1
            span = span[:hi]
        cur = span
        for _ in range(3):
            dec = _PCT_ASCII_RE.sub(lambda pm: chr(int(pm.group(1), 16)), cur)
            if dec == cur:
                break
            if _has_home_path_raw(dec):
                return True
            if _INVIS_CTRL.search(dec) is not None:
                stripped = _INVIS_CTRL.sub("", dec)
                if _has_home_path_raw(stripped):
                    return True
            cur = dec
    return False


def _test_shell_token(tok):
    tok = _trim_shell_token(tok)
    if len(tok) < 3:
        return False
    if "/" not in tok and "\\" not in tok and "~" not in tok:
        return False
    if not any(c in tok for c in ('"', "'", "\\", "{", "[", "(", "?")):
        return False
    # Skip plain outer-quoted strings with no internal quoting/escaping/brace/glob syntax.
    if len(tok) >= 2 and tok[0] in ('"', "'") and tok[-1] == tok[0]:
        inner = tok[1:-1]
        if not any(c in inner for c in ('"', "'", "\\", "{", "[", "(", "?")):
            return False
    variants = [tok]
    # Also unwrap JSON-quoted or JSON-escaped shell tokens (without clobbering Windows `\"` separators).
    if '\\"' in tok:
        j_tok = tok
        if len(j_tok) >= 4 and j_tok[0] == '"' and j_tok[-1] == '"':
            if '":"' in j_tok:
                j_tok = j_tok.split('":"', 1)[1][:-1]
            else:
                j_tok = j_tok[1:-1]
        elif j_tok.endswith('"') and not j_tok.endswith('\\"'):
            j_tok = j_tok[:-1]
        j_tok = j_tok.replace('\\"', '"').replace("\\/", "/")
        if j_tok != tok:
            variants.append(j_tok)
    if "=" in tok and tok[0] not in ('/', '\\', '~', '{', '"', "'", '$'):
        eq = tok.find("=")
        rhs = tok[eq + 1 :]
        if rhs and any(c in rhs for c in ("/", "\\", "~")):
            variants.append(rhs)
    for var in variants:
        seg_exp = _expand_segment_braces(var)
        if seg_exp is not None and seg_exp != var:
            su = _unquote_shell_word(seg_exp)
            sg = _expand_root_globs(su)
            if _has_home_path_raw(sg) or _has_home_path_in_file_uri_pct(sg):
                return True
        for b_cand in _expand_shell_braces(var):
            u = _unquote_shell_word(b_cand)
            g = _expand_root_globs(u)
            if g != var and _has_home_path_raw(g):
                return True
            if _has_home_path_in_file_uri_pct(g):
                return True
    return False


def _has_home_path_shell(text):
    if "/" not in text and "\\" not in text and "~" not in text:
        return False
    if not any(c in text for c in ('"', "'", "\\", "{", "[", "(", "?")):
        return False
    raw_toks = [m.group(0) for m in _RAW_TOK_RE.finditer(text)]
    n_toks = len(raw_toks)
    i = 0
    while i < n_toks:
        tok = raw_toks[i]
        if _test_shell_token(tok):
            return True
        # Join up to 4 space-separated chunks when an unclosed quote spans a path token.
        if ("/" in tok or "\\" in tok or "~" in tok) and (
            (tok.count('"') & 1) == 1 or (tok.count("'") & 1) == 1
        ):
            qch = '"' if (tok.count('"') & 1) == 1 else "'"
            merged = tok
            j = i + 1
            lim = min(n_toks, i + 5)
            while j < lim:
                merged = merged + " " + raw_toks[j]
                if (merged.count(qch) & 1) == 0:
                    if _test_shell_token(merged):
                        return True
                    break
                j += 1
        i += 1
    return False


def _has_home_path_core(text):
    if _has_home_path_raw(text):
        return True
    if _has_home_path_in_file_uri_pct(text):
        return True
    if _has_home_path_shell(text):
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


def _walk_json_obj(obj, depth):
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
    return False


def _has_home_path_in_json(text, depth=0, tried_json=False):
    if "\\" not in text:
        return False
    if not tried_json:
        s = text.strip()
        if len(s) >= 2 and (s[0], s[-1]) in (("{", "}"), ("[", "]"), ('"', '"')):
            try:
                obj = json.loads(s)
            except (ValueError, RecursionError):
                obj = None
            if obj is not None:
                if _walk_json_obj(obj, depth):
                    return True
    cur = text
    for _ in range(5):
        if _HAS_DECODE_ESC_RE.search(cur) is None:
            break
        decoded = _ESC_DECODE_RE.sub(_decode_esc_match, cur)
        if decoded == cur:
            break
        if _has_home_path_no_json(decoded):
            return True
        cur = decoded
    return False


def has_home_path(text):
    if not _FAST_HOME_HINT.search(text):
        return False
    s = text.strip()
    tried_json = False
    if len(s) >= 2 and (s[0], s[-1]) in (("{", "}"), ("[", "]")):
        tried_json = True
        try:
            obj = json.loads(s)
        except (ValueError, RecursionError):
            obj = None
        if isinstance(obj, (dict, list)):
            return _walk_json_obj(obj, 0)
    if _has_home_path_no_json(text):
        return True
    return _has_home_path_in_json(text, tried_json=tried_json)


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
