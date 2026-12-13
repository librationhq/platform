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
from array import array
from collections import deque
import hashlib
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
_ANSI_CSI_BODY_RE = re.compile(_ANSI_CSI_BODY)
_CSI_PEEL_FAST_RE = re.compile(r"[\x30-\x3f]*+[\x20-\x2f]*+(?:(?!\^\[\[)[\x40-\x7e]|[\x18\x1a])")
_CSI_VT500_FAST_RE = re.compile(r"[\x30-\x3f]*+[\x20-\x2f]*+(?:(?!\^\[\[)[\x40-\x7e]|[\x18\x1a\x85])")
_ESC_ISO_BODY = (
    r"[\x07\t\x90\x98\x9c-\x9f]*+(?:[\x28-\x2b][\x07\t\x9c]*+[\x30-\x5b\x5d-\x7d]"
    r"|\$[\x07\t\x9c]*+(?:[@AB]|[\x28-\x2b][\x07\t\x9c]*+[\x30-\x5b\x5d-\x7d])"
    r"|#[\x07\t\x9c]*+[3-8]|%[\x07\t\x9c]*+[@G8]|[78=>])"
)
_ESC_ISO_BODY_RE = re.compile(_ESC_ISO_BODY)
_OSC_DCS_FULL_PAT = (
    r"(?:\x1b[\x07\t\x90\x98\x9c-\x9f]*+(?:\][^\x07\x1b\x9c\n]*+(?:\x07|\x1b[\x07\t\x90\x98\x9c-\x9f]*+\\|\x9c)"
    r"|[PX^_][^\x1b\x9c\n]*+(?:\x1b[\x07\t\x90\x98\x9c-\x9f]*+\\|\x9c))"
    r"|\x9d[^\x07\x1b\x90\x98\x9b-\x9f\n]*+(?:\x9c|\x07|\x1b\\)"
    r"|[\x90\x98\x9e\x9f][^\x1b\x90\x98\x9b-\x9f\n]*+(?:\x9c|\x1b\\))"
)
_OSC_DCS_FULL_RE = re.compile(_OSC_DCS_FULL_PAT)
_OSC_DCS_RE = re.compile(r"\x1b[\x07\t\x90\x98\x9c-\x9f]*+[\]PX^_]|[\x90\x98\x9d-\x9f]")
_CSI_INTRO_RE = re.compile(r"\x1b[\x07\t\x90\x98\x9c-\x9f]*+\[|\x9b|\^\[\[")
_CSI_INTERIOR_CTRL = frozenset("\t\x07\x9c\x90\x98\x9d\x9e\x9f")
_ESC_OTHER_STRUCT_RE = re.compile(rf"\x1b{_ESC_ISO_BODY}")
_ESC_OTHER_FULL_BODY = r"(?:(?:[\x20-\x2f][\x07\t\x9c]*+)++[\x30-\x7e]|[\x30-\x4f\x51-\x57\x59-\x5a\x5c\x60-\x7e])"
_ESC_OTHER_FULL_BODY_RE = re.compile(_ESC_OTHER_FULL_BODY)
_ESC_OTHER_FULL_RE = re.compile(rf"\x1b[\x07\t\x90\x98\x9c-\x9f]*+{_ESC_OTHER_FULL_BODY}")
# Structured ANSI sequences that NEVER eat an ASCII letter or `.`/`/`/`:` after a bare `\x1b`.
_ANSI_STRUCT_PAT = (
    rf"(?:{_OSC_DCS_FULL_PAT}|\x1b(?:[\x07\t\x90\x98\x9c-\x9f]*+\[{_ANSI_CSI_BODY}|{_ESC_ISO_BODY})"
    rf"|\x9b[\x30-\x3f]++[\x20-\x2f]*+(?!\^\[\[)[\x40-\x7e]|\^\[\[{_ANSI_CSI_BODY})"
)
_ANSI_BARE_PAT = (
    rf"(?:{_OSC_DCS_FULL_PAT}|\x1b[\x07\t\x90\x98\x9c-\x9f]*+\[{_ANSI_CSI_BODY}"
    rf"|\x9b[\x30-\x3f]++[\x20-\x2f]*+(?!\^\[\[)[\x40-\x7e]|\^\[\[{_ANSI_CSI_BODY})"
)
_ANSI_ESC_PAT = (
    rf"(?:{_ANSI_STRUCT_PAT}|\x9b{_ANSI_CSI_BODY}"
    rf"|\x1b[\x07\t\x90\x98\x9c-\x9f]*+{_ESC_OTHER_FULL_BODY})"
)
_UNICODE_INVIS_CLS = (
    r"\u00ad\u034f\u0600-\u0605\u061c\u06dd\u070f\u0890\u0891\u08e2"
    r"\u115f\u1160\u17b4\u17b5\u180b-\u180f\u200b-\u200f\u202a-\u202e\u2060-\u206f"
    r"\u3164\ufe00-\ufe0f\ufeff\uffa0\ufff9-\ufffb"
    r"\U000110bd\U000110cd\U00013430-\U0001343f\U0001bca0-\U0001bca3\U0001d173-\U0001d17a"
    r"\U000e0001-\U000e007f\U000e0100-\U000e01ef"
)
_UNICODE_INVIS_RE = re.compile(rf"[{_UNICODE_INVIS_CLS}]")
_UNICODE_INVIS_RUN = re.compile(rf"[{_UNICODE_INVIS_CLS}]++")
_INVIS_CTRL_CLS = rf"\x00-\x08\x0b-\x1f\x7f-\x9f{_UNICODE_INVIS_CLS}"
_INVIS_CTRL_RUN = re.compile(rf"[{_INVIS_CTRL_CLS}]++")
_PRE_ANSI_INVIS_CLS = rf"\x00-\x06\x08\x0b-\x17\x19\x1c-\x1f\x7f-\x8f\x91-\x97\x99\x9a{_UNICODE_INVIS_CLS}"
_PRE_ANSI_INVIS_RE = re.compile(rf"[{_PRE_ANSI_INVIS_CLS}]++")
_VT500_INTRO_RE = re.compile(r"\x1b|[\x90\x98\x9b\x9d-\x9f]|\^\[\[")
_VT500_REPEEL_RE = re.compile(r"\^\[\[|\x1b[\[\]PX^_]|\x9b[\x30-\x3f]")
_VT500_BREAK_RE = re.compile(r"[\x00-\x06\x08\x0b-\x1a\x1c-\x1f\x7f-\x8f\x91-\x97\x99\x9a]")
_C1_SGR_RE = re.compile(r"\x9b[JKm]")
_BARE_C1_NON_SGR_RE = re.compile(r"\x9b(?![\x30-\x3fJKm])")
_BARE_ESC_LETTER_RE = re.compile(rf"\x1b(?!(?:{_ESC_ISO_BODY}|[\x07\t\x90\x98\x9c-\x9f]*+[\[P\]X^_]))")
_BARE_ESC_OR_C1_RE = re.compile(r"\x1b(?![\[P\]X^_])|\x9b(?![\x30-\x3f])")
_RAW_INVIS_RUN = re.compile(rf"(?:{_ANSI_STRUCT_PAT}|[{_INVIS_CTRL_CLS}])++")
_BARE_INVIS_RUN = re.compile(rf"(?:{_ANSI_BARE_PAT}|[{_INVIS_CTRL_CLS}])++")
_STRIP_ANY = re.compile(rf"(?:{_ANSI_ESC_PAT}|[{_INVIS_CTRL_CLS}])")
_STRIP_RUN = re.compile(rf"(?:{_ANSI_ESC_PAT}|[{_INVIS_CTRL_CLS}])++")
_BOUNDARY_ACTIVE_ROOT_RE = re.compile(
    r"(?:[\\/](?:(?i:u(?:s(?:e(?:r(?:s\$?)?)?)?)?|h(?:o(?:m(?:e(?:s|\$)?)?)?)?)"
    r"|(?i:users\$?|homes?|home\$)[\\/]"
    r"|(?i:mnt|cygdrive|system|volumes|device|globalroot|dosdevices|global\?\?|unc|volume)[\\/]?)"
    r"|(?:^|[\\/])%(?:2[fF]|5[cC])"
    r"|~[^\s/\\]*+[\\/]?"
    r"|[A-Za-z]:(?:[\\/]|(?i:u(?:s(?:e(?:r(?:s)?)?)?)?)[\\/]?)?"
    r"|\.\.[\\/]?)$"
)
_ANSI_BOUNDARY = re.compile(
    r"(?:[\\/]{2}|[\\/]\.(?:[\\/]|%[0-9A-Fa-f]|\\[uUxN/0-7])"
    r"|[\\/](?i:users|home|mnt|cygdrive|system|volumes|device|globalroot|dosdevices|global\?\??|unc|volume)(?=[\\/{%]|\\|$)"
    r"|[\\/][A-Za-z][\\/]++(?:\.(?:[\\/]|%[0-9A-Fa-f]|\\[uUxN/0-7])|(?i:users)(?=[\\/%]|\\|$)|[A-Za-z]{0,10}(?:%[0-9A-Fa-f]|\\[uUxN/0-7]))"
    r"|[\\/]\?{1,2}(?=[\\/%]|\\)|~"
    r"|[A-Za-z]:(?:\.(?:[\\/]|%[0-9A-Fa-f]|\\[uUxN/0-7])|[\\/]|(?i:users)(?=[\\/%]|\\)|[A-Za-z]{0,10}(?:%[0-9A-Fa-f]|\\[uUxN/0-7]))"
    r"|[\\/][A-Za-z]{0,10}(?:%[0-9A-Fa-f]|\\[uUxN/0-7])"
    r"|(?i:f(?:i(?:l(?:e)?)?)?)(?:%[0-9A-Fa-f]|\\[uUxN/0-7])"
    r"|[A-Za-z](?:%3[aA]|\\(?:x3[aA]|u003[aA]|u\{0*3[aA]\}|U0000003[aA]|072|72))"
    r"|(?i:file:)|%[0-9A-Fa-f]|\\[uUxN/0-7]|\.(?:%[0-9A-Fa-f]|\\[uUxN/0-7])"
    r"|\.\.(?:[\\/](?:[\\/]|\.(?:[\\/]|%[0-9A-Fa-f]|\\[uUxN/0-7])|~|(?i:users|home|mnt|cygdrive|system|volumes|[a-z][\\/])"
    r"|[A-Za-z]{0,10}(?:%[0-9A-Fa-f]|\\[uUxN/0-7]))|(?:%[0-9A-Fa-f]|\\[uUxN/0-7])))"
)

# Stage 2: RFC 3986 UTF-8 percent-encoding + split character vs root-safe streaming vs octal vs C/Python escapes.
_PCT_RE = re.compile(r"%[0-9A-Fa-f]{2}")
_ESC_ANSI_TARGET = r"(?:[\[\]PX^_78=>c()%]|\\(?![abfnrtv])|[\x20-\x2f]++[\x30-\x7e])"
_ESC_ANSI_LA = rf"(?=(?:[\x07\t\x90\x98\x9c-\x9f]|\\[ta])*+{_ESC_ANSI_TARGET})"
_ESC_AFTER_ESC_TA = rf"(?<=[\x1b\t\x07\x90\x98\x9c-\x9f]\\)[ta](?=(?:[\x07\t\x90\x98\x9c-\x9f]|\\[ta])*+{_ESC_ANSI_TARGET})"
_HAS_CHAR_ONLY_ESC_RE = re.compile(rf"\\(?:u[0-9A-Fa-f{{]|U[0-9A-Fa-f]|x[0-9A-Fa-f]|N\{{|/|[eE]{_ESC_ANSI_LA}|{_ESC_AFTER_ESC_TA})")
_HAS_CHAR_ESC_RE = re.compile(rf"\\(?:u[0-9A-Fa-f{{]|U[0-9A-Fa-f]|x[0-9A-Fa-f]|N\{{|[/\\]|[eE]{_ESC_ANSI_LA}|{_ESC_AFTER_ESC_TA})")
_HAS_OCT_ESC_RE = re.compile(r"\\[0-7]")
_HAS_CHAR_OCT_ESC_RE = re.compile(rf"\\(?:u[0-9A-Fa-f{{]|U[0-9A-Fa-f]|x[0-9A-Fa-f]|N\{{|[/\\]|[eE]{_ESC_ANSI_LA}|{_ESC_AFTER_ESC_TA}|[0-7])")
_HAS_CTRL_ESC_RE = re.compile(r"\\[abefnrtvE]")
_HAS_ANY_ESC_RE = re.compile(r"\\(?:u[0-9A-Fa-f{]|U[0-9A-Fa-f]|x[0-9A-Fa-f]|N\{|[/\\abefnrtvE0-7])")
_WS_ESC_RE = re.compile(
    r"(?<!\\[abefnrtvE])(?:\\[abefnrtvE])++"
    r"(?=[/\\~.]|[A-Za-z](?::|\\[0-7xXuUN]|%[0-9A-Fa-f])"
    r"|(?i:f(?:i(?:l(?:e)?)?)?)(?::|\\[0-7xXuUN]|%[0-9A-Fa-f])|%[0-9A-Fa-f])"
)
_ROOT_TAIL_RE = re.compile(
    r"(?:(?:[:/\\]|%(?:2[fF]|5[cC]))(?i:users\$?|homes?|home\$)(?:[\\/]\.)*+|~[^\s\"'<>|`\\]*?[\\/]\.\.|(?P<tu>~[^\W\d][\w.-]{0,31}))$"
)
_RS_ENC_LBRACK_RE = re.compile(r"\\(?:x5[bB]|u005[bB]|u\{0*5[bB]\}|U0000005[bB]|133)")
_RS_CSI_BODY_RE = re.compile(
    r"(?:[\x07\t\x30-\x3f\x20-\x2f]|\\(?:x[23][0-9A-Fa-f]|u00[23][0-9A-Fa-f]|0[4-7][0-7]))*+"
    r"(?:\\(?:x(?:1[8aA]|85)|u00(?:1[8aA]|85)|03[02]|205)|[\x40-\x5b\x5d-\x7e]|\x18|\x1a|\x85"
    r"|(?=\x1b|\\(?:x1[bB]|u001[bB]|033|[eE]))|\\)"
)
_RS_ST_ESC = r"(?:[eE]|033|x1[bB]|u001[bB]|u\{0*1[bB]\}|U0000001[bB])(?:\\{1,2}|\\(?:x5[cC]|u005[cC]|u\{0*5[cC]\}|U0000005[cC]|134))"
_RS_OSC_END_RE = re.compile(
    rf"\x07|\x9c|\x18|\x1a|\x1b[\x07\t\x90\x98\x9c-\x9f]*+\\"
    rf"|\\(?:a|00?7|x07|u0007|u\{{0*7\}}|U00000007|x9[cC]|u009[cC]|u\{{0*9[cC]\}}|U0000009[cC]|x1[8aA]|u001[8aA]|03[02]|{_RS_ST_ESC})|\n"
)
_RS_DCS_END_RE = re.compile(
    rf"\x9c|\x18|\x1a|\x1b[\x07\t\x90\x98\x9c-\x9f]*+\\"
    rf"|\\(?:x9[cC]|u009[cC]|u\{{0*9[cC]\}}|U0000009[cC]|x1[8aA]|u001[8aA]|03[02]|{_RS_ST_ESC})|\n"
)
_CHAR_ONLY_ESC_PAT = (
    r"\\(?:u([dD][89abAB][0-9A-Fa-f]{2})\\u([dD][cdefCDEF][0-9A-Fa-f]{2})"
    r"|u([0-9A-Fa-f]{4})|u\{([0-9A-Fa-f]++)\}|U([0-9A-Fa-f]{8})|x([0-9A-Fa-f]{2})"
    rf"|N\{{([A-Za-z0-9 -]{{1,80}})\}}|(/|[eE]{_ESC_ANSI_LA}|{_ESC_AFTER_ESC_TA}))"
)
_CHAR_ESC_PAT = (
    r"\\(?:u([dD][89abAB][0-9A-Fa-f]{2})\\u([dD][cdefCDEF][0-9A-Fa-f]{2})"
    r"|u([0-9A-Fa-f]{4})|u\{([0-9A-Fa-f]++)\}|U([0-9A-Fa-f]{8})|x([0-9A-Fa-f]{2})"
    rf"|N\{{([A-Za-z0-9 -]{{1,80}})\}}|([/\\]|[eE]{_ESC_ANSI_LA}|{_ESC_AFTER_ESC_TA}))"
)
_CHAR_ONLY_ESC_RE = re.compile(_CHAR_ONLY_ESC_PAT)
_CHAR_ESC_RE = re.compile(_CHAR_ESC_PAT)
_CHAR_OCT_ESC_RE = re.compile(_CHAR_ESC_PAT[:-1] + r"|([0-3][0-7]{2}|[0-7]{1,2}))")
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
_HOME_USER_W = rf"(?:{_PSEP}{_USER}|{_WSEP}(?!(?:r\\++n|[nrt])(?:\\++(?:r\\++n|[nrt]))*+(?=$|[^\w./\\-])){_USER})"
_WIN_BS = r"\\(?!(?:r\\++n|[nrt])(?:\\++(?:r\\++n|[nrt]))*+(?=$|[^\w./\\-]))(?=[\w.~/\\-])"
_APFS = rf"(?i:System{_WSEP}Volumes{_WSEP}Data{_WSEP})"
_VOLUMES = rf"(?i:Volumes{_WSEP}[^\s\"'<>|`\\/]++(?: [^\s\"'<>|`\\/]++)*+{_WSEP})"
_WSL_MNT = rf"(?i:(?:(?:mnt|cygdrive){_WSEP})?[a-z]{_WSEP})"
_WSL_DISTRO = r"[^\s\"'<>|`\\/]++(?: [^\s\"'<>|`\\/]++)*+"
_URL_USERINFO = r"[A-Za-z0-9._~%!$&'()*+,;=:-]*+@"
_WSL_HOST = rf"(?:{_URL_USERINFO})?(?i:wsl(?:\.localhost\.?|\$))(?::\d*+)?"
_UNC_HOST = r"(?:\[[0-9A-Fa-f:.]++(?:%[A-Za-z0-9._-]++)?\]|[A-Za-z0-9][A-Za-z0-9._-]*+(?:@(?:(?i:SSL)|\d++))*+)"
_DAV_SHARE = rf"(?:(?i:DavWWWRoot){_WSEP})?(?:(?i:[a-z]\$){_WSEP})?"
_HOME_SHARE = r"(?i:users\$?|home[s\$]?)"
_URL_USERINFO_ESC = (
    r"(?:[A-Za-z0-9._~%!$&'()*+,;=:-]"
    r"|\\(?:u[0-9A-Fa-f]{4}|u\{[0-9A-Fa-f]{1,6}\}|U[0-9A-Fa-f]{8}|x[0-9A-Fa-f]{2}|[0-3]?[0-7]{1,2}))*+@"
)
_FILE_SCHEME = r"(?i:(?:[a-z0-9+.-]{1,15}-)?file:)"
_FILE_SEP_ENC = r"(?:[\\/]|\\/|%(?:2[fF]|5[cC]))"
_FILE_USERINFO_STRIP_RE = re.compile(
    rf"((?i:(?:[a-z0-9+.-]{{1,15}}-)?file)(?::|%3[aA]){_FILE_SEP_ENC}{{2}}){_URL_USERINFO_ESC}"
)
_FILE_STOP = r"(?i:file:(?:[\\/]|[a-z][:|]))"
_FILE_STOP_RE = re.compile(_FILE_STOP)
_DRIVE_STOP = r"[A-Za-z]:(?:[\\/]|\.[\\/]|(?i:users)[\\/])"
_DRIVE_USERS_RE = re.compile(rf"[A-Za-z]:(?:{_WSEP}|(?:\.[\\/]++)++)?(?i:users){_WSEP}{_USER}")
_TILDE_SEG_CHAR = r"(?:[^\s\"'<>|`\\/~]|~(?![/\\]))"
_TILDE_SPACE_WORD = (
    rf" (?!\.\.{_WSEP}|(?:and|or|then|else|with|from|into|like|run|use|see|check|pass|for|to|in|of|the|an|is|are|was|were|be|but|not|via)"
    r"(?: |$|[/\\]))[^\s\"'<>|`\\/~()\[\]{};,:]++"
)
_TILDE_FWD_SEG = rf"(?:(?!\.\.{_WSEP}){_TILDE_SEG_CHAR}++(?:{_TILDE_SPACE_WORD}){{0,3}}+/)"
_TILDE_USER_SPACED_BS = rf"~[^\W\d][\w.-]{{0,31}}/(?:[^\s/\\]*+(?:{_TILDE_SPACE_WORD}){{1,3}}+{_WIN_BS})"
_TILDE_REL_HAS_BS = (
    rf"~(?:{_WIN_BS}|/{_TILDE_FWD_SEG}*+"
    rf"(?:(?:\.\./)*+\.\.{_WIN_BS}|(?:\.\./)++[^\s/\\]++{_WIN_BS}|(?!\.\.{_WSEP}){_TILDE_SEG_CHAR}++(?:{_TILDE_SPACE_WORD}){{0,3}}+{_WIN_BS}))"
    rf"|{_TILDE_USER_SPACED_BS}"
)
_NON_FILE_URL = (
    r"(?<![A-Za-z0-9+.\-/:_~\\@])(?i:[a-z][a-z0-9+.-]*+(?<!file)://)"
    rf"(?:{_URL_USERINFO})?+"
    r"(?!(?i:wsl(?:\.localhost\.?|\$)(?:[/\\:]|$)))"
    rf"(?:\[[0-9A-Fa-f:.]++(?:%[A-Za-z0-9._-]++)?\]|(?:(?!{_FILE_STOP}|{_DRIVE_STOP}|(?i:@wsl(?:\.localhost\.?|\$)(?:[/\\:]|$)))[A-Za-z0-9.-]|_(?=[A-Za-z0-9.-])(?!{_FILE_STOP}|{_DRIVE_STOP}))++)(?::\d++)?+(?![@\\])"
    rf"(?![A-Za-z0-9._~%+/@${{}}?;-]*+{_WIN_BS})"
    rf"(?:/(?!~[\\/]|{_TILDE_USER_SPACED_BS}|{_DRIVE_STOP}|{_FILE_STOP})(?:(?!{_FILE_STOP}|{_DRIVE_STOP}|(?i:@wsl(?:\.localhost\.?|\$)(?:[/\\:]|$)))[A-Za-z0-9._~%+@-])*+)*+"
)
_NON_FILE_URL_RE = re.compile(_NON_FILE_URL)
_TILDE_HOME = (
    rf"~(?:[^\W\d][\w.-]{{0,31}}+{_WSEP}"
    rf"(?:\.[\w.-]|[\w-]++(?:~[0-9]++)?(?:\.[^\W\d]|{_WSEP}[\w.-])|[^\W\d][\w-]{{2,}}+|[^\x00-\x7f][\w-]*+)"
    rf"|{_WSEP}(?:(?!\.\.{_WSEP}){_TILDE_SEG_CHAR}++(?:{_TILDE_SPACE_WORD}){{0,3}}+{_WSEP})*+\.\.{_WSEP}(?:\.\.{_WSEP})*+{_USER})"
)
_MACOS_RUNNER = "/".join(("", "Users", "libration-ci"))
_GHA_MACOS_RUNNER = "/".join(("", "Users", "runner"))
_CI_WORK_PREFIX = "/".join(("", "home", "runner", "work", ""))
_UNC_TAIL = (
    rf"(?:{_WSL_HOST}{_WSEP}{_WSL_DISTRO}{_WSEP}(?:(?i:mnt{_WSEP}[a-z]{_WSEP})?(?i:users)|(?i:home))"
    rf"|{_UNC_HOST}{_WSEP}{_DAV_SHARE}{_HOME_SHARE}){_WSEP}{_USER}"
)
_NT_PREFIX = r"(?:\?{1,2}|\.|(?i:DosDevices|GLOBAL\?\?))"
_NT_MUP_PROV = rf"(?:;[^\s\"'<>|`\\/]*+{_WSEP}){{0,3}}+"
_NT_OBJ_TAIL = (
    rf"(?:(?i:Device){_WSEP}(?:(?i:Mup|LanmanRedirector|WebDavRedirector){_WSEP}{_NT_MUP_PROV}{_UNC_TAIL}"
    rf"|[A-Za-z0-9._-]++{_WSEP}(?:[A-Za-z0-9._-]++{_WSEP})?{_HOME_SHARE}{_WSEP}{_USER})"
    rf"|(?i:Volume)\{{[0-9A-Fa-f-]++\}}{_WSEP}{_HOME_SHARE}{_WSEP}{_USER})"
)
_NT_DEVICE_BODY = (
    rf"(?:{_NT_PREFIX}[\\/]++)?"
    rf"(?:(?i:GLOBALROOT){_WSEP}(?:{_NT_OBJ_TAIL}"
    rf"|{_NT_PREFIX}[\\/]++(?:(?i:UNC)[\\/]++{_UNC_TAIL}|{_NT_OBJ_TAIL}|[A-Za-z]:(?:{_WSEP}|(?:\.[\\/]++)++)?(?i:users){_WSEP}{_USER}))"
    rf"|{_NT_OBJ_TAIL})"
)
_FILE_URI_BODY = (
    rf"(?:[\\/]{{2,}}+{_WSL_HOST}{_WSEP}{_WSL_DISTRO}{_WSEP}"
    rf"(?:(?i:mnt{_WSEP}[a-z]{_WSEP})?(?i:users)|(?i:home)){_WSEP}{_USER}"
    rf"|(?:[\\/]{{2}}(?:{_URL_USERINFO})?[^/\s\"'<>|`\\@]*+{_WSEP}|{_WSEP})"
    rf"(?:(?:{_APFS}|{_VOLUMES})(?i:users|home){_WSEP}{_USER}"
    rf"|(?:{_WSL_MNT})?(?i:users){_WSEP}{_USER}"
    rf"|(?i:home){_WSEP}{_USER}"
    rf"|{_TILDE_HOME}"
    rf"|(?:{_NT_PREFIX}[\\/]++)?[A-Za-z][:|](?:{_WSEP}|(?:\.[\\/]++)++)?(?i:users){_WSEP}{_USER}"
    rf"|{_NT_DEVICE_BODY}"
    rf"|{_DAV_SHARE}{_HOME_SHARE}{_WSEP}{_USER}"
    rf"|(?:(?:{_NT_PREFIX}[\\/]++)?(?i:UNC)[\\/]++)?{_UNC_TAIL})"
    rf"|[A-Za-z][:|](?:{_WSEP}|(?:\.[\\/]++)++)?(?i:users){_WSEP}{_USER})"
)

_URL_BS_LA = (
    rf"(?:/{{2,}}+(?:(?!//)[^\s\\])*+{_WIN_BS}"
    rf"|/++(?:\./++)*+(?i:users\$?|homes?|home\$)(?:/++(?:\./++)*+)?(?:\.)?{_WIN_BS}"
    rf"|/++(?:\./++)*+(?i:device|volume\{{)(?:(?!/+(?i:device|dosdevices|globalroot|global\?\?|volume\{{))[^\s\\])*+{_WIN_BS}"
    rf"|/++(?:\./++)*+(?:\?{{1,2}}|(?i:dosdevices|globalroot|global\?\?))(?:/+(?:\?{{1,2}}|(?i:globalroot|dosdevices|global\?\?)))?+(?:/+(?i:device|volume\{{))?+"
    rf"(?:(?!/+(?:\?{{1,2}}(?:[/\\]|$)|(?i:device|dosdevices|globalroot|global\?\?|volume\{{)))[^\s\\])*+{_WIN_BS})"
)

PATH_START = re.compile(
    rf"(?=[/\\~A-Za-z.@])(?:(?:(?<![\w./\\~])|(?<=_)(?=[/\\~A-Za-z])|(?<=~~)(?=[/\\A-Za-z]|~(?:[^\W\d]|[/\\]))|(?<=\\)(?=~)|(?<=/)(?=~(?:(?!/~)[^\s\\])*+{_WIN_BS}|{_TILDE_REL_HAS_BS})|(?<=/~)(?=~(?:(?!/~)[^\s\\])*+{_WIN_BS})|(?<=[A-Za-z0-9._~%+@-])(?={_URL_BS_LA}))"
    rf"(?:"
    rf"(?P<safe>(?:{_MACOS_RUNNER}|{_GHA_MACOS_RUNNER})(?=$|[\s/\"'<>|`;)&\]}}:,\\])|{_CI_WORK_PREFIX})"
    rf"|(?P<home>"
    rf"[\\/]++(?:\.[\\/]++)*+"
    rf"(?:(?:{_APFS}|{_VOLUMES})(?i:users|home){_HOME_USER_W}|(?:{_WSL_MNT})?(?i:users){_WSEP}{_USER}|(?i:home){_HOME_USER_W})"
    rf"|(?:[\\/]++{_NT_PREFIX}[\\/]++)?[A-Za-z]:(?:{_WSEP}|(?:\.[\\/]++)++)?(?i:users){_WSEP}{_USER}"
    rf"|(?:[\\/]++{_NT_PREFIX}[\\/]++(?i:UNC)[\\/]++|[\\/]{{2,}}+){_UNC_TAIL}"
    rf"|[\\/]++{_NT_DEVICE_BODY}"
    rf"|{_TILDE_HOME})"
    rf"|{_NON_FILE_URL})"
    rf"|(?P<home_wsl>@(?i:wsl(?:\.localhost\.?|\$))(?::\d*+)?{_WSEP}{_WSL_DISTRO}{_WSEP}(?:(?i:mnt{_WSEP}[a-z]{_WSEP})?(?i:users)|(?i:home)){_WSEP}{_USER})"
    rf"|(?P<home_f>(?:(?<![A-Za-z0-9]){_FILE_SCHEME}|(?i:file:)(?=[\\/]|[A-Za-z][:|])){_FILE_URI_BODY})"
    rf"|(?P<home_p>(?:(?<![\w.~])|(?<=_)|(?<=~~))\.\.{_WSEP}(?:(?:(?:{_APFS}|{_VOLUMES})(?i:users|home)|(?:{_WSL_MNT})?(?i:users)|(?i:home)){_WSEP}{_USER}|{_TILDE_HOME}))"
    rf"|(?P<home_w>(?<=[\\/.~])[A-Za-z]:(?:{_WSEP}|(?:\.[\\/]++)++)?(?i:users){_WSEP}{_USER})"
    rf"|(?P<home_u>(?<!\\)\\++(?:/++(?:\./++)*+|\.[\\/](?:\./++)*+)?(?:"
    rf"(?:(?:{_APFS}|{_VOLUMES})(?i:users|home){_HOME_USER_W}|(?:{_WSL_MNT})?(?i:users){_WSEP}{_USER}|(?i:home){_HOME_USER_W})"
    rf"|(?:{_NT_PREFIX}[\\/]++)?[A-Za-z]:(?:{_WSEP}|(?:\.[\\/]++)++)?(?i:users){_WSEP}{_USER}"
    rf"|{_NT_DEVICE_BODY}"
    rf"|(?:{_NT_PREFIX}[\\/]++(?i:UNC)[\\/]++|(?<=[\\/]{{2}})){_UNC_TAIL}"
    rf"|{_WSL_HOST}{_WSEP}{_WSL_DISTRO}{_WSEP}(?:(?i:mnt{_WSEP}[a-z]{_WSEP})?(?i:users)|(?i:home)){_WSEP}{_USER}))"
    rf")"
)

# Stage 4: Strict fail-closed standalone-literal exemption rules.
# Stops before `-`, `@`, `_` immediately followed by `/` or `\` so a safe tail never swallows
# an adjacent PATH_START boundary (e.g. a safe root followed by `-/<root>/<acct>`).
_SAFE_TAIL_RE = re.compile(r"(?:[A-Za-z0-9./]|[-_](?![/\\])|@(?![/\\]|(?i:wsl(?:\.localhost\.?|\$)(?:[/\\:]|$))))*+")
_SAFE_END_DELIM = frozenset(" \t\r\n\"'<>|`;)&]}:,")
_SAFE_BS_AFTER = frozenset(" \t\r\n\"',)]};")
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


def _dedup_key(s):
    """Memory-bounded O(N) dedup key: keeps short strings directly, 128-bit BLAKE2b for >4KB."""
    if len(s) <= 4096:
        return s
    return (len(s), hashlib.blake2b(s.encode("utf-8", "surrogatepass"), digest_size=16).digest())


def _boundary_space(clean, offsets):
    """Insert a single space before deduplicated strip offsets starting a home-path root."""
    b_parts, prev, last_off = [], 0, -1
    n = len(clean)
    for off in offsets:
        if off <= last_off:
            continue
        last_off = off
        if prev < off < n and (clean[off - 1].isalnum() or clean[off - 1] in "_./\\~"):
            if _ANSI_BOUNDARY.match(clean, off) is not None:
                if prev > 0 and clean[off] in "%\\" and off - prev <= 40:
                    seg = clean[prev:off]
                    if (
                        " " not in seg
                        and "\t" not in seg
                        and "\n" not in seg
                        and _BOUNDARY_ACTIVE_ROOT_RE.search(seg) is not None
                    ):
                        continue
                b_parts.extend((clean[prev:off], " "))
                prev = off
    if prev == 0:
        return None
    b_parts.append(clean[prev:])
    return "".join(b_parts)


def _strip_re_marks(text, pat, marks):
    """Strip all matches of `pat` from `text` in one O(N) pass, remapping deduplicated `marks`
    and recording each strip site. Returns (new_text, new_marks, changed)."""
    if pat.search(text) is None:
        return text, marks, False
    parts, new_marks = [], []
    pos = out_len = mi = 0
    n_marks = len(marks)
    for m in pat.finditer(text):
        s, e = m.start(), m.end()
        while mi < n_marks and marks[mi] <= s:
            if marks[mi] >= pos:
                mo = out_len + (marks[mi] - pos)
                if not new_marks or new_marks[-1] != mo:
                    new_marks.append(mo)
            mi += 1
        if s > pos:
            parts.append(text[pos:s])
            out_len += s - pos
        if not new_marks or new_marks[-1] != out_len:
            new_marks.append(out_len)
        while mi < n_marks and marks[mi] <= e:
            mi += 1
        pos = e
    while mi < n_marks:
        if marks[mi] >= pos:
            mo = out_len + (marks[mi] - pos)
            if not new_marks or new_marks[-1] != mo:
                new_marks.append(mo)
        mi += 1
    if pos < len(text):
        parts.append(text[pos:])
    return "".join(parts), new_marks, True


def _peel_osc_dcs_stack(text, marks):
    """True O(N)-CPU / O(N)-RAM stack-based peeler for arbitrarily nested 7-bit/8-bit OSC
    (`\\x1b]`, `\\x9d`, terminated by BEL/ST) and DCS/SOS/PM/APC (`\\x1b[PX^_]`, `[\\x90\\x98\\x9e\\x9f]`,
    terminated by ST), allowing unpaired C1 controls inside OSC and preserving deduplicated marks."""
    if "\x07" not in text and "\x9c" not in text and "\\" not in text and "\x18" not in text and "\x1a" not in text:
        return text, marks, False
    if _OSC_DCS_RE.search(text) is None:
        return text, marks, False
    n = len(text)
    out, new_marks = [], []
    out_len = 0
    mi, n_marks = 0, len(marks)
    seg_s, seg_e, seg_m = [], [], []
    seg_len = 0
    st_si = array("Q")
    st_pe = array("Q")
    st_sl = array("Q")
    st_ml = array("Q")
    st_ty = bytearray()  # 0 = OSC (BEL or ST), 1 = DCS/SOS/PM/APC (ST only)
    i = 0
    peeled = False
    interior_ctrl = _CSI_INTERIOR_CTRL

    def append_span(a, b):
        nonlocal mi, seg_len
        while mi < n_marks and marks[mi] <= b:
            if marks[mi] >= a:
                mo = seg_len + (marks[mi] - a)
                if not seg_m or seg_m[-1] != mo:
                    seg_m.append(mo)
            mi += 1
        if seg_s and seg_e[-1] == a:
            seg_e[-1] = b
        else:
            seg_s.append(a)
            seg_e.append(b)
        seg_len += b - a

    def flush_stack():
        nonlocal out_len, seg_len
        for rm in seg_m:
            mo = out_len + rm
            if not new_marks or new_marks[-1] != mo:
                new_marks.append(mo)
        for a, b in zip(seg_s, seg_e):
            out.append(text[a:b])
        out_len += seg_len
        seg_s.clear()
        seg_e.clear()
        seg_m.clear()
        seg_len = 0
        del st_si[:]
        del st_pe[:]
        del st_sl[:]
        del st_ml[:]
        st_ty.clear()

    def push_frame(start, end, is_dcs):
        st_si.append(len(seg_s))
        st_pe.append(seg_e[-1] if seg_s else 0)
        st_sl.append(seg_len)
        st_ml.append(len(seg_m))
        st_ty.append(1 if is_dcs else 0)
        append_span(start, end)

    def pop_one(close_end):
        nonlocal seg_len, mi, peeled
        psi = st_si.pop()
        ppe = st_pe.pop()
        psl = st_sl.pop()
        pml = st_ml.pop()
        st_ty.pop()
        if len(seg_s) > psi:
            del seg_s[psi:]
            del seg_e[psi:]
        if psi > 0:
            seg_e[psi - 1] = ppe
        seg_len = psl
        if len(seg_m) > pml:
            del seg_m[pml:]
        peeled = True
        while mi < n_marks and marks[mi] <= close_end:
            mi += 1
        if not st_ty:
            if not new_marks or new_marks[-1] != out_len:
                new_marks.append(out_len)
        else:
            if not seg_m or seg_m[-1] != seg_len:
                seg_m.append(seg_len)

    while i < n:
        if not st_ty:
            m = _OSC_DCS_RE.search(text, i)
            if m is None:
                while mi < n_marks:
                    if marks[mi] >= i:
                        mo = out_len + (marks[mi] - i)
                        if not new_marks or new_marks[-1] != mo:
                            new_marks.append(mo)
                    mi += 1
                out.append(text[i:])
                out_len += n - i
                break
            s, e = m.start(), m.end()
            while mi < n_marks and marks[mi] <= s:
                if marks[mi] >= i:
                    mo = out_len + (marks[mi] - i)
                    if not new_marks or new_marks[-1] != mo:
                        new_marks.append(mo)
                mi += 1
            if s > i:
                out.append(text[i:s])
                out_len += s - i
            is_dcs = text[s] in "\x90\x98\x9e\x9f" or (text[s] == "\x1b" and text[e - 1] != "]")
            push_frame(s, e, is_dcs)
            i = e
            continue

        ch = text[i]
        if ch == "\n":
            flush_stack()
            out.append("\n")
            out_len += 1
            i += 1
            continue
        if ch == "\x18" or ch == "\x1a":
            i += 1
            pop_one(i)
            continue
        if ch == "\x07":
            if st_ty[-1] == 0:
                i += 1
                pop_one(i)
                continue
            append_span(i, i + 1)
            i += 1
            continue
        if ch == "\x9c":
            i += 1
            pop_one(i)
            continue
        if ch == "\x1b":
            j = i + 1
            while j < n and text[j] in interior_ctrl:
                j += 1
            if j < n:
                nxt = text[j]
                if nxt == "\\":
                    i = j + 1
                    pop_one(i)
                    continue
                if nxt == "]":
                    push_frame(i, j + 1, False)
                    i = j + 1
                    continue
                if nxt in "PX^_":
                    push_frame(i, j + 1, True)
                    i = j + 1
                    continue

        append_span(i, i + 1)
        i += 1

    if st_ty:
        flush_stack()
    if not peeled:
        return text, marks, False
    return "".join(out), new_marks, True


def _peel_csi_stack(text, marks, *, c1_mode="full"):
    """True O(N)-CPU / O(N)-RAM stack-based peeler for arbitrarily deep nested CSI sequences
    (`\\x1b[`, `\\x9b`, `^[[`, including VT100 BEL/TAB/ST and unpaired C1 controls inside CSI
    bodies or between ESC and `[`), preserving exact deduplicated strip-site offsets."""
    if _CSI_INTRO_RE.search(text) is None:
        return text, marks, False
    n = len(text)
    out, new_marks = [], []
    out_len = 0
    mi, n_marks = 0, len(marks)
    # Coalesced span buffer for open CSI frames (zero per-frame list/string allocations).
    seg_s, seg_e, seg_m = [], [], []
    seg_len = 0
    st_si = array("Q")
    st_pe = array("Q")
    st_sl = array("Q")
    st_ml = array("Q")
    st_pf = bytearray()  # bit 2 = is_c1_no_param, bit 1 = phase (0:param, 1:interm), bit 0 = is_c1_bare_strict
    i = 0
    peeled = False
    interior_ctrl = _CSI_INTERIOR_CTRL
    is_bare_mode = c1_mode == "bare"
    is_sgr_mode = c1_mode == "sgr"

    def append_span(a, b):
        nonlocal mi, seg_len
        while mi < n_marks and marks[mi] <= b:
            if marks[mi] >= a:
                mo = seg_len + (marks[mi] - a)
                if not seg_m or seg_m[-1] != mo:
                    seg_m.append(mo)
            mi += 1
        if seg_s and seg_e[-1] == a:
            seg_e[-1] = b
        else:
            seg_s.append(a)
            seg_e.append(b)
        seg_len += b - a

    def flush_stack():
        nonlocal out_len, seg_len
        for rm in seg_m:
            mo = out_len + rm
            if not new_marks or new_marks[-1] != mo:
                new_marks.append(mo)
        for a, b in zip(seg_s, seg_e):
            out.append(text[a:b])
        out_len += seg_len
        seg_s.clear()
        seg_e.clear()
        seg_m.clear()
        seg_len = 0
        del st_si[:]
        del st_pe[:]
        del st_sl[:]
        del st_ml[:]
        st_pf.clear()

    def push_frame(start, end):
        st_si.append(len(seg_s))
        st_pe.append(seg_e[-1] if seg_s else 0)
        st_sl.append(seg_len)
        st_ml.append(len(seg_m))
        is_c1 = end - start == 1 and text[start] == "\x9b"
        st_pf.append((5 if is_bare_mode else 4) if is_c1 else 0)
        append_span(start, end)

    while i < n:
        if not st_pf:
            m = _CSI_INTRO_RE.search(text, i)
            if m is None:
                while mi < n_marks:
                    if marks[mi] >= i:
                        mo = out_len + (marks[mi] - i)
                        if not new_marks or new_marks[-1] != mo:
                            new_marks.append(mo)
                    mi += 1
                out.append(text[i:])
                out_len += n - i
                break
            s, e = m.start(), m.end()
            while mi < n_marks and marks[mi] <= s:
                if marks[mi] >= i:
                    mo = out_len + (marks[mi] - i)
                    if not new_marks or new_marks[-1] != mo:
                        new_marks.append(mo)
                mi += 1
            if s > i:
                out.append(text[i:s])
                out_len += s - i
            if (e - s == 2 and text[s] == "\x1b") or text[s] == "^":
                csi_m = _CSI_PEEL_FAST_RE.match(text, e)
                if csi_m is not None:
                    peeled = True
                    i = csi_m.end()
                    while mi < n_marks and marks[mi] <= i:
                        mi += 1
                    if not new_marks or new_marks[-1] != out_len:
                        new_marks.append(out_len)
                    continue
            elif text[s] == "\x9b" and e < n:
                ch0 = text[e]
                o0 = ord(ch0)
                if 0x30 <= o0 <= 0x3F:
                    csi_m = _CSI_PEEL_FAST_RE.match(text, e)
                    if csi_m is not None:
                        peeled = True
                        i = csi_m.end()
                        while mi < n_marks and marks[mi] <= i:
                            mi += 1
                        if not new_marks or new_marks[-1] != out_len:
                            new_marks.append(out_len)
                        continue
                elif 0x40 <= o0 <= 0x7E:
                    if is_bare_mode or (is_sgr_mode and ch0 not in "JKm") or ch0 == "\\":
                        while mi < n_marks and marks[mi] <= e:
                            if marks[mi] >= s:
                                mo = out_len + (marks[mi] - s)
                                if not new_marks or new_marks[-1] != mo:
                                    new_marks.append(mo)
                            mi += 1
                        out.append("\x9b")
                        out_len += 1
                        i = e
                        continue
                    peeled = True
                    i = e + 1
                    while mi < n_marks and marks[mi] <= i:
                        mi += 1
                    if not new_marks or new_marks[-1] != out_len:
                        new_marks.append(out_len)
                    continue
                elif 0x20 <= o0 <= 0x2F and (is_bare_mode or ch0 != "!"):
                    while mi < n_marks and marks[mi] <= e:
                        if marks[mi] >= s:
                            mo = out_len + (marks[mi] - s)
                            if not new_marks or new_marks[-1] != mo:
                                new_marks.append(mo)
                        mi += 1
                    out.append("\x9b")
                    out_len += 1
                    i = e
                    continue
            push_frame(s, e)
            i = e
            continue

        ch = text[i]
        # Nested CSI introducer?
        if ch == "\x1b":
            j = i + 1
            while j < n and text[j] in interior_ctrl:
                j += 1
            if j < n and text[j] == "[":
                push_frame(i, j + 1)
                i = j + 1
                continue
            flush_stack()
            continue
        if ch == "\x9b":
            push_frame(i, i + 1)
            i += 1
            continue
        if ch == "^" and i + 2 < n and text[i + 1] == "[" and text[i + 2] == "[":
            push_frame(i, i + 3)
            i += 3
            continue

        if ch in interior_ctrl:
            append_span(i, i + 1)
            i += 1
            continue

        if ch == "\x18" or ch == "\x1a":
            psi = st_si.pop()
            ppe = st_pe.pop()
            psl = st_sl.pop()
            pml = st_ml.pop()
            st_pf.pop()
            if len(seg_s) > psi:
                del seg_s[psi:]
                del seg_e[psi:]
            if psi > 0:
                seg_e[psi - 1] = ppe
            seg_len = psl
            if len(seg_m) > pml:
                del seg_m[pml:]
            peeled = True
            i += 1
            while mi < n_marks and marks[mi] <= i:
                mi += 1
            if not st_pf:
                if not new_marks or new_marks[-1] != out_len:
                    new_marks.append(out_len)
            else:
                if not seg_m or seg_m[-1] != seg_len:
                    seg_m.append(seg_len)
            continue

        o = ord(ch)
        if 0x30 <= o <= 0x3F:
            if (st_pf[-1] & 2) == 0:
                st_pf[-1] &= ~5
                append_span(i, i + 1)
                i += 1
                continue
            flush_stack()
            continue
        if 0x20 <= o <= 0x2F:
            if (st_pf[-1] & 1) or ((st_pf[-1] & 4) and (is_sgr_mode or ch != "!")):
                # Bare C1 CSI (`\x9b`) before intermediate bytes (except `!` for DECSTR)
                # with no param byte: do not eat path/punctuation chars.
                flush_stack()
                continue
            st_pf[-1] = 2  # phase=1, clear c1-no-param flags
            append_span(i, i + 1)
            i += 1
            continue
        if 0x40 <= o <= 0x7E:
            if (st_pf[-1] & 1) or ((st_pf[-1] & 4) and (ch == "\\" or (is_sgr_mode and ch not in "JKm"))):
                # Bare C1 CSI (`\x9b`) before backslash, or before non-SGR letter in bare/sgr mode.
                flush_stack()
                continue
            psi = st_si.pop()
            ppe = st_pe.pop()
            psl = st_sl.pop()
            pml = st_ml.pop()
            st_pf.pop()
            if len(seg_s) > psi:
                del seg_s[psi:]
                del seg_e[psi:]
            if psi > 0:
                seg_e[psi - 1] = ppe
            seg_len = psl
            if len(seg_m) > pml:
                del seg_m[pml:]
            peeled = True
            i += 1
            while mi < n_marks and marks[mi] <= i:
                mi += 1
            if not st_pf:
                if not new_marks or new_marks[-1] != out_len:
                    new_marks.append(out_len)
            else:
                if not seg_m or seg_m[-1] != seg_len:
                    seg_m.append(seg_len)
            continue

        flush_stack()

    if st_pf:
        flush_stack()
    if not peeled:
        return text, marks, False
    return "".join(out), new_marks, True


def _strip_vt500_abort(text, marks, *, bare=False, clean_only=False):
    """Single-pass O(N) ECMA-48 / VT500 state-machine stripper handling aborted CSI/OSC/DCS/ESC
    sequences (`CAN` \\x18 / `SUB` \\x1a / `NEL` \\x85 abort and `ESC`/C1 restart) while flushing
    unclosed sequences verbatim and piping output through `_peel_and_strip` so `^[[` and residual
    nested CSI are always stripped."""
    n = len(text)
    out, new_marks = [], []
    out_len = 0
    mi, n_marks = 0, len(marks)
    GROUND, ESC, ESC_INTERM, CSI, OSC, DCS = 0, 1, 2, 3, 4, 5
    state = GROUND
    seq_start = 0
    csi_phase = 0
    csi_c1_bare = False
    i = 0

    def emit_verbatim(a, b):
        nonlocal mi, out_len
        while mi < n_marks and marks[mi] <= b:
            if marks[mi] >= a:
                mo = out_len + (marks[mi] - a)
                if not new_marks or new_marks[-1] != mo:
                    new_marks.append(mo)
            mi += 1
        if b > a:
            out.append(text[a:b])
            out_len += b - a

    def discard_seq(end_pos):
        nonlocal mi
        while mi < n_marks and marks[mi] <= end_pos:
            mi += 1
        if not new_marks or new_marks[-1] != out_len:
            new_marks.append(out_len)

    def start_c1(pos, ch):
        nonlocal seq_start, state, csi_phase, csi_c1_bare
        seq_start = pos
        if ch == "\x9b":
            state = CSI
            csi_phase = 0
            csi_c1_bare = True
        elif ch == "\x9d":
            state = OSC
        else:
            state = DCS

    while i < n:
        if state == GROUND:
            m = _VT500_INTRO_RE.search(text, i)
            if m is None:
                emit_verbatim(i, n)
                break
            s = m.start()
            if s > i:
                emit_verbatim(i, s)
            ch = text[s]
            if ch == "\x1b":
                if s + 1 < n:
                    nxt = text[s + 1]
                    if nxt == "[":
                        csi_m = _CSI_VT500_FAST_RE.match(text, s + 2)
                        if csi_m is not None:
                            i = csi_m.end()
                            while i + 1 < n and text[i] == "\x1b" and text[i + 1] == "[":
                                csi_m2 = _CSI_VT500_FAST_RE.match(text, i + 2)
                                if csi_m2 is None:
                                    break
                                i = csi_m2.end()
                            discard_seq(i)
                            continue
                    elif not bare and nxt not in "]PX^_\x1b\t\x07\x9c\x90\x98\x9d\x9e\x9f":
                        esc_m = _ESC_OTHER_FULL_RE.match(text, s)
                        if esc_m is not None:
                            i = esc_m.end()
                            discard_seq(i)
                            continue
                seq_start = s
                state = ESC
            elif ch == "^":
                csi_m = _CSI_VT500_FAST_RE.match(text, s + 3)
                if csi_m is not None:
                    i = csi_m.end()
                    discard_seq(i)
                    continue
                seq_start = s
                state = CSI
                csi_phase = 0
                csi_c1_bare = False
                i = s + 3
                continue
            else:
                if ch == "\x9b" and s + 1 < n:
                    ch0 = text[s + 1]
                    o0 = ord(ch0)
                    if 0x30 <= o0 <= 0x3F:
                        csi_m = _CSI_VT500_FAST_RE.match(text, s + 1)
                        if csi_m is not None:
                            i = csi_m.end()
                            discard_seq(i)
                            continue
                    elif 0x40 <= o0 <= 0x7E:
                        if bare or ch0 == "\\":
                            emit_verbatim(s, s + 1)
                            i = s + 1
                            continue
                        i = s + 2
                        discard_seq(i)
                        continue
                    elif 0x20 <= o0 <= 0x2F and (bare or ch0 != "!"):
                        emit_verbatim(s, s + 1)
                        i = s + 1
                        continue
                start_c1(s, ch)
            i = s + 1
            continue

        ch = text[i]
        if ch == "\x18" or ch == "\x1a" or ch == "\x85":
            i += 1
            discard_seq(i)
            state = GROUND
            continue
        if ch == "\n":
            emit_verbatim(seq_start, i + 1)
            i += 1
            state = GROUND
            continue

        if state == OSC or state == DCS:
            if ch == "\x07" and state == OSC:
                i += 1
                discard_seq(i)
                state = GROUND
                continue
            if ch == "\x9c":
                i += 1
                discard_seq(i)
                state = GROUND
                continue
            if ch == "\x1b":
                j = i + 1
                while j < n and (text[j] == "\t" or (state == DCS and text[j] == "\x07")):
                    j += 1
                if j < n and text[j] == "\\":
                    i = j + 1
                    discard_seq(i)
                    state = GROUND
                    continue
                discard_seq(i)
                seq_start = i
                state = ESC
                i += 1
                continue
            if ch in "\x9b\x9d\x90\x98\x9e\x9f":
                discard_seq(i)
                start_c1(i, ch)
                i += 1
                continue
            if ch == "^" and i + 2 < n and text[i + 1] == "[" and text[i + 2] == "[":
                discard_seq(i)
                seq_start = i
                state = CSI
                csi_phase = 0
                csi_c1_bare = False
                i += 3
                continue
            i += 1
            continue

        if ch == "\x1b":
            discard_seq(i)
            seq_start = i
            state = ESC
            i += 1
            continue
        if ch in "\x9b\x9d\x90\x98\x9e\x9f":
            discard_seq(i)
            start_c1(i, ch)
            i += 1
            continue
        if ch == "^" and i + 2 < n and text[i + 1] == "[" and text[i + 2] == "[":
            discard_seq(i)
            seq_start = i
            state = CSI
            csi_phase = 0
            csi_c1_bare = False
            i += 3
            continue

        o = ord(ch)
        if state == ESC:
            if ch in "\t\x07\x9c":
                i += 1
                continue
            if ch == "[":
                state = CSI
                csi_phase = 0
                csi_c1_bare = False
                i += 1
                continue
            if ch == "]":
                state = OSC
                i += 1
                continue
            if ch in "PX^_":
                state = DCS
                i += 1
                continue
            if not bare and 0x20 <= o <= 0x2F:
                state = ESC_INTERM
                i += 1
                continue
            if not bare and 0x30 <= o <= 0x7E:
                i += 1
                discard_seq(i)
                state = GROUND
                continue
            emit_verbatim(seq_start, i)
            state = GROUND
            continue

        if state == ESC_INTERM:
            if ch in "\t\x07\x9c":
                i += 1
                continue
            if 0x20 <= o <= 0x2F:
                i += 1
                continue
            if 0x30 <= o <= 0x7E:
                i += 1
                discard_seq(i)
                state = GROUND
                continue
            emit_verbatim(seq_start, i)
            state = GROUND
            continue

        # state == CSI
        if ch in "\t\x07\x9c":
            i += 1
            continue
        if 0x30 <= o <= 0x3F:
            if csi_phase == 0:
                csi_c1_bare = False
                i += 1
                continue
            emit_verbatim(seq_start, i)
            state = GROUND
            continue
        if 0x20 <= o <= 0x2F:
            if csi_c1_bare and (bare or ch != "!"):
                emit_verbatim(seq_start, i)
                state = GROUND
                continue
            csi_phase = 1
            csi_c1_bare = False
            i += 1
            continue
        if 0x40 <= o <= 0x7E:
            if csi_c1_bare and (bare or ch == "\\"):
                emit_verbatim(seq_start, i)
                state = GROUND
                continue
            i += 1
            discard_seq(i)
            state = GROUND
            continue
        emit_verbatim(seq_start, i)
        state = GROUND

    if state != GROUND:
        emit_verbatim(seq_start, n)
    vt_out = "".join(out)
    if clean_only:
        cur = vt_out
        if _VT500_REPEEL_RE.search(cur) is not None:
            for _ in range(4):
                oh = ch = eh = False
                if _OSC_DCS_RE.search(cur) is not None:
                    cur, _, oh = _peel_osc_dcs_stack(cur, ())
                if _CSI_INTRO_RE.search(cur) is not None:
                    cur, _, ch = _peel_csi_stack(cur, (), c1_mode="full")
                if "\x1b" in cur:
                    cur, _, eh = _strip_re_marks(cur, _ESC_OTHER_FULL_RE, ())
                if not oh and not ch and not eh:
                    break
        return _INVIS_CTRL_RUN.sub("", cur)
    if _VT500_REPEEL_RE.search(vt_out) is not None:
        return _peel_and_strip(vt_out, new_marks, esc_mode="bare" if bare else "full")
    clean, final_marks, _ = _strip_re_marks(vt_out, _INVIS_CTRL_RUN, new_marks)
    res = [clean]
    if final_marks:
        b_text = _boundary_space(clean, final_marks)
        if b_text is not None and b_text != clean:
            res.append(b_text)
    return res


def _peel_and_strip(seed, initial_marks, *, esc_mode):
    """Unified O(N) peeler: strip nested OSC/DCS via stack peeler, peel arbitrarily nested CSI
    via stack peeler, and strip mode-appropriate ISO-2022/2-byte ESC inside the bounded loop so
    ESC-split CSI/OSC reassembles and peels cleanly, preserving exact deduplicated strip marks."""
    cur, marks = seed, initial_marks
    c1_mode = "sgr" if esc_mode == "c1_sgr" else ("bare" if esc_mode in ("bare", "struct") else "full")
    for _ in range(8):
        osc_hit = csi_hit = esc_hit = False
        if _OSC_DCS_RE.search(cur) is not None:
            cur, marks, osc_hit = _peel_osc_dcs_stack(cur, marks)
        if _CSI_INTRO_RE.search(cur) is not None:
            cur, marks, csi_hit = _peel_csi_stack(cur, marks, c1_mode=c1_mode)
        if "\x1b" in cur:
            if esc_mode in ("full", "c1_sgr"):
                cur, marks, esc_hit = _strip_re_marks(cur, _ESC_OTHER_FULL_RE, marks)
            elif esc_mode == "struct":
                cur, marks, esc_hit = _strip_re_marks(cur, _ESC_OTHER_STRUCT_RE, marks)
        if not osc_hit and not csi_hit and not esc_hit:
            break
    # Final O(N) strip of any remaining controls/invisibles (including bare `\x1b` / `\x9b`).
    clean, final_marks, _ = _strip_re_marks(cur, _INVIS_CTRL_RUN, marks)

    out = [clean]
    if final_marks:
        b_text = _boundary_space(clean, final_marks)
        if b_text is not None and b_text != clean:
            out.append(b_text)
    run_re = _STRIP_RUN if esc_mode in ("full", "c1_sgr") else _RAW_INVIS_RUN if esc_mode == "struct" else _BARE_INVIS_RUN
    spaced = run_re.sub(" ", seed)
    if spaced != clean and spaced not in out:
        out.append(spaced)
    return out


def _strip_compact(text, include_btext_canon=False, all_modes_canon=True):
    """Stage 1: Strip ANSI escapes, C0/C1 controls (incl. CR, NEL, bare ESC, bare C1, TAB/BEL/ST
    inside CSI, and VT500 CAN/SUB/ESC-restart aborts), and Unicode Cf/Default-Ignorables. Returns
    (primary_canon, secondary_canon, all_variants) with strictly bounded O(N) CPU and O(N) RAM."""
    if _STRIP_ANY.search(text) is None:
        return (), (), ()
    all_out, seen = [], {_dedup_key(text)}
    primary, sec_hi, sec_lo = [], [], []
    canon_seen = {_dedup_key(text)}

    def add(v):
        k = _dedup_key(v)
        if k not in seen:
            seen.add(k)
            all_out.append(v)

    def add_canon(v, tier):
        add(v)
        if "%" not in v and "\\" not in v:
            return
        k = _dedup_key(v)
        if k not in canon_seen:
            canon_seen.add(k)
            if tier == 0:
                primary.append(v)
            elif tier == 1:
                sec_hi.append(v)
            else:
                sec_lo.append(v)

    def emit_mode(seed, marks, mode, record_canon, is_primary):
        res = _peel_and_strip(seed, marks, esc_mode=mode)
        for v in res:
            add(v)
        if record_canon and res:
            add_canon(res[0], 0 if is_primary else 1)
            if include_btext_canon and len(res) > 1:
                add_canon(res[1], 1 if is_primary else 2)

    def emit(seed, marks):
        emit_mode(seed, marks, "full", True, True)
        if _ESC_OTHER_STRUCT_RE.search(seed) is not None and (
            _BARE_ESC_LETTER_RE.search(seed) is not None or "\x9b" in seed
        ):
            emit_mode(seed, marks, "struct", all_modes_canon, False)
        if _BARE_ESC_OR_C1_RE.search(seed) is not None:
            emit_mode(seed, marks, "bare", all_modes_canon, False)
        if _C1_SGR_RE.search(seed) is not None and _BARE_C1_NON_SGR_RE.search(seed) is not None:
            emit_mode(seed, marks, "c1_sgr", all_modes_canon, False)

    # Pre-strip non-ANSI invisibles/controls while preserving exact strip-site marks.
    pre_clean, pre_marks, pre_changed = _strip_re_marks(text, _PRE_ANSI_INVIS_RE, [])

    if not pre_changed:
        emit(text, [])
    else:
        add(_STRIP_RUN.sub(" ", text))
        add(pre_clean)
        if _STRIP_ANY.search(pre_clean) is not None:
            emit(pre_clean, pre_marks)
        else:
            add_canon(pre_clean, 0)
            if pre_marks:
                b_pre = _boundary_space(pre_clean, pre_marks)
                if b_pre is not None and b_pre != pre_clean:
                    add(b_pre)
                    if include_btext_canon:
                        add_canon(b_pre, 1)

    # VT500 abort/restart pass runs on `u_clean` (only Unicode invisibles stripped, leaving
    # all C0/C1 control bytes intact so unclosed CSI/caret-CSI never fuses across them).
    u_clean, u_marks, _ = _strip_re_marks(text, _UNICODE_INVIS_RUN, [])
    m1 = _VT500_INTRO_RE.search(u_clean)
    if m1 is not None and (
        _VT500_BREAK_RE.search(u_clean) is not None
        or _VT500_INTRO_RE.search(u_clean, m1.end()) is not None
    ):
        vt_res = _strip_vt500_abort(u_clean, u_marks, bare=False)
        for v in vt_res:
            add(v)
        if all_modes_canon and vt_res:
            add_canon(vt_res[0], 1)
            if include_btext_canon and len(vt_res) > 1:
                add_canon(vt_res[1], 2)
        if _BARE_ESC_OR_C1_RE.search(u_clean) is not None:
            vtb_res = _strip_vt500_abort(u_clean, u_marks, bare=True)
            for v in vtb_res:
                add(v)
            if all_modes_canon and vtb_res:
                add_canon(vtb_res[0], 1)
                if include_btext_canon and len(vtb_res) > 1:
                    add_canon(vtb_res[1], 2)
    return primary, sec_hi + sec_lo, all_out


def _decode_esc_match(m):
    g = m.lastindex
    if g == 2:
        hi, lo = int(m.group(1), 16), int(m.group(2), 16)
        return chr(0x10000 + ((hi - 0xD800) << 10) + (lo - 0xDC00))
    if g in (3, 4, 5, 6):
        hx = m.group(g)
        if g == 4:
            hx = hx.lstrip("0") or "0"
            if len(hx) > 6:
                return m.group(0)
        cp = int(hx, 16)
        return chr(cp) if cp <= 0x10FFFF and not (0xD800 <= cp <= 0xDFFF) else m.group(0)
    if g == 7:
        try:
            return unicodedata.lookup(m.group(7))
        except KeyError:
            return m.group(0)
    if g == 8:
        return _ESC_SIMPLE[m.group(8)]
    if g == 9 and (val := int(m.group(9), 8)) <= 0xFF:
        return chr(val)
    return m.group(0)


def _sub_plain(esc_re, text):
    return esc_re.sub(_decode_esc_match, text)


def _strip_gap(chunk):
    """Fast disjoint O(N) ANSI/control stripper for `_sub_root_safe` inter-match gaps."""
    if "\x85" in chunk or "\x18" in chunk or "\x1a" in chunk:
        return _strip_vt500_abort(chunk, (), bare=False, clean_only=True)
    cur = chunk
    for _ in range(4):
        oh = ch = eh = False
        if _OSC_DCS_RE.search(cur) is not None:
            cur, _, oh = _peel_osc_dcs_stack(cur, ())
        if _CSI_INTRO_RE.search(cur) is not None:
            cur, _, ch = _peel_csi_stack(cur, (), c1_mode="full")
        if "\x1b" in cur:
            cur, _, eh = _strip_re_marks(cur, _ESC_OTHER_FULL_RE, ())
        if not oh and not ch and not eh:
            break
    g1 = _INVIS_CTRL_RUN.sub("", cur)
    if _ROOT_TAIL_RE.search(g1[-40:]) is None and any(c in chunk for c in "sSeE~.$"):
        m1 = _VT500_INTRO_RE.search(chunk)
        if m1 is not None and _VT500_INTRO_RE.search(chunk, m1.end()) is not None:
            g2 = _strip_vt500_abort(chunk, (), bare=False, clean_only=True)
            if _ROOT_TAIL_RE.search(g2[-40:]) is not None:
                return g2
    return g1


def _sub_root_safe(esc_re, text):
    """Proven-O(N) streaming root-separator-preserving escape decoder: decodes char/octal/`\\\\`
    escapes via C-speed `re.sub` while preserving any non-slash escape immediately following a
    decoded home/tilde/traversal root (`Users`, `Users\\.*`, `home`, `homes`, `~...\\..`, `~user`),
    while allowing encoded ANSI/C0/C1/invisible splits and pre-root whitespace escapes to decode."""
    last_end = 0
    skip_tail_until = 0
    osc_fail_nl = -1
    dcs_fail_nl = -1
    tail = ""
    n = len(text)
    has_strip = _STRIP_ANY.search(text) is not None

    def skip_osc_dcs(pos, is_dcs):
        nonlocal skip_tail_until, osc_fail_nl, dcs_fail_nl
        if pos < skip_tail_until or pos < (dcs_fail_nl if is_dcs else osc_fail_nl):
            return
        m_end = (_RS_DCS_END_RE if is_dcs else _RS_OSC_END_RE).search(text, pos)
        if m_end is None:
            if is_dcs:
                dcs_fail_nl = n + 1
            else:
                osc_fail_nl = n + 1
        elif m_end.group(0) == "\n":
            if is_dcs:
                dcs_fail_nl = m_end.start()
            else:
                osc_fail_nl = m_end.start()
        else:
            skip_tail_until = m_end.end()

    def cb(m):
        nonlocal last_end, skip_tail_until, tail
        s = m.start()
        if s < skip_tail_until:
            last_end = m.end()
            return _decode_esc_match(m)
        seg_start = last_end if last_end >= skip_tail_until else skip_tail_until
        if s > seg_start:
            if has_strip:
                chunk = text[seg_start:s]
                if _VT500_INTRO_RE.search(chunk) is not None or "^[[" in chunk:
                    chunk = _strip_gap(chunk)
                elif not (chunk.isascii() and chunk.isprintable()):
                    chunk = _INVIS_CTRL_RUN.sub("", chunk)
                if chunk:
                    tail = chunk[-40:] if len(chunk) >= 40 else (tail + chunk)[-40:]
            elif s - seg_start >= 40:
                tail = text[s - 40 : s]
            else:
                tail = (tail + text[seg_start:s])[-40:]
        last_end = m.end()
        dec = _decode_esc_match(m)
        if dec == "/" or dec == "\\":
            emitted = dec
        else:
            is_root = False
            if tail and (tail[-1] in "sSeE$." or "~" in tail):
                m_rt = _ROOT_TAIL_RE.search(tail)
                if m_rt is not None:
                    if m_rt.group("tu") is not None:
                        is_root = (not m.group(0)[1].isdigit()) or (last_end < n and text[last_end] in "./\\")
                    else:
                        is_root = True
            if is_root:
                emitted = m.group(0)
            else:
                if dec == "\x1b" and last_end < n:
                    j = last_end
                    while j < n and text[j] in _CSI_INTERIOR_CTRL:
                        j += 1
                    if j < n:
                        nxt = text[j]
                        if nxt == "[":
                            csi_m = _RS_CSI_BODY_RE.match(text, j + 1)
                            if csi_m is not None:
                                skip_tail_until = csi_m.end()
                            return "\x1b"
                        if nxt == "\\" and (lb_m := _RS_ENC_LBRACK_RE.match(text, j)) is not None:
                            csi_m = _RS_CSI_BODY_RE.match(text, lb_m.end())
                            if csi_m is not None:
                                skip_tail_until = csi_m.end()
                            return "\x1b"
                        if nxt == "]":
                            skip_osc_dcs(j + 1, False)
                            return "\x1b"
                        if nxt in "PX^_":
                            skip_osc_dcs(j + 1, True)
                            return "\x1b"
                        if nxt == "\\":
                            return "\x1b"
                        esc_m = _ESC_OTHER_FULL_BODY_RE.match(text, j)
                        if esc_m is not None:
                            skip_tail_until = esc_m.end()
                            return "\x1b"
                if dec == "\x9b":
                    csi_m = _RS_CSI_BODY_RE.match(text, last_end)
                    if csi_m is not None:
                        skip_tail_until = csi_m.end()
                    return "\x9b"
                if dec == "\x9d":
                    skip_osc_dcs(last_end, False)
                    return "\x9d"
                if dec in "\x90\x98\x9e\x9f":
                    skip_osc_dcs(last_end, True)
                    return dec
                if len(dec) == 1:
                    o = ord(dec)
                    if (0 <= o <= 0x1F and o not in (9, 10, 11, 12, 13)) or 0x7F <= o <= 0x9F:
                        return dec
                    if _UNICODE_INVIS_RE.match(dec) is not None or unicodedata.category(dec) == "Cf":
                        return dec
                emitted = dec
        tail = emitted[-40:] if len(emitted) >= 40 else (tail + emitted)[-40:]
        return emitted

    return esc_re.sub(cb, text)


def _decode_fp_branch(text, esc_re, has_esc_re, checked, sub_fn=_sub_plain):
    """Run one bounded fixed-point pass alternating percent-decoding and `esc_re` (3x4),
    checking every intermediate with allow_exempt=False. Returns (hit, final_or_none)."""
    cur = text
    for _ in range(3):
        prev = cur
        if "%" in cur and _PCT_RE.search(cur) is not None:
            for _ in range(3):
                dec = unquote(cur, errors="replace")
                if dec == cur:
                    break
                cur = dec
                k = _dedup_key(cur)
                if k not in checked:
                    checked.add(k)
                    if _has_home_path_raw(cur):
                        return True, cur
                if "%" not in cur or _PCT_RE.search(cur) is None:
                    break
        if "\\" in cur and has_esc_re.search(cur) is not None:
            for _ in range(4):
                dec = sub_fn(esc_re, cur)
                if dec == cur:
                    break
                cur = dec
                k = _dedup_key(cur)
                if k not in checked:
                    checked.add(k)
                    if _has_home_path_raw(cur):
                        return True, cur
                if "\\" not in cur or has_esc_re.search(cur) is None:
                    break
        if cur == prev:
            break
    return False, (cur if cur != text else None)


def _decode_stage2_fp(text, checked):
    """Stage 2: Split bounded fixed-point decoder separating non-destructive character/Unicode/
    hex decoding (Path A1, preserving `\\\\` UNC and decoding ANSI/invisibles for Stage 1) and
    streaming root-separator-preserving decoding (`_sub_root_safe` on pre-unquoted text, handling
    2/4-bs JSON, mid/end-encoded roots, octal/hex usernames) from non-destructive whitespace-prefix
    decoding, octal decoding, and full C/Python control-escape decoding (Path B).
    Returns (hit, primary_canon, secondary_canon)."""
    primary, sec_hi, sec_lo = [], [], []
    canon_seen = {_dedup_key(text)}

    def add_cand(s, tier=2):
        if s is not None and _STRIP_ANY.search(s) is not None:
            k = _dedup_key(s)
            if k not in canon_seen:
                canon_seen.add(k)
                if tier == 0:
                    primary.append(s)
                elif tier == 1:
                    sec_hi.append(s)
                else:
                    sec_lo.append(s)

    # Additive pre-unquote `file://userinfo@host/` stripping covering encoded scheme/slashes
    # (`file:%2f%2f`, `file%3a//`, `f\u0069le://`, `file:\/\/`), percent/Unicode-escaped userinfo,
    # and octal-escaped roots after userinfo, while unstripped `pct_cur` still catches paths
    # hidden inside userinfo with zero cross-token prose FPs.
    if "@" in text and ("%" in text or "\\" in text) and ("f" in text or "F" in text):
        fu_seeds = [text]
        if "\\" in text and _HAS_CHAR_ONLY_ESC_RE.search(text) is not None:
            esc_only = _CHAR_ONLY_ESC_RE.sub(_decode_esc_match, text)
            if esc_only != text:
                fu_seeds.append(esc_only)
        for fu_src in fu_seeds:
            stripped_fu = _FILE_USERINFO_STRIP_RE.sub(r"\1", fu_src)
            if stripped_fu != fu_src:
                fk = _dedup_key(stripped_fu)
                if fk not in checked:
                    checked.add(fk)
                    if _has_home_path_raw(stripped_fu):
                        return True, (), ()
                hit, fu_dec = _decode_fp_branch(stripped_fu, _CHAR_ONLY_ESC_RE, _HAS_CHAR_ONLY_ESC_RE, checked)
                if hit:
                    return True, (), ()
                fu_cur = fu_dec if fu_dec is not None else stripped_fu
                add_cand(fu_cur, tier=2)
                if "\\" in fu_cur and _HAS_OCT_ESC_RE.search(fu_cur) is not None:
                    hit, fu_oct = _decode_fp_branch(fu_cur, _CHAR_OCT_ESC_RE, _HAS_CHAR_OCT_ESC_RE, checked)
                    if hit:
                        return True, (), ()
                    add_cand(fu_oct, tier=2)

    # Shared initial RFC 3986 percent-decoding (up to 3 passes) so Path A1/A2/root-safe never
    # redundantly unquote the same string 3 times over.
    pct_cur = text
    if "%" in pct_cur and _PCT_RE.search(pct_cur) is not None:
        for _ in range(3):
            dec = unquote(pct_cur, errors="replace")
            if dec == pct_cur:
                break
            pct_cur = dec
            k = _dedup_key(pct_cur)
            if k not in checked:
                checked.add(k)
                if _has_home_path_raw(pct_cur):
                    return True, (), ()
            if "%" not in pct_cur or _PCT_RE.search(pct_cur) is None:
                break

    # Path A1: non-destructive percent + Unicode/hex/named/`\/`/`\e[` (preserves `\\` UNC & `\alice`).
    hit, d_char_only = _decode_fp_branch(pct_cur, _CHAR_ONLY_ESC_RE, _HAS_CHAR_ONLY_ESC_RE, checked)
    if hit:
        return True, (), ()
    base_a1 = d_char_only if d_char_only is not None else pct_cur
    if base_a1 != text:
        add_cand(base_a1, tier=0)

    # Path A2: streaming root-safe companion on `pct_cur` with `_CHAR_OCT_ESC_RE` (handles
    # 2/4-backslash JSON, mid/end-encoded roots, and hex/Unicode/octal/ESC-prefixed usernames).
    d_rs = None
    if "\\" in pct_cur and _HAS_CHAR_OCT_ESC_RE.search(pct_cur) is not None:
        hit, d_rs = _decode_fp_branch(
            pct_cur, _CHAR_OCT_ESC_RE, _HAS_CHAR_OCT_ESC_RE, checked, sub_fn=_sub_root_safe
        )
        if hit:
            return True, (), ()
        add_cand(d_rs if d_rs is not None else (pct_cur if pct_cur != text else None), tier=0)

    # Additive octal + char escapes (full-coverage loop check so `\134u002f` / `\134e[` converge).
    d_oct = None
    if "\\" in base_a1 and _HAS_OCT_ESC_RE.search(base_a1) is not None:
        hit, d_oct = _decode_fp_branch(base_a1, _CHAR_OCT_ESC_RE, _HAS_CHAR_OCT_ESC_RE, checked)
        if hit:
            return True, (), ()
        add_cand(d_oct, tier=1)

    # Path B: full C/Python control escapes (full-coverage loop check so `foo\n\\057` converges),
    # emitted alongside Path A and NEVER overwriting Path A.
    if "\\" in base_a1 and _HAS_CTRL_ESC_RE.search(base_a1) is not None:
        hit, d_full = _decode_fp_branch(base_a1, _ESC_RE, _HAS_ANY_ESC_RE, checked)
        if hit:
            return True, (), ()
        add_cand(d_full, tier=1)

    # Unified 2-iteration fixed-point whitespace/BEL/BS/ESC-prefix pass (collapsing fanout to <=2
    # Stage-1 candidates: `d_ws_rs` tier 1, `d_ws_oct` tier 2, covering raw, `\u005cn`, and `\134n`).
    ws_rs_seed = None
    for cand in (pct_cur, d_rs, base_a1):
        if cand is not None and "\\" in cand and _WS_ESC_RE.search(cand) is not None:
            ws_rs_seed = cand
            break
    if ws_rs_seed is not None:
        cur_ws = ws_rs_seed
        for _ in range(2):
            if "\\" not in cur_ws or _WS_ESC_RE.search(cur_ws) is None:
                break
            ws = _WS_ESC_RE.sub(" ", cur_ws)
            if ws == cur_ws:
                break
            wk = _dedup_key(ws)
            if wk not in checked:
                checked.add(wk)
                if _has_home_path_raw(ws):
                    return True, (), ()
            hit, d_ws_rs = _decode_fp_branch(
                ws, _CHAR_OCT_ESC_RE, _HAS_CHAR_OCT_ESC_RE, checked, sub_fn=_sub_root_safe
            )
            if hit:
                return True, (), ()
            cur_ws = d_ws_rs if d_ws_rs is not None else ws
        if cur_ws != ws_rs_seed:
            add_cand(cur_ws, tier=1)

    ws_oct_seed = None
    for cand in (pct_cur, base_a1, d_oct):
        if cand is not None and "\\" in cand and _WS_ESC_RE.search(cand) is not None:
            ws_oct_seed = cand
            break
    if ws_oct_seed is not None:
        cur_ws = ws_oct_seed
        for _ in range(2):
            if "\\" not in cur_ws or _WS_ESC_RE.search(cur_ws) is None:
                break
            ws = _WS_ESC_RE.sub(" ", cur_ws)
            if ws == cur_ws:
                break
            wk = _dedup_key(ws)
            if wk not in checked:
                checked.add(wk)
                if _has_home_path_raw(ws):
                    return True, (), ()
            hit, d_ws = _decode_fp_branch(ws, _CHAR_ONLY_ESC_RE, _HAS_CHAR_ONLY_ESC_RE, checked)
            if hit:
                return True, (), ()
            ws_cur = d_ws if d_ws is not None else ws
            if "\\" in ws_cur and _HAS_OCT_ESC_RE.search(ws_cur) is not None:
                hit, d_ws_oct = _decode_fp_branch(ws_cur, _CHAR_OCT_ESC_RE, _HAS_CHAR_OCT_ESC_RE, checked)
                if hit:
                    return True, (), ()
                cur_ws = d_ws_oct if d_ws_oct is not None else ws_cur
            else:
                cur_ws = ws_cur
        if cur_ws != ws_oct_seed:
            add_cand(cur_ws, tier=2)

    # JSON `\\` unescaping + char escapes on `pct_cur` when `\\` encodes invisibles/ANSI for Stage 1.
    if "\\\\" in pct_cur:
        hit, d_char_bs = _decode_fp_branch(pct_cur, _CHAR_ESC_RE, _HAS_CHAR_ESC_RE, checked)
        if hit:
            return True, (), ()
        add_cand(d_char_bs, tier=2)

    return False, primary, sec_hi + sec_lo


def _safe_match_end(text, match):
    return _SAFE_TAIL_RE.match(text, match.end("safe")).end()


def _check_safe_exempt(text, match, ctx):
    """Stage 4: Fail-closed O(1)-amortized standalone-literal check for safe CI/runner roots.
    Returns (is_exempt, mask_end, scan_end), where `mask_end` stops cleanly before any trailing
    drive-letter (`[/.-_@][A-Za-z]`) or `file` token right before `:` so Stage 2/3 still see
    adjacent encoded `C:...` or `file:...` prefixes intact."""
    end = _safe_match_end(text, match)
    if not ctx.line_ok:
        return False, end, end
    root = match.group("safe")
    idx = match.start("safe")
    if end < len(text):
        ch_end = text[end]
        if ch_end == "\\":
            if end + 1 >= len(text) or text[end + 1] not in "nrt":
                return False, end, end
            after = end + 2
            if text[end + 1] == "r" and text[after : after + 2] == "\\n":
                after += 2
            if after < len(text):
                if text[after] not in _SAFE_BS_AFTER:
                    return False, end, end
                if text[after] in ('"', "'") and after + 1 < len(text) and text[after + 1] not in _SAFE_QUOTE_AFTER:
                    return False, end, end
        elif ch_end == ":":
            # Reject adjacent Windows drive / drive-relative user paths or file: URIs.
            if end >= 2 and text[end - 2] in "/.-_@" and _DRIVE_USERS_RE.match(text, end - 1) is not None:
                return False, end, end
            if end >= 4 and text[end - 4 : end].lower() == "file" and _FILE_STOP_RE.match(text, end - 4) is not None:
                return False, end, end
        elif ch_end not in _SAFE_END_DELIM:
            return False, end, end
        elif ch_end in ('"', "'") and end + 1 < len(text) and text[end + 1] not in _SAFE_QUOTE_AFTER:
            return False, end, end
    if idx >= 2 and text[idx - 1] in ('"', "'") and text[idx - 2] not in _SAFE_QUOTE_BEFORE:
        return False, end, end
    subpath = text[match.end("safe") : end]
    if subpath and _TRAVERSAL_SEG_RE.search(subpath) is not None:
        return False, end, end
    if ctx.has_bt:
        # Command substitution is forbidden for hosted CI/runner roots; only allow plain
        # Markdown inline-code spans wrapping the repo's documented macOS runner account.
        if root != _MACOS_RUNNER or not ctx.md_safe or not ctx.in_md_span(idx, end):
            return False, end, end
    # Preserve adjacent drive-letter (`[/.-_@][A-Za-z]`) or `file` prefix before `:` so
    # `_mask_spans()` never erases encoded `C:%55sers`, `C:\u0055sers`, or `file:%2f%2f`.
    mask_end = end
    if end < len(text) and text[end] == ":":
        if (
            end >= idx + 2
            and text[end - 1].isascii()
            and text[end - 1].isalpha()
            and text[end - 2] in "/.-_@"
        ):
            mask_end = end - 2
        elif end >= idx + 4 and text[end - 4 : end].lower() == "file":
            mask_end = end - 5 if (end >= idx + 5 and text[end - 5] in "/.-_@") else end - 4
    return True, mask_end, end


def _has_home_path_raw(text):
    """Strict O(N) raw matcher with allow_exempt=False (used on all decoded/stripped/masked strings)."""
    if not _RAW_HINT.search(text):
        return False
    pos, n = 0, len(text)
    endpos = n
    if n > 2048 and "~" not in text and "://" not in text:
        low = text.lower()
        if len(low) == n:
            last_hint = max(low.rfind("users"), low.rfind("home"))
            if last_hint >= 0 and last_hint + 8 < n:
                k = last_hint + (5 if low[last_hint] == "u" else 4)
                if text[k] in "sS$":
                    k += 1
                if text[k] not in "/\\":
                    endpos = last_hint + 8
    while pos < endpos and (match := PATH_START.search(text, pos, endpos)) is not None:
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
        ok, mask_end, scan_end = _check_safe_exempt(text, match, ctx)
        if not ok:
            return True, ()
        spans.append((match.start("safe"), mask_end))
        pos = max(scan_end, pos + 1)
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

    # Globally deduplicated, zero-starvation split-budget BFS closure alternating Stage 1 (S)
    # and Stage 2 (D) up to depth 5 (all checks run with allow_exempt=False):
    # - Phase 1 (primary spine, `max_prim_ops = 24`): drains all primary chains (`"full"` / Path A1 /
    #   streaming root-safe) through depths 0..4 without spending primary ops on secondary branches.
    # - Phase 2 (secondary fair round-robin BFS, `max_sec_ops = 28`): drains depths 1..4 alternating
    #   1-for-1 between D-bound (`S`-emitted) and S-bound (`D`-emitted) queues, running every
    #   depth-1 secondary's primary continuation before lower-priority secondary-of-secondary queues.
    checked = {_dedup_key(base)}
    stripped_done = set()
    decoded_done = set()

    def apply_strip(s, depth):
        k = _dedup_key(s)
        if k in stripped_done or _STRIP_ANY.search(s) is None:
            return False, False, (), ()
        stripped_done.add(k)
        prim, sec, variants = _strip_compact(
            s, include_btext_canon=(depth < 3), all_modes_canon=(depth < 2)
        )
        for v in variants:
            vk = _dedup_key(v)
            if vk not in checked:
                checked.add(vk)
                if _has_home_path_raw(v):
                    return True, True, (), ()
        return True, False, prim, sec

    def apply_decode(s):
        k = _dedup_key(s)
        if k in decoded_done or ("%" not in s and "\\" not in s):
            return False, False, (), ()
        decoded_done.add(k)
        hit, prim, sec = _decode_stage2_fp(s, checked)
        return True, hit, prim, sec

    cont_d = [deque() for _ in range(5)]
    cont_s = [deque() for _ in range(5)]
    p_sec_d = [deque() for _ in range(5)]
    p_sec_s = [deque() for _ in range(5)]
    sec2_d = [deque() for _ in range(5)]
    sec2_s = [deque() for _ in range(5)]

    # Phase 1: Primary spine (dedicated budget = 24 ops; complete 5-level tree <= 23 ops).
    prim_ops, max_prim_ops = 0, 24
    primary_q = deque([(0, "D", base), (0, "S", base)])
    while prim_ops < max_prim_ops and primary_q:
        depth, op, cur = primary_q.popleft()
        if op == "D":
            ran, hit, prim, sec = apply_decode(cur)
            next_op = "S"
        else:
            ran, hit, prim, sec = apply_strip(cur, depth)
            next_op = "D"
        if not ran:
            continue
        prim_ops += 1
        if hit:
            return True
        next_depth = depth + 1
        if next_depth < 5:
            for nxt in prim:
                primary_q.append((next_depth, next_op, nxt))
            target_sec = p_sec_d[next_depth] if next_op == "D" else p_sec_s[next_depth]
            for nxt in sec:
                target_sec.append(nxt)

    # Phase 2: Secondary fair level-order round-robin BFS (dedicated budget = 34 ops).
    # At each depth: drain depth-1 secondary continuations (`cont`) BEFORE Phase-1 depth-2+
    # decoys (`p_sec`) BEFORE secondary-of-secondary (`sec2`), alternating 1-for-1 between D and S.
    sec_ops, max_sec_ops = 0, 34

    def drain_pair(qd, qs, depth, *, is_sec2=False):
        nonlocal sec_ops
        turn = 0
        while sec_ops < max_sec_ops and (qd or qs):
            if (turn == 0 and qd) or not qs:
                op, cur = "D", qd.popleft()
                turn = 1
            else:
                op, cur = "S", qs.popleft()
                turn = 0
            if op == "D":
                ran, hit, prim, sec = apply_decode(cur)
                next_op = "S"
            else:
                ran, hit, prim, sec = apply_strip(cur, depth)
                next_op = "D"
            if not ran:
                continue
            sec_ops += 1
            if hit:
                return True
            next_depth = depth + 1
            if next_depth < 5:
                if not is_sec2:
                    target_c = cont_d[next_depth] if next_op == "D" else cont_s[next_depth]
                    for nxt in prim:
                        target_c.append(nxt)
                    if depth < 2:
                        target_s2 = sec2_d[next_depth] if next_op == "D" else sec2_s[next_depth]
                        for nxt in sec:
                            target_s2.append(nxt)
                else:
                    target_p2 = sec2_d[next_depth] if next_op == "D" else sec2_s[next_depth]
                    for nxt in prim:
                        target_p2.append(nxt)
        return False

    for depth in range(1, 5):
        if sec_ops >= max_sec_ops:
            break
        if drain_pair(cont_d[depth], cont_s[depth], depth):
            return True
        if drain_pair(p_sec_d[depth], p_sec_s[depth], depth):
            return True
        if drain_pair(sec2_d[depth], sec2_s[depth], depth, is_sec2=True):
            return True
    return False


def _mask_ci_workspace(text):
    """Stage 5 helper: Single-pass O(N) masking of clean standalone CI workspace prefixes in
    diagnostic output (`shown()` only) to `[ci-workspace]/`, using `ci_workspace/` in the
    post-mask check text so nested repo directories stay readable while spoofed literal prefixes
    still redact. Returns `(None, None)` to fail closed."""
    if _CI_WORK_PREFIX not in text:
        return text, text
    if _STRIP_ANY.search(text.rstrip("\r")) is not None or "\\" in text or _PCT_RE.search(text) is not None:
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
        ok, _mask_end, end = _check_safe_exempt(text, match, ctx)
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
        if has_home_path(path) or KEYS.search(path):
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
