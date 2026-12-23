#!/usr/bin/env python3
"""road/scan.py: O(N) scan for key shapes (#767), home paths (#762), safe printing (#959).

Symlinks are never followed, control chars fail closed, caller `his` (WALL-FOUNDER) is
never touched, stdlib only, Python 3.12+.
Threat-model note (Founder Ruling F1, #1277; tracking issue #3876): 3+ encoding layers
or >=3 simultaneous VT500 string-control families + nested C1 CSI restarts are tracked
as OPEN per 3_Engineering.md §4.
"""
import functools
import os
import re
import stat
import unicodedata
from urllib.parse import unquote

# ---------------------------------------------------------------------------
# Credential key patterns (#767)
# ---------------------------------------------------------------------------

_KEY_EXACT = (
    r"sk-(?:proj|svcacct|service|admin)-"
    r"(?:[A-Za-z0-9_-]{74}|[A-Za-z0-9_-]{58})T3BlbkFJ(?:[A-Za-z0-9_-]{74}|[A-Za-z0-9_-]{58})"
    r"|sk-ant-(?:api03|admin01)-[A-Za-z0-9_-]{93}AA"
)
KEYS = re.compile(
    rf"AKIA[0-9A-Z]{{16}}"
    rf"|-----BEGIN [A-Z ]*PRIVATE KEY-----"
    rf"|gh[pousr]_[A-Za-z0-9]{{30,}}"
    rf"|xox[abpr]-[A-Za-z0-9-]{{10,}}"
    rf"|sk-[A-Za-z0-9]{{32,}}"
    rf"|AIza[0-9A-Za-z_-]{{35}}"
    rf"|(?:{_KEY_EXACT})(?![A-Za-z0-9_-])"
    rf"|sk-ant-oat01-[A-Za-z0-9_-]{{67,}}"
)
_KEY_TAIL = re.compile(rf"(?:{_KEY_EXACT})\Z")
_SK_PFX = re.compile(r"sk-(?:proj|svcacct|service|admin|ant)-")

# ---------------------------------------------------------------------------
# Character, escape, and ANSI / VT500 patterns
# ---------------------------------------------------------------------------

CONTROL = re.compile(r"[\x00-\x1f\x7f]")
_HOME_HINT = re.compile(r"(?i:users|home)[\\/]+[\w.-]")
_N_BAD = re.compile(r"[^A-Za-z0-9 -]")
_NEED_STRIP = re.compile(r"[^\x0a\x20-\x7e]")
_HOMO_RE = re.compile(r"[\u2044\u2215\u29f8\u2216\u29f9]")
_CSI_SP = re.compile(r"(?:\x1b\[|\x9b)[\x21-\x3f]*+ ")
_VOL_HINT = re.compile(
    r"(?i:volumes)[\\/]+[^/\\\r\n\"'`<> ]*+ [^/\\\r\n\"'`<>]*+"
    r"[\\/]+(?:(?i:users)[\\/]+(?!libration-ci(?![\w.-]))\.*+[\w-]"
    r"|(?i:home)[\\/]+(?:(?<=/)|(?![nrt](?![\w.-])))\.*+[\w-])"
)
_HOMOGLYPHS = str.maketrans({
    "\u2044": "/",
    "\u2215": "/",
    "\u29f8": "/",
    "\u2216": "\\",
    "\u29f9": "\\",
})

_HE_B = (
    r"(?:x[0-9A-Fa-f]{2}|u[0-9A-Fa-f]{4}|u\{[0-9A-Fa-f]{1,6}\}"
    r"|U[0-9A-Fa-f]{8}|N\{[^{}\r\n]{1,88}\})"
)
_PCT = r"%(?:25){0,2}"
_AT_P = (
    rf"(?:{_PCT}|(?<!\\)\\++(?:x25|u0025|u\{{0*25\}}|U00000025|N\{{(?i:percent sign)\}}))"
    rf"(?:4|{_PCT}34|(?<!\\)\\++(?:x34|u0034|u\{{0*34\}}|U00000034|N\{{(?i:digit four)\}}))"
    rf"(?:0|{_PCT}30|(?<!\\)\\++(?:x30|u0030|u\{{0*30\}}|U00000030|N\{{(?i:digit zero)\}}))"
)
_AT_T = (
    rf"(?:@|(?<!\\)\\++(?:x40|u0040|u\{{0*40\}}|U00000040|N\{{(?i:commercial at)\}})|{_AT_P})"
)
_FILE_ENC_SLASH = (
    rf"(?:\\/|{_PCT}(?:2[fF]|5[cC])"
    r"|(?<!\\)\\++(?:x2[fF]|u002[fF]|u\{0*2[fF]\}|U0000002[fF]|N\{(?i:solidus)\}"
    r"|x5[cC]|u005[cC]|u\{0*5[cC]\}|U0000005[cC]|N\{(?i:reverse solidus)\}))"
)
_FILE_SCHEME_SLASH = (
    rf"(?:/{{2,}}+"
    rf"|(?:{_FILE_ENC_SLASH}|/){{2,}}+"
    r"|[/\\]{2})"
)
_FILE_USERINFO = re.compile(
    rf"((?i:file:){_FILE_SCHEME_SLASH})"
    rf"(?:(?:[^/\r\n\"'`<>\\\s@%]|(?!{_AT_P})%|(?!{_AT_T})(?<!\\)\\++{_HE_B})*+{_AT_T})++"
)
_HEX_ESC = re.compile(
    r"\\(?:x([0-9A-Fa-f]{2})|u([0-9A-Fa-f]{4})|u\{([0-9A-Fa-f]{1,6})\}"
    r"|U([0-9A-Fa-f]{8})|N\{([^{}\r\n]{1,88})\})"
)
_HEX_12 = re.compile(
    r"(?<!\\)\\++(?:x([0-9A-Fa-f]{2})|u([0-9A-Fa-f]{4})|u\{([0-9A-Fa-f]{1,6})\}"
    r"|U([0-9A-Fa-f]{8})|N\{([^{}\r\n]{1,88})\})"
)
_BOUNDARY_ESC = re.compile(r"\\[nrtfv](?=(?:[/\\]|(?i:file:)|[A-Za-z][:|]))")
_TOKEN_TAIL = re.compile(r"[^\s\"'`<>,;|()\[\]{}]*+")
_BS_RUN = re.compile(r"\\{2,}")
_PCT_HEX = re.compile(r"%[0-9A-Fa-f]{2}")
_PCT_RUN = re.compile(r"(?:%[0-9A-Fa-f]{2})++")

_ESC_STR = {"P", "X", "^", "_"}
_C1_MAP = {"\x90": "P", "\x98": "X", "\x9d": "]", "\x9e": "^", "\x9f": "_"}
_WS_CTRL = "\t\r\x0b\x0c\x85"
_HEX = frozenset("0123456789abcdefABCDEF")
_STR_KINDS = (("]", "\x9d"), ("P", "\x90"), ("X", "\x98"), ("^", "\x9e"), ("_", "\x9f"))
_STR_INTRO = ("\x1b]", "\x1bP", "\x1bX", "\x1b^", "\x1b_", "\x90", "\x98", "\x9d", "\x9e", "\x9f")
_SI_RE = re.compile(r"\x1b[\]PX^_]|[\x90\x98\x9d-\x9f]")
_CSI_OPEN = re.compile(r"(?:\x1b\[|\x9b)[\x20-\x3f]*+(?![\x40-\x7e])|\x9b[\x40-\x7e]")
_CSI_NEST = re.compile(r"(?:\x1b\[|\x9b)[\x20-\x3f]*+(?:[\x00-\x1f\x7f-\x9f]|[^\x00-\x7f])")
_OSC_HDR = re.compile(r"[0-9;]++")
_OSC_END = re.compile(r"[\x07\x9c\x18\x1a]|\x1b\\")
_STR_END = re.compile(r"[\x9c\x18\x1a]|\x1b\\")
_DCS_HDR = re.compile(r"[\x30-\x3f]*+[\x20-\x2f]*+[\x40-\x5b\x5d-\x7e]")
_OSC_AB = re.compile(r"[\x07\x9c\x18\x1a]|\x1b\\|(?=\x1b(?!\\)|[\x80-\x9f])")
_STR_AB = re.compile(r"[\x9c\x18\x1a]|\x1b\\|(?=\x1b(?!\\)|[\x80-\x9f])")

# ---------------------------------------------------------------------------
# Home-directory path patterns (#762)
# ---------------------------------------------------------------------------

_S = r"[\\/]"
_ACCT = r"\.*+[\w-]"
_U_ACCT = r"(?!libration-ci(?![\w.-]))\.*+[\w-]"
_H_ACCT = r"(?![nrt](?![\w.-]))\.*+[\w-]"
_FH = (
    rf"(?:file:(?:{_S}{{2}}(?:(?:[a-z0-9._-]++|\[[0-9a-f:.]++\])(?::[0-9]++)?)?)?)"
)
_FHOST_SEG = frozenset((
    "users", "home", "private", "var", "mnt", "cygdrive", "system",
    "volumes", "wsl.localhost", "wsl$", "?", ".", "??", "globalroot",
    "unc", "device",
))
_WSL_BAD = frozenset((
    "private", "var", "mnt", "cygdrive", "system", "volumes",
    "device", "unc", "globalroot", "??", ".", "?",
))

_CONT_DONE = re.compile(
    rf"(?i:\A(?:"
    rf"(?:{_FH}{_S}{{0,2}})?(?:{_S}{{1,2}}[?.]{_S}++)?[a-z][:|](?:\.?+{_S}*+)?users{_S}*+"
    rf"|{_FH}?{_S}++(?:(?:private|var|mnt{_S}++[a-z]|cygdrive{_S}++[a-z]"
    rf"|system{_S}++volumes{_S}++data|volumes{_S}++[^/\s\\]++){_S}++)?(?:users|home){_S}*+"
    rf"|(?:file:)?{_S}{{2,4}}(?:(?:(?:\?\?|[?.]){_S}++)?(?:globalroot{_S}++(?:\?\?{_S}++)?)?"
    rf"(?:unc|device){_S}++[^/\s\\]++{_S}++users"
    rf"|wsl(?:\.localhost|\$){_S}++[^/\s\\]++{_S}++home"
    rf"|[^/\s\\]++{_S}++(?:users|home)){_S}*+"
    rf"|{_FH}?{_S}{{1,2}}(?:(?:\?\?|[?.]){_S}++)?(?:globalroot{_S}++(?:\?\?{_S}++)?)?"
    rf"(?:unc|device){_S}++[^/\s\\]++{_S}++users{_S}*+"
    rf"|file:{_S}{{0,4}}"
    rf")\Z)"
)
_CONT_PART = re.compile(
    rf"(?i:\A(?:"
    rf"(?P<drv>(?:{_FH}{_S}{{0,2}})?(?:{_S}{{1,2}}[?.]{_S}++)?[a-z][:|](?:\.?+{_S}*+)?)"
    rf"|(?P<uh>{_FH}?{_S}++(?:private|var|mnt{_S}++[a-z]|cygdrive{_S}++[a-z]"
    rf"|system{_S}++volumes{_S}++data|volumes{_S}++[^/\s\\]++){_S}*+)"
    rf"|(?P<mnt>{_FH}?{_S}++(?:mnt|cygdrive){_S}*+)"
    rf"|(?P<sys>{_FH}?{_S}++system{_S}*+)"
    rf"|(?P<sv>{_FH}?{_S}++system{_S}++volumes{_S}*+)"
    rf"|(?P<vol>{_FH}?{_S}++volumes{_S}*+)"
    rf"|(?P<wsl>{_FH}?{_S}{{2,4}}wsl(?:\.localhost|\$){_S}*+)"
    rf"|(?P<wsld>{_FH}?{_S}{{2,4}}wsl(?:\.localhost|\$){_S}++[^/\s\\]++{_S}*+)"
    rf"|(?P<fhost>file:{_S}{{2}}(?:[a-z0-9._-]++|\[[0-9a-f:.]++\])(?::[0-9]++)?{_S}*+)"
    rf"|(?P<ntq>{_FH}?{_S}{{1,4}}(?:\?\?|[?.]){_S}*+)"
    rf"|(?P<ntg>{_FH}?{_S}{{1,4}}(?:(?:\?\?|[?.]){_S}++)?globalroot{_S}*+)"
    rf"|(?P<ntd>{_FH}?{_S}{{1,4}}(?:(?:\?\?|[?.]){_S}++)?"
    rf"(?:globalroot{_S}++(?:\?\?{_S}++)?)?(?:unc|device){_S}*+)"
    rf"|(?P<nts>{_FH}?{_S}{{1,4}}(?:(?:\?\?|[?.]){_S}++)?"
    rf"(?:globalroot{_S}++(?:\?\?{_S}++)?)?(?:unc|device){_S}++[^/\s\\]++{_S}*+)"
    rf"|(?P<unc>(?:file:)?{_S}{{2,4}}[^/\s\\]++{_S}*+)"
    rf")\Z)"
)
_VOL_CONT_DONE = re.compile(
    rf"(?i:(?:\A|\s){_FH}?{_S}++volumes{_S}++[^/\\\r\n\"'`<>]++{_S}++(users|home){_S}*+\Z)"
)
_VOL_CONT_PART = re.compile(
    rf"(?i:(?:\A|\s){_FH}?{_S}++volumes{_S}++[^/\\\r\n\"'`<>]++{_S}*+\Z)"
)

_WIN_USERS = rf"(?i:Users){_S}++{_ACCT}"
_POSIX_HOME = rf"(?:Users/++{_U_ACCT}|Users\\++{_U_ACCT}|home/++{_ACCT}|home\\++{_H_ACCT})"
_URL_HARD_HEX_BODY = (
    r"(?i:u00(?:0[9ad]|2[027]|3[ce])"
    r"|x(?:0[9ad]|2[027]|3[ce])"
    r"|u\{0*(?:[9ad]|2[027]|3[ce])\}"
    r"|U000000(?:0[9ad]|2[027]|3[ce]))"
)
_URL_HARD_HEX_ESC_PFX = rf"(?<!\\)\\++{_URL_HARD_HEX_BODY}"
_URL_PREFIX = (
    r"(?:(?:\x1b\[|\x9b)[\x20-\x3f]*+[\x40-\x7e]"
    r"|(?:\x1b\\|\x9c|\x07)"
    rf"|{_URL_HARD_HEX_ESC_PFX}"
    r"|(?<!\\)\\++[nrtfv\"']"
    r"|(?<![A-Za-z/])(?=(?i:(?:https?|ftp)://))"
    r"|(?<![/\\\w.]))"
)
_URL_SKIP = (
    rf"{_URL_PREFIX}(?!(?i:file)://)"
    rf"[A-Za-z][A-Za-z0-9+.-]++(?<!(?i:[^A-Za-z0-9]file))://"
    rf"[^\x00-\x1f\x7f\x9c\s\"'`<>\\,;|()\[\]{{}}]++"
)
_URL_BOUNDARY_CHARS = frozenset("nrtfv\"',)]}; \t`<>|")
_URL_CONT_HEX = r"(?:2[356bfde]|3[abdf]|40)"
_URL_CONT_ESC = re.compile(
    rf"(?i:(?:u00|x|U000000){_URL_CONT_HEX}|u\{{0*{_URL_CONT_HEX}\}})"
)
_URL_HARD_HEX_ESC = re.compile(_URL_HARD_HEX_BODY)
_SCHEME_BODY = r"(?i:(?!file://)[A-Za-z][A-Za-z0-9+.-]++(?<!(?i:[^A-Za-z0-9]file))://)"
_SCHEME_AT = re.compile(_SCHEME_BODY)
_URL_ESC_PFX = rf"(?:{_URL_HARD_HEX_ESC_PFX}|(?<!\\)\\++[nrtfv\"'])"
_URL_DIFF_PFX_AT = re.compile(
    r"(?:[-+]|\d+\.|(?P<ansi>(?:\x1b\[|\x9b)[\x20-\x3f]*+[\x40-\x7e]))++"
)
_NEXT_SCHEME = re.compile(
    rf"(?:(?P<esc>{_URL_ESC_PFX})(?:[-+]|\d+\.|(?P<ansi>(?:\x1b\[|\x9b)[\x20-\x3f]*+[\x40-\x7e]))*"
    rf"|(?<![A-Za-z0-9+.-]))(?P<sc>{_SCHEME_BODY})"
)
_MNT_HOME = (
    rf"(?:(?:(?i:private|System/++Volumes/++Data|var|Volumes/++[^/\r\n\"'`<>\\]++))/++{_POSIX_HOME}"
    rf"|(?i:mnt|cygdrive)/++[A-Za-z]{_S}++(?:{_POSIX_HOME}|{_WIN_USERS}))"
)
_NT_BODY = (
    rf"(?:(?:\?\?|[?.]){_S}++)?(?:(?i:GLOBALROOT){_S}++(?:\?\?{_S}++)?)?"
    rf"(?:(?i:UNC)|(?i:Device)){_S}++[^/\s\"'`<>\\]++{_S}++{_WIN_USERS}"
)
_WSL_BODY = rf"(?i:wsl(?:\.localhost|\$)){_S}++[^/\s\"'`<>\\]++{_S}++(?i:home)(?:/++{_ACCT}|\\++{_H_ACCT})"
_UNC_BODY = rf"[^/\s\"'`<>\\]++{_S}++(?:(?i:Users){_S}++{_U_ACCT}|(?i:home)(?:/++{_ACCT}|\\++{_H_ACCT}))"
_WIN_DRIVE = rf"(?:{_S}{{2}}[?.]{_S}++)?[A-Za-z][:|](?:{_S}++|\.{_S}++)?{_WIN_USERS}"
_MIXED_HOME = re.compile(
    rf"(?<![/\\]){_S}++(?:{_MNT_HOME}|{_POSIX_HOME})"
    rf"|(?<![/\\]){_S}{{2}}(?:{_NT_BODY}|{_WSL_BODY}|{_UNC_BODY})"
    rf"|{_S}{_WIN_DRIVE}"
)
_FILE_TAIL = rf"(?:{_MNT_HOME}|{_POSIX_HOME}|(?:(?:\?\?|[?.]){_S}++)?{_WIN_DRIVE}|{_NT_BODY}|{_WSL_BODY})"
_FILE_URI = (
    rf"(?i:file:)(?:{_S}{{3,}}+(?:{_FILE_TAIL}|{_UNC_BODY})"
    rf"|{_S}{{2}}(?!{_S})(?:(?:(?:[A-Za-z0-9._-]++|\[[0-9A-Fa-f:.]++\])(?::[0-9]++)?{_S}++)?{_FILE_TAIL}|{_UNC_BODY})"
    rf"|{_S}(?!{_S}){_FILE_TAIL}|{_WIN_DRIVE})"
)
_PATH_SLASH_FAST = re.compile(
    r"(?<![\w./\\~])/(?:/|[.?]|Users/|home/|(?i:private|system|var|volumes|mnt|cygdrive|globalroot|unc|device))"
)
PATH_START = re.compile(
    rf"(?P<url>{_URL_SKIP})"
    rf"|(?P<home>(?<!\w){_FILE_URI}"
    rf"|(?<![\w.~-]){_WIN_DRIVE}"
    rf"|(?<![\w./\\~])(?:/++(?:{_MNT_HOME}|{_POSIX_HOME})|{_S}{{1,2}}{_NT_BODY}|{_S}{{2}}(?:{_WSL_BODY}|{_UNC_BODY}))"
    rf"|{_S}(?:Users/++{_U_ACCT}|home/++{_ACCT})[^\s/\"'`<>\\]*+\\"
    rf"|\\(?:(?i:Users)\\++{_U_ACCT}|(?i:home)\\++{_H_ACCT}))"
)


# ---------------------------------------------------------------------------
# Unicode, escape decoding, and key-tail compaction helpers
# ---------------------------------------------------------------------------

_FAST_INVIS = frozenset("\u200b\u200c\u200d\u200e\u200f\ufeff\u00ad\u2060\u2061\u2062\u2063\u2064")
_CSI_SIMPLE = re.compile(r"[\x20-\x3f]*[\x40-\x7e]")
_CSI_PARAM = re.compile(r"[\x20-\x3f]+")
_OSC_BEL_FAST = re.compile(r"(?:\x1b\][^\x07\x1b\x18\x1a\x80-\x9f]*\x07)+")


def _is_invis(c, o):
    if c in _FAST_INVIS:
        return True
    return (
        o < 0x20
        or o == 0x7F
        or 0x80 <= o <= 0x9F
        or (
            o >= 0xAD
            and (
                unicodedata.category(c) == "Cf"
                or 0xFE00 <= o <= 0xFE0F
                or 0xE0100 <= o <= 0xE01EF
                or 0x180B <= o <= 0x180F
            )
        )
    )


def _clean(text):
    if text.isascii():
        return text
    t = unicodedata.normalize("NFKC", text)
    return t.translate(_HOMOGLYPHS) if _HOMO_RE.search(t) else t


def _fu(s):
    if "@" in s or (":" in s and ("%" in s or "\\" in s) and "file:" in s.lower()):
        return _FILE_USERINFO.sub(r"\1", s)
    return s


def _norm(s):
    return _fu(_clean(s))


def _decode_hex(m):
    hx = m.group(1) or m.group(2) or m.group(3) or m.group(4)
    if hx is not None:
        cp = int(hx, 16)
        return chr(cp) if (0 <= cp <= 0x10FFFF and not (0xD800 <= cp <= 0xDFFF)) else m.group(0)
    try:
        return unicodedata.lookup(m.group(5))
    except KeyError:
        return m.group(0)


def _unquote_fast(s):
    if s.isascii():
        return unquote(s)
    return _PCT_RUN.sub(lambda m: unquote(m.group(0)), s)


@functools.lru_cache(maxsize=256)
def _dec_short(s, r, flat, bs):
    for _ in range(r):
        t = _unquote_fast(s) if ("%" in s and _PCT_HEX.search(s)) else s
        if bs and "\\\\" in t:
            t = _BS_RUN.sub(r"\\", t) if flat else t.replace("\\\\", "\\")
        nxt = _HEX_ESC.sub(_decode_hex, t) if "\\" in t else t
        if nxt == s:
            break
        s = nxt
    return s


def _dec(s, r=2, flat=False, bs=True):
    if len(s) == 3 and s[0] == "%" and s[1] in _HEX and s[2] in _HEX:
        b = int(s[1:], 16)
        if b < 0x80:
            return chr(b)
    if len(s) <= 64:
        return _dec_short(s, r, flat, bs)
    for _ in range(r):
        t = _unquote_fast(s) if ("%" in s and _PCT_HEX.search(s)) else s
        if bs and "\\\\" in t:
            t = _BS_RUN.sub(r"\\", t) if flat else t.replace("\\\\", "\\")
        nxt = _HEX_ESC.sub(_decode_hex, t) if "\\" in t else t
        if nxt == s:
            break
        s = nxt
    return s


def _esc_open(s):
    if _CSI_OPEN.search(s):
        return True
    for x in _STR_INTRO:
        q = s.rfind(x)
        if q != -1 and not (_OSC_END if x in ("\x1b]", "\x9d") else _STR_END).search(s, q + len(x)):
            return True
    p = s.rfind("\x1b")
    if p == -1:
        return False
    return (
        p == len(s) - 1
        or (
            s[p + 1] in "()*+-./%$#"
            and (
                p == len(s) - 2
                or (s[p + 1] in "$%" and p == len(s) - 3 and s[p + 2] in "()*+/")
            )
        )
    )


def _pct_cut(ch):
    k = len(ch)
    for _ in range(4):
        q = ch.rfind("%", max(0, k - 9), k)
        if q == -1:
            break
        k = q
        if ch[q + 1:q + 2] not in "289abAB":
            break
    return k if k < len(ch) else max(0, len(ch) - 24)


def _tail_pending(d):
    if not d:
        return False
    if d[-1] in "%\\\ufffd" or (d[-2:-1] == "%" and d[-1] in _HEX):
        return True
    p = d.rfind("\\", max(0, len(d) - 91))
    if p == -1:
        return False
    t = d[p + 1:]
    if not t:
        return True
    if t[0] == "x":
        return len(t) < 3
    if t[0] == "u":
        return len(t) < 5 or (t[:2] == "u{" and "}" not in t and len(t) < 9)
    if t[0] == "U":
        return len(t) < 9
    if t[0] == "N":
        return len(t) == 1 or (t[:2] == "N{" and "}" not in t and not _N_BAD.search(t[2:]))
    return False


def _key_chars_possible(cs):
    if len(cs) < 108 or "s" not in cs or "-" not in cs:
        return False
    has_ant = "a" in cs and "n" in cs and "t" in cs and cs.count("A") >= 2
    has_oai = (
        "T" in cs and "3" in cs and "B" in cs and "l" in cs
        and "b" in cs and "k" in cs and "F" in cs and "J" in cs
        and cs.rfind("J") - cs.find("s") >= 73
    )
    return has_ant or has_oai


_SK_PREFIXES = ("sk-proj-", "sk-svcacct-", "sk-service-", "sk-admin-", "sk-ant-")
_KEY_SENTINEL = "\ufffc"
# Preserve ANSI/VT500 openers (\x1b], \x1b_, \x1bP, \x1b^, \x1bX, C1), ST (\x1b\\), ESC+char,
# and C0/C1 control runs intact so collapsing string bodies never corrupts escape framing.
_CTRL_RUN_RE = re.compile(
    r"(?:\x1b[\]PX^_\[\\]|[\x00-\x1f\x7f-\x9f])+"
)


def _partial_sk_tail(s):
    if not s:
        return ""
    limit = min(len(s), 10)
    for k in range(limit, 0, -1):
        suf = s[-k:]
        if suf[0] == "s" and any(p.startswith(suf) for p in _SK_PREFIXES):
            return suf
    return ""


def _collapse_segment_runs(seg):
    # Collapse >=171-char plain runs (exceeding max exact key length 167) and extend any
    # existing canonical sentinel, while preserving every _SK_PFX anchor and trailing partial prefix.
    if len(seg) < 171 and _KEY_SENTINEL not in seg:
        return seg
    parts = []
    pos = 0
    for m in _SK_PFX.finditer(seg):
        gap = seg[pos:m.start()]
        if len(gap) >= 171 or _KEY_SENTINEL in gap:
            if _KEY_SENTINEL in gap:
                parts.append(gap[:gap.find(_KEY_SENTINEL)] + _KEY_SENTINEL)
            else:
                parts.append(_KEY_SENTINEL)
        else:
            parts.append(gap)
        parts.append(m.group(0))
        pos = m.end()
    tail = seg[pos:]
    if len(tail) >= 171 or _KEY_SENTINEL in tail:
        suf = _partial_sk_tail(tail)
        if _KEY_SENTINEL in tail:
            parts.append(tail[:tail.find(_KEY_SENTINEL)] + _KEY_SENTINEL + suf)
        else:
            parts.append(_KEY_SENTINEL + suf)
    else:
        parts.append(tail)
    return "".join(parts)


_CSI_LONG_PARAM = re.compile(r"[\x20-\x3f]{16,}")
_SIMPLE_CLOSED_OSC_ANY = re.compile(r"(?:\x1b\]|\x9d)([^\x07\x1b\x18\x1a\x80-\x9f]*)(?:\x07|\x1b\\|\x9c)")
_SIMPLE_CLOSED_OSC_ENC_ANY = re.compile(r"%1[bB]\]([^\x07\x1b\x18\x1a\x80-\x9f%\\]*)%07")
_SIMPLE_CLOSED_ST_ALL = re.compile(r"(?:\x1b([PX^_])|([\x90\x98\x9e\x9f]))([^\x1b\x18\x1a\x80-\x9f]*)(?:\x1b\\|\x9c)")
_SIMPLE_CLOSED_ST_ENC_ALL = re.compile(r"%1[bB]([PX^_])([^\x1b\x18\x1a\x80-\x9f%\\]*)%1[bB]\\")
_FAST_INVIS_RE = re.compile(r"[\u200b\u200c\u200d\u200e\u200f\ufeff\u00ad\u2060-\u2064]+")
_KEY_EXACT_ANY = re.compile(_KEY_EXACT)
_C1_REV = {"\x90": "P", "\x98": "X", "\x9e": "^", "\x9f": "_"}


def _strip_safe_closed_osc(m):
    b = m.group(1)
    return m.group(0) if ("sk" in b or b.endswith("s")) else ""


def _sub_closed_osc_keep_body(m):
    return "]" + m.group(1)


def _sub_closed_st_keep_body(m):
    k = m.group(1) or _C1_REV[m.group(2)]
    return k + m.group(3)


def _sub_closed_st_enc_keep_body(m):
    return m.group(1) + m.group(2)
_SIMPLE_CLOSED_OSC_RUN = re.compile(r"(?:\x1b\][^\x07\x1b\x18\x1a\x80-\x9f]*\x07){2,}")
_CLOSED_OSC_SGR = re.compile(
    r"(\x1b\]|\x9d)((?:[^\x07\x1b\x18\x1a\x80-\x9f]|\x1b\[[0-9;]*m)*?)(\x07|\x1b\\|\x9c)"
)
_SGR_SEQ = re.compile(r"\x1b\[[0-9;]*m")
_SIMPLE_CLOSED_ST_RUNS = tuple(
    re.compile(rf"(?:\x1b{re.escape(k)}[^\x1b\x18\x1a\x80-\x9f]*\x1b\\){{2,}}") for k in ("P", "X", "^", "_")
)
_SIMPLE_CLOSED_ST_ANY = tuple(
    re.compile(rf"\x1b{re.escape(k)}[^\x1b\x18\x1a\x80-\x9f]*\x1b\\") for k in ("P", "X", "^", "_")
)
_HDR_OPEN_TAIL = re.compile(r"(?:\x1b(?:\[[\x20-\x3f]*|[\x20-\x2f]+|[\$%()\-*+./])?|\x9b[\x20-\x3f]*)\Z")


def _compact_closed_osc_sgr(m):
    pre, body, end = m.group(1), m.group(2), m.group(3)
    if "\x1b[" not in body:
        return m.group(0)
    first = _SGR_SEQ.search(body)
    if first is None:
        return m.group(0)
    head = _collapse_segment_runs(body[:first.start()])
    tail = _collapse_segment_runs(_SGR_SEQ.sub("", body[first.end():]))
    return pre + head + first.group(0) + tail + end


def _compact_closed_strs(buf):
    if "\x1b" in buf:
        buf = _SIMPLE_CLOSED_OSC_RUN.sub("\x1b]0;\x07\x1b]0;\x07", buf)
        for k, rx in zip(("P", "X", "^", "_"), _SIMPLE_CLOSED_ST_RUNS):
            if f"\x1b{k}" in buf:
                buf = rx.sub(lambda _, _r=f"\x1b{k}\x1b\\\x1b{k}\x1b\\": _r, buf)
    if "\x1b]" in buf or "\x9d" in buf:
        buf = _SIMPLE_CLOSED_OSC_ANY.sub("\x1b]0;\x07", buf)
    for k, rx in zip(("P", "X", "^", "_"), _SIMPLE_CLOSED_ST_ANY):
        if f"\x1b{k}" in buf:
            buf = rx.sub(lambda _, _r=f"\x1b{k}\x1b\\": _r, buf)
    if "\x1b[" in buf and ("\x1b]" in buf or "\x9d" in buf):
        buf = _CLOSED_OSC_SGR.sub(_compact_closed_osc_sgr, buf)
    return buf


def _header_has_unclosed(h):
    if _HDR_OPEN_TAIL.search(h):
        return True
    if not any(x in h for x in _STR_INTRO):
        return False
    last_osc = max(h.rfind("\x1b]"), h.rfind("\x9d"))
    if last_osc != -1 and not _OSC_END.search(h, last_osc + 2):
        return True
    for k, c in _STR_KINDS[1:]:
        q = max(h.rfind("\x1b" + k), h.rfind(c))
        if q != -1 and not _STR_END.search(h, q + (2 if h[q] == "\x1b" else 1)):
            return True
    return False


def _sk_anchor_live(raw, pos):
    n = len(raw)
    j = pos
    while j < n:
        c = raw[j]
        if c.isalnum() or c in "_-":
            j += 1
            continue
        if c in "%\\":
            return True
        if c == _KEY_SENTINEL:
            return False
        if " " <= c <= "~":
            return bool(_KEY_TAIL.match(raw, pos, j))
        return True
    return True


def _collapse_key_buf(buf):
    if len(buf) < 171 and _KEY_SENTINEL not in buf:
        return buf
    # Split on control runs (ESC, C0/C1, ST/BEL) so closed and unclosed string-control
    # bodies are collapsed independently without swallowing ANSI/VT500 boundaries.
    if not _CTRL_RUN_RE.search(buf):
        return _collapse_segment_runs(buf)
    out = []
    pos = 0
    prev_ctrl = ""
    for m in _CTRL_RUN_RE.finditer(buf):
        seg = buf[pos:m.start()]
        if prev_ctrl.endswith(("\x1b[", "\x9b")) and (mp := _CSI_LONG_PARAM.match(seg)):
            rep = "0" if "0" <= mp.group(0)[0] <= "?" else mp.group(0)[0]
            seg = rep + seg[mp.end():]
        out.append(_collapse_segment_runs(seg))
        prev_ctrl = m.group(0)
        out.append(prev_ctrl)
        pos = m.end()
    seg = buf[pos:]
    if prev_ctrl.endswith(("\x1b[", "\x9b")) and (mp := _CSI_LONG_PARAM.match(seg)):
        rep = "0" if "0" <= mp.group(0)[0] <= "?" else mp.group(0)[0]
        seg = rep + seg[mp.end():]
    out.append(_collapse_segment_runs(seg))
    return "".join(out)


def _compact_one_key_buf(buf):
    compacted = _collapse_key_buf(buf)
    if len(compacted) <= 384:
        return compacted
    compacted = _collapse_key_buf(_compact_closed_strs(compacted))
    if len(compacted) <= 384:
        return compacted
    op = max(
        (
            q + len(x)
            for x in _STR_INTRO
            if (q := compacted.rfind(x)) > 0
            and not (_OSC_AB if x in ("\x1b]", "\x9d") else _STR_AB).search(compacted, q + len(x))
        ),
        default=0,
    )
    if op and op <= 192:
        return compacted[:op] + compacted[max(op, len(compacted) - 192):]
    return compacted[-384:]


def _buf_has_ctrl_state(s):
    return _esc_open(s) or any(x in s for x in _STR_INTRO) or "\x9b" in s or bool(_CSI_NEST.search(s))


def _dk_update(dk_bufs, d, dk_c):
    # O(1) fast path: appending a plain non-'s' char onto a single buffer that already ends
    # with the canonical collapse sentinel cannot change the collapsed buffer or key state.
    if (
        len(dk_bufs) == 1
        and dk_bufs[0].endswith(_KEY_SENTINEL)
        and "s" not in d
        and d.isascii()
        and not CONTROL.search(d)
    ):
        return (dk_bufs, dk_c)
    if (
        not dk_c
        and len(dk_bufs) == 1
        and len(d) == 1
        and " " <= d <= "~"
        and d not in "%\\"
    ):
        s = dk_bufs[0] + d
        if len(s) >= 171 and "\\" not in s and "%" not in s[-171:]:
            t171 = s[-171:]
            if "sk-" not in t171:
                s = _KEY_SENTINEL + (_partial_sk_tail(t171) if "s" in t171[-10:] else "")
            else:
                s = t171
        elif len(s) > 384:
            s = s[-384:]
        return ((s,), False)
    if (
        not dk_c
        and len(dk_bufs) == 1
        and "%" not in d
        and "\\" not in d
        and "\x1b]" in d
        and "\x1b[" not in d
        and "\x9b" not in d
    ):
        d_s = _SIMPLE_CLOSED_OSC_ANY.sub(_strip_safe_closed_osc, d)
        if d_s != d and d_s.isascii() and not CONTROL.search(d_s):
            s = dk_bufs[0] + d_s
            if len(s) > 171 and "%" not in s and "\\" not in s:
                s = s[-171:]
            elif len(s) > 384:
                s = s[-384:]
            return ((s,), False)
    if not _esc_open(d) and not _OSC_AB.search(d) and _NEED_STRIP.search(d):
        d = _strip_ansi(_clean(d), sep=False, skip_strs=True, kt=False)
    elif not d.isascii():
        d = _clean(d)
    base = dk_bufs[-1] if dk_bufs else ""
    raw = _collapse_key_buf(base + d)
    # Trim any dead, closed non-'s' prefix before the first _SK_PFX so earlier unrelated
    # VT500 decoys cannot multiply strip modes or retain stale control state.
    if ("\x1b" in raw or "\x9d" in raw) and (m0 := _SK_PFX.search(raw)) and m0.start() > 0:
        hdr = raw[:m0.start()]
        if "s" not in hdr and not _header_has_unclosed(hdr):
            raw = raw[m0.start():]
    # When all remaining OSCs are simple, closed, and free of key prefixes/abort triggers,
    # stripping them is exact across every skip_strs=True mode (while skip_strs=False breaks on ']').
    if ("\x1b]" in raw or "\x9d" in raw) and not _CSI_NEST.search(raw):
        stripped_osc = _SIMPLE_CLOSED_OSC_ANY.sub(_strip_safe_closed_osc, raw)
        if stripped_osc != raw and not _buf_has_ctrl_state(stripped_osc):
            raw = stripped_osc
            if len(dk_bufs) <= 1:
                dk_c = False
                raw = _collapse_key_buf(raw)
    if len(dk_bufs) <= 1:
        if not (dk_c or not (len(d) == 1 and " " <= d <= "~")) or not _NEED_STRIP.search(raw):
            return ((raw[-384:],), False)
        if not _buf_has_ctrl_state(raw):
            return ((_strip_ansi(_clean(raw), sep=False, skip_strs=True, kt=False)[-384:],), False)
        if len(raw) <= 384:
            return ((raw,), True)

    # Maintain up to 8 live bounded candidate buffers anchored at distinct _SK_PFX matches,
    # dropping whitespace/punctuation-broken decoys before capping.
    new_bufs = []
    for prev in (dk_bufs[:-1] if len(dk_bufs) > 1 else ()):
        cand = _compact_one_key_buf(prev + d)
        if cand and cand not in new_bufs:
            mp = _SK_PFX.match(cand)
            if mp is None or _sk_anchor_live(cand, mp.start()):
                new_bufs.append(cand)

    if len(raw) <= 384:
        if raw not in new_bufs:
            new_bufs.append(raw)
        has_ctrl = any(_buf_has_ctrl_state(b) for b in new_bufs)
        return (tuple(new_bufs[-8:]), has_ctrl)

    ms = [m.start() for m in _SK_PFX.finditer(raw)]
    if not ms:
        cand = _compact_one_key_buf(raw)
        if cand not in new_bufs:
            new_bufs.append(cand)
        has_ctrl = any(_buf_has_ctrl_state(b) for b in new_bufs)
        return (tuple(new_bufs[-8:]), has_ctrl)

    live_ms = [pos for pos in ms if _sk_anchor_live(raw, pos)]
    anchors = live_ms if live_ms else ([ms[0]] + ms[-7:] if len(ms) > 8 else ms)
    if len(anchors) > 8:
        anchors = [anchors[0]] + anchors[-7:]
    for pos in anchors:
        cand = _compact_one_key_buf(raw[pos:])
        if cand and cand not in new_bufs:
            new_bufs.append(cand)
    has_ctrl = any(_buf_has_ctrl_state(b) for b in new_bufs)
    return (tuple(new_bufs[-8:]), has_ctrl)


# ---------------------------------------------------------------------------
# ANSI / VT500 signature, strip mode planning, and single-pass stripper
# ---------------------------------------------------------------------------

def _ansi_sig(text):
    e = bool(_CSI_NEST.search(text))
    c1 = "\x9b" in text
    kc = tuple((k, text.count("\x1b" + k) + text.count(c)) for k, c in _STR_KINDS)
    ks = tuple(k for k, cnt in kc if cnt)
    sas = ()
    if ks and _OSC_END.search(text):
        if len(ks) == 1:
            sas = (f"!{ks[0]}", "*") * e
        elif len(ks) == 2:
            # "*": all strings closed + non-nested CSI; "A": all strings aborted + nested CSI.
            sas = ks + ("*", "A") * e
        else:
            sas = ks + tuple(f"!{k}" for k in ks) + ("*", "A") * e
        if any(cnt >= 2 for _, cnt in kc):
            # "3": closed if terminator precedes next opener;
            # "L": last of each kind closed, earlier aborted;
            # "F": earlier of each kind closed, last aborted (<=2 families per F1).
            sas = sas + (("3", "L", "F") if len(ks) <= 2 else ("3", "L"))
    return (e, c1, bool(ks), sas)


def _strip_modes(text, sig=None, use_sep=True):
    e, c1, hs, sas = sig or _ansi_sig(text)
    if use_sep:
        check_t = text.replace("\x1b\\", "") if "\x1b\\" in text else text
        seps = (True, False) if any(ch in check_t for ch in "/\\%:|") else (False,)
    else:
        seps = (False,)

    modes = []
    for k in ((True, False) if hs else (True,)):
        nb_list = [(True, False)]
        if e or (k and hs):
            nb_list.append((False, False))
        if c1:
            nb_list.append((True, True))
        if c1 and (e or (k and hs)):
            nb_list.append((False, True))
        for n, b in nb_list:
            for s in seps:
                modes.append((n, b, s, k, ""))

    for sa in sas:
        if sa in ("L", "F"):
            ns = (True, False) if (e and len(sas) <= 7) else (True,)
        elif sa == "A":
            ns = (True,)
        elif sa == "*":
            ns = (False,)
        elif not e or (sa[0] == "!" and len(sas) <= 3) or len(sas) > 12:
            ns = (True,)
        else:
            ns = (True, False)
        bs = (False, True) if (c1 and len(sas) <= 12) else (False,)
        for n in ns:
            for b in bs:
                for s in seps:
                    modes.append((n, b, s, True, sa))
    return modes


@functools.lru_cache(maxsize=512)
def _kt_hit(cs):
    # No exact-length key can start before the first _SK_PFX when no 's' precedes it;
    # trimming earlier decoy controls avoids multiplying strip modes in key_tail().
    if (m := _SK_PFX.search(cs)) and m.start() > 0 and "s" not in cs[:m.start()]:
        cs = cs[m.start():]
    if (
        cs
        and "\x1b[" not in cs
        and "\x9b" not in cs
        and cs[-1].isascii()
        and " " <= cs[-1] <= "~"
        and cs[-1] != "A"
        and not _OSC_END.search(cs)
        and cs[-2:-1] != "\x1b"
        and cs[-3:-2] != "\x1b"
        and cs[-4:-3] != "\x1b"
        and not (
            "T" in cs and "3" in cs and "B" in cs and "l" in cs
            and "b" in cs and "k" in cs and "F" in cs and "J" in cs
        )
    ):
        return False
    sig = _ansi_sig(cs)
    for m in _strip_modes(cs, sig, False):
        if _KEY_TAIL.search(
            _strip_ansi(
                cs,
                nested=m[0],
                bare_csi=m[1],
                sep=False,
                skip_strs=m[3],
                kt=False,
                str_ab=m[4],
            )
        ):
            return True
    return False


def _is_vol_cont(line_tail, nx, pos, peek_fn, dclean_fn):
    tl = _FILE_USERINFO.sub(r"\1", line_tail.lower()) if ("@" in line_tail and "file:" in line_tail.lower()) else line_tail.lower()
    if m := _VOL_CONT_DONE.search(tl):
        word = m.group(1)
        if word == "users":
            # Exact capitalization required on macOS /Volumes/<name>/Users unless decoded/normalized later.
            return line_tail.rstrip("/\\").endswith("Users")
        return line_tail.rstrip("/\\").endswith("home")
    if _VOL_CONT_PART.search(tl):
        pv = dclean_fn(peek_fn(pos), False)
        if pv.startswith(("//", "\\\\")):
            return False
        sr = pv.lstrip("/\\").split("/", 1)[0].split("\\", 1)[0]
        if not sr:
            return False
        seg = sr.lower()
        return seg in ("users", "home")
    return False


@functools.lru_cache(maxsize=64)
def _no_key_tail_possible(text):
    if len(text) < 512:
        return False
    has_osc = "\x1b]" in text or "\x9d" in text
    has_osc_enc = "%1b]" in text or "%1B]" in text
    has_st = any(x in text for x in ("\x1bP", "\x1bX", "\x1b^", "\x1b_", "\x90", "\x98", "\x9e", "\x9f"))
    has_st_enc = any(
        x in text for x in ("%1bP", "%1bX", "%1b^", "%1b_", "%1BP", "%1BX", "%1B^", "%1B_")
    )
    if not (has_osc or has_osc_enc or has_st or has_st_enc):
        return False
    if "\\" in text and not (has_st or has_st_enc):
        return False
    m0 = _SK_PFX.search(text)
    if m0 is None:
        return False
    hdr = text[:m0.start()]
    if "s" in hdr or _header_has_unclosed(hdr):
        return False
    body = text[m0.start():]
    body_t = body
    body_f = body
    if has_osc:
        body_t = _SIMPLE_CLOSED_OSC_ANY.sub("", body_t)
        body_f = _SIMPLE_CLOSED_OSC_ANY.sub(_sub_closed_osc_keep_body, body_f)
    if has_osc_enc:
        body_t = _SIMPLE_CLOSED_OSC_ENC_ANY.sub("", body_t)
        body_f = _SIMPLE_CLOSED_OSC_ENC_ANY.sub(_sub_closed_osc_keep_body, body_f)
    if has_st:
        body_t = _SIMPLE_CLOSED_ST_ALL.sub("", body_t)
        body_f = _SIMPLE_CLOSED_ST_ALL.sub(_sub_closed_st_keep_body, body_f)
    if has_st_enc:
        body_t = _SIMPLE_CLOSED_ST_ENC_ALL.sub("", body_t)
        body_f = _SIMPLE_CLOSED_ST_ENC_ALL.sub(_sub_closed_st_enc_keep_body, body_f)
    if "%" in body_t or "\\" in body_t or "%" in body_f or "\\" in body_f:
        return False
    if not body_t.isascii():
        body_t = _FAST_INVIS_RE.sub("", body_t)
        body_f = _FAST_INVIS_RE.sub("", body_f)
    return (
        body_t.isascii()
        and body_f.isascii()
        and not _NEED_STRIP.search(body_t)
        and not _NEED_STRIP.search(body_f)
        and not _KEY_EXACT_ANY.search(body_t)
        and not _KEY_EXACT_ANY.search(body_f)
    )


@functools.lru_cache(maxsize=512)
def _strip_ansi(text, *, nested=True, bare_csi=False, sep=True, skip_strs=True, kt=True, str_ab=""):
    """Single-pass O(N) stack stripper for CSI/OSC/DCS/ISO-2022/VT500/C0/C1/Cf/VS invisibles."""
    nm = _NEED_STRIP.search(text)
    if nm is None:
        return text

    if kt and len(text) >= 512 and _no_key_tail_possible(text):
        kt = False

    out = []
    olen = 0
    n = len(text)
    i = 0
    csi = 0
    no_osc = n
    no_str = n
    last_esc = -1
    last_j = -1
    last_aa = -1
    prev_out = ""
    dk_i = 0
    dk_r = ""
    dk_bufs = ()
    dk_c = False
    dk_last_checked = None
    dk_last_hit = False
    tok_s = 0
    tok_o = 0
    line_s = 0
    line_o = 0
    line_has_v = False
    only_bel_osc = "\x9c" not in text and "\x18" not in text and "\x1a" not in text and "\x1b\\" not in text
    is_ascii_text = text.isascii()
    ns = nm.start()
    sc = [(n, -1), (n, (n, -1)), (n, (n, -1))]
    last_str = (
        {k: max(text.rfind("\x1b" + k), text.rfind(c1)) for k, c1 in _STR_KINDS}
        if str_ab in ("L", "F")
        else None
    )

    def skip_str(pos, kind, upd=True):
        nonlocal no_osc, no_str
        osc = kind == "]"
        if pos >= (no_osc if osc else no_str):
            return pos
        if str_ab == "3":
            if pos + 1 < n and text[pos] == "\x1b" and text[pos + 1] in "]PX^_":
                return pos
            if not (sc[0][0] <= pos <= sc[0][1]):
                m = _SI_RE.search(text, pos)
                sc[0] = (pos, m.start() if m else n)
            idx = 1 if osc else 2
            if not (sc[idx][0] <= pos <= sc[idx][1][0]):
                m = (_OSC_END if osc else _STR_END).search(text, pos)
                sc[idx] = (pos, m.span() if m else (n, n))
            ep = sc[idx][1]
            if ep[0] < n and sc[0][1] >= ep[0]:
                return ep[1]
        if not str_ab:
            use_end = nested
        elif str_ab == "3":
            use_end = False
        elif str_ab == "L":
            opener = pos - 2 if (pos >= 2 and text[pos - 2] == "\x1b") else pos - 1
            use_end = opener == last_str[kind]
        elif str_ab == "F":
            opener = pos - 2 if (pos >= 2 and text[pos - 2] == "\x1b") else pos - 1
            use_end = opener != last_str[kind]
        elif str_ab == "A":
            use_end = False
        elif str_ab == "*":
            use_end = True
        elif str_ab[0] == "!":
            use_end = kind != str_ab[1]
        else:
            use_end = kind == str_ab
        if not use_end and pos + 1 < n and text[pos] == "\x1b" and text[pos + 1] != "\\":
            return pos
        if osc and only_bel_osc and str_ab != "3":
            if use_end:
                q = text.find("\x07", pos)
                if q != -1:
                    return q + 1
                if upd:
                    no_osc = min(no_osc, pos)
                return pos
            if is_ascii_text:
                q_bel = text.find("\x07", pos)
                q_esc = text.find("\x1b", pos)
                if q_esc != -1 and (q_bel == -1 or q_esc < q_bel):
                    return q_esc
                if q_bel != -1:
                    return q_bel + 1
                if upd:
                    no_osc = min(no_osc, pos)
                return pos
        pat = (_OSC_END if osc else _STR_END) if use_end else (_OSC_AB if osc else _STR_AB)
        m = pat.search(text, pos)
        if m:
            return m.end()
        if upd:
            if osc:
                no_osc = min(no_osc, pos)
            else:
                no_str = min(no_str, pos)
        return pos

    def step_ctrl(pos, d, hdr):
        c = text[pos]
        o = ord(c)
        if d:
            if c in "\x18\x1a":
                return pos + 1, 0
            if c == "\x1b" and pos + 1 < n and text[pos + 1] == "[":
                return pos + 2, d + 1 if nested else 1
            if c == "\x9b" and (bare_csi or (pos + 1 < n and 0x30 <= ord(text[pos + 1]) <= 0x3F)):
                return pos + 1, d + 1 if nested else 1
            if nested and skip_strs:
                if c == "\x1b" and pos + 1 < n and ((nx := text[pos + 1]) == "]" or nx in _ESC_STR):
                    return skip_str(pos + 2, nx, hdr), d
                if c in _C1_MAP:
                    return skip_str(pos + 1, _C1_MAP[c], hdr), d
            if 0x40 <= o <= 0x7E:
                return pos + 1, d - 1
            if not nested and 0x80 <= o <= 0x9F and c not in "\x90\x98\x9b\x9d\x9e\x9f":
                return pos + 1, 0
            if 0x20 <= o <= 0x3F:
                return _CSI_PARAM.match(text, pos).end(), d
            if c not in "\x1b\x9b\n" and (nested or not (0x80 <= o <= 0x9F)) and _is_invis(c, o):
                return pos + 1, d
            return pos, 0
        if c == "\x1b":
            nx = text[pos + 1] if pos + 1 < n else ""
            if nx == "[":
                return pos + 2, 1
            if nx == "]" or nx in _ESC_STR:
                if skip_strs:
                    return skip_str(pos + 2, nx, hdr), 0
                return (str_hdr(pos + 2, nx == "P") if hdr else pos + 2), 0
            if nx in "\\78cDEHM=>" or (nx == "/" and pos + 2 < n and text[pos + 2] == "\\"):
                return pos + 2, 0
            if pos + 2 < n:
                c2 = text[pos + 2]
                o2 = ord(c2)
                if (
                    (nx in "()*+-." and 0x30 <= o2 <= 0x7E)
                    # Never let ESC / <A-Z> eat key prefixes, drive letters, or home-path roots.
                    or (nx == "/" and c2 in "@]^_")
                    or (nx == "%" and c2 in "@G")
                    or (nx == "#" and c2 in "34568")
                    or (nx == "$" and c2 in "@AB")
                ):
                    return pos + 3, 0
            if (
                pos + 3 < n
                and ((nx == "$" and text[pos + 2] in "()*+") or (nx == "%" and text[pos + 2] == "/"))
                and 0x30 <= ord(text[pos + 3]) <= 0x7E
            ):
                return pos + 4, 0
            return pos + 1, 0
        if c == "\x9b":
            return pos + 1, int(bare_csi or (pos + 1 < n and 0x30 <= ord(text[pos + 1]) <= 0x3F))
        if c in _C1_MAP:
            if skip_strs:
                return skip_str(pos + 1, _C1_MAP[c], hdr), 0
            return (str_hdr(pos + 1, c == "\x90") if hdr else pos + 1), 0
        if c not in _WS_CTRL and c != "\n" and _is_invis(c, o):
            return pos + 1, 0
        return None

    def peek_vis(pos):
        v = []
        j = pos
        d = 0
        esc = False
        sl = 0
        while j < n and len(v) < 48:
            if not d and " " <= text[j] <= "~":
                ch = text[j]
                j += 1
            elif (res := step_ctrl(j, d, False)) is not None:
                j, d = res
                continue
            else:
                ch = text[j]
                j += 1
            if ch in "%\\":
                esc = True
            if (
                v
                and (
                    ch in " \n\r\t"
                    or (
                        (
                            ch == "/"
                            or (
                                ch == "\\"
                                and (v[0] in "/\\" or sl >= 3)
                                and not (j < n and (text[j] in "xuUN" or _is_invis(text[j], ord(text[j]))))
                            )
                        )
                        and len(v) > sl
                    )
                )
                and not (esc and "{" in v and "}" not in v)
            ):
                break
            if len(v) == sl and ch in "/\\":
                sl += 1
            v.append(ch)
            lv = len(v)
            if not esc and (
                (lv - sl == 14)
                if v[0] in "/\\"
                else (
                    lv == 5
                    or (
                        lv == 2
                        and (v[1] in ":|" or (v[1] not in "iI" if v[0] in "fF" else True))
                    )
                )
            ):
                break
            if esc and v[0] == "%":
                if (lv == 2 and v[1] not in _HEX) or (lv == 3 and v[2] not in _HEX):
                    return ""
                if lv == sl + 3 and ("".join(v[sl:sl + 3])).lower() in ("%2f", "%5c"):
                    # Keep scanning the segment following leading split %2f / %5c.
                    sl = lv
                    continue
                if sl >= 3 and lv - sl >= 14:
                    break
                if (
                    lv == 4
                    and v[1] in "4567"
                    and (v[1] + v[2]).lower() not in ("46", "66")
                    and v[3] not in ":|%\\"
                ):
                    return ""
                if (
                    lv == 6
                    and v[1] in "4567"
                    and (v[1] + v[2]).lower() not in ("46", "66")
                    and v[3] == "%"
                    and v[4] in "234567"
                    and (v[4] + v[5]).lower() not in ("25", "3a", "7c", "5c", "7f")
                ):
                    return ""
                if lv == 9 and "".join(v) == "%25%25%25":
                    return ""
        return "".join(v)

    def _dclean(s, bs=False):
        s = _clean(_dec(s, 3, True, bs)) if ("%" in s or "\\" in s) else _clean(s)
        return _strip_ansi(s, sep=False, kt=False) if _NEED_STRIP.search(s) else s

    tok_head_o = -1
    tok_head_file = False

    def _cur_tok(buf):
        nonlocal tok_head_o, tok_head_file
        if olen - tok_o <= 256:
            return "".join(buf[tok_s:])
        if tok_head_o != tok_o:
            tok_head_o = tok_o
            tok_head_file = _dclean("".join(buf[tok_s:tok_s + 48])[:48]).lower().startswith(("file://", "file:\\\\"))
        if tok_head_file:
            td = _dclean("".join(buf[-256:])[-256:].replace("\\/", "/"))
            if "@" in td:
                return "file://" + td[td.rfind("@") + 1:]
        return "".join(buf[-256:])[-256:]

    def _cur_line_tail(buf):
        if olen - line_o <= 2048:
            return "".join(buf[line_s:])
        return "".join(buf[-2048:])[-2048:]

    def _check_vol_tail(buf, nx, pos):
        lt = _cur_line_tail(buf)
        lt_l = lt.lower()
        has_enc = "%" in lt or "\\" in lt
        if "volumes/" not in lt_l and "volumes\\" not in lt_l and not has_enc:
            return False
        lt_c = _clean(_dec(lt.replace("\\/", "/"), 2, False, False)) if has_enc else lt
        if "volumes/" not in lt_c.lower() and "volumes\\" not in lt_c.lower():
            return False
        if _NEED_STRIP.search(lt_c):
            lt_c = _strip_ansi(lt_c, sep=False, kt=False)
        return _is_vol_cont(lt_c, nx, pos, peek_vis, _dclean)

    def _is_cont(buf, nx, pos):
        if not line_has_v and olen - tok_o <= 3:
            tok = "".join(buf[tok_s:])
            if not tok:
                return False
            if "/" not in tok and "\\" not in tok and ":" not in tok and "|" not in tok and "%" not in tok:
                return False
            if (
                len(tok) >= 2
                and tok[0] in "/\\"
                and tok[1] not in "/\\?.xuUN%|:"
                and "%" not in tok
                and ":" not in tok
                and "|" not in tok
                and tok.isascii()
            ):
                return False
        else:
            tok = _cur_tok(buf)
        if not any(ch in tok for ch in "/\\:%|"):
            if line_has_v and olen > line_o and tok_o > line_o and _check_vol_tail(buf, nx, pos):
                return True
            return False
        if "%" in tok or "\\x" in tok or "\\u" in tok or "\\U" in tok or "\\N" in tok or "\\\\" in tok or "\\/" in tok:
            td = _clean(_dec(tok.replace("\\/", "/"), 2, False, False))
        else:
            td = _clean(tok)
        if _NEED_STRIP.search(td):
            td = _strip_ansi(td, sep=False, kt=False)

        def chk(val):
            if not val:
                return False
            c0 = val[0]
            if c0 not in "/\\fF" and val[1:2] not in (":", "|"):
                return False
            tl = _FILE_USERINFO.sub(r"\1", val.lower()) if ("@" in val and "file:" in val.lower()) else val.lower()
            if not tl:
                return False
            if tl[0] not in "/\\" and tl[1:2] not in (":", "|") and not tl.startswith("file:"):
                return False
            if tl in ("/", "//", "\\", "\\\\"):
                if tl == "\\\\":
                    return False
                if tl[0] == "/":
                    return nx == "/" and not (tl == "//" and peek_vis(pos).startswith("//"))
                return nx == "\\" and not peek_vis(pos).startswith("\\\\")
            if 2 <= len(tl) <= 3 and tl[0] in "/\\" and tl[1] not in "/\\?." and ":" not in tl and "|" not in tl:
                return False
            if _CONT_DONE.search(tl):
                if (
                    tl.rstrip("/\\").endswith(("users", "home"))
                    and not val.rstrip("/\\").endswith(("Users", "home"))
                    and not (len(tl) > 1 and tl[1] in ":|")
                    and not (
                        tl.startswith(("file://", "file:\\\\"))
                        or (tl.startswith(("//", "\\\\")) and tl[2:3] not in "/\\")
                        or tl.lstrip("/\\").split("/", 1)[0].split("\\", 1)[0]
                        in ("mnt", "cygdrive", "??", "?", ".", "globalroot", "unc", "device")
                        or (tl.startswith("file:") and len(tl) > 7 and tl[5] in "/\\" and tl[7] in ":|")
                        or (tl.startswith("\\") and nx == "\\")
                    )
                ):
                    return False
                return True
            m = _CONT_PART.search(tl)
            if not m:
                return False
            pv = _dclean(peek_vis(pos), False)
            sr = pv.lstrip("/\\").split("/", 1)[0].split("\\", 1)[0]
            if not sr:
                return False
            seg = sr.lower()
            g = m.lastgroup
            if (g not in ("drv", "uh") and pv.startswith(("//", "\\\\"))) or (
                g == "uh" and pv.startswith("\\\\") and "mnt" not in tl and "cygdrive" not in tl
            ):
                return False
            if g == "sys":
                if seg != "volumes":
                    return False
                # Only continue /System -> /Volumes when the next segment is Data (macOS firmlink).
                j = pos
                d = 0
                vis = []
                while j < n and len(vis) < 48:
                    if not d and " " <= text[j] <= "~":
                        vis.append(text[j])
                        j += 1
                    elif (res := step_ctrl(j, d, False)) is not None:
                        j, d = res
                        continue
                    else:
                        vis.append(text[j])
                        j += 1
                    if len(vis) > 12 and vis[-1] in " \n\r\t":
                        break
                vd = _dclean("".join(vis), False).lower()
                parts = [p for p in re.split(r"[\\/]+", vd) if p]
                return len(parts) >= 2 and parts[0] == "volumes" and parts[1] == "data"
            if g in ("drv", "nts", "sv", "wsld"):
                want = "users" if g in ("drv", "nts") else "data" if g == "sv" else "home"
                return seg == want
            if g == "mnt":
                return len(seg) == 1 and seg.isalpha()
            if g == "vol":
                return seg not in _WSL_BAD and seg not in ("users", "home")
            if g in ("wsl", "ntd"):
                return seg not in _WSL_BAD and seg not in ("users", "home")
            if g in ("fhost", "ntq"):
                allowed = _FHOST_SEG if g == "fhost" else ("globalroot", "unc", "device")
                return seg in allowed or (len(seg) == 2 and seg[0].isalpha() and seg[1] in ":|")
            if g == "ntg":
                return seg in ("??", "unc", "device")
            return seg in ("users", "home")

        if chk(td):
            return True
        if "\\\\" in tok and chk(_clean(_dec(tok.replace("\\/", "/"), 2, False, True))):
            return True
        if line_has_v and olen > line_o and tok_o > line_o and _check_vol_tail(buf, nx, pos):
            return True
        return False

    def needs_sep(buf, pos):
        if not buf or pos >= n:
            return False
        prev = buf[-1][-1]
        if not (prev.isalnum() or prev in "_-.~/\\"):
            return False
        c = text[pos]
        if c in "/\\":
            if c == "\\" and pos + 1 < n:
                nx_bs = text[pos + 1]
                if nx_bs in "xuUN" or not (" " <= nx_bs <= "~"):
                    j_bs = pos + 1
                    while j_bs < n and text[j_bs] in _FAST_INVIS:
                        j_bs += 1
                    if j_bs < n and (text[j_bs] in "xuUN" or not (" " <= text[j_bs] <= "~")):
                        v_bs = peek_vis(pos)
                        if v_bs and (_HEX_ESC.match(v_bs) or v_bs.startswith("\\N{")):
                            d_bs = _dclean(v_bs, True)
                            if d_bs and d_bs[0] in "/\\":
                                return not _is_cont(buf, d_bs[0], pos)
                            if d_bs and (d_bs.lower().startswith("file:") or (len(d_bs) > 1 and d_bs[0].isalpha() and d_bs[1] in ":|")):
                                return True
            return not _is_cont(buf, c, pos)
        if c == "%" and pos + 2 < n and text[pos + 1] in _HEX and text[pos + 2] in _HEX:
            b = int(text[pos + 1:pos + 3], 16)
            if b in (0x2F, 0x5C):
                return not _is_cont(buf, chr(b), pos)
            if (b < 0xC2 or b > 0xF4) and b != 0x25 and not (0x41 <= b <= 0x5A or 0x61 <= b <= 0x7A):
                return False
        if (
            c == "%"
            or (
                c.isalpha()
                and (
                    c in "fF"
                    or (pos + 1 < n and (text[pos + 1] in ":|%\\" or ord(text[pos + 1]) < 32 or ord(text[pos + 1]) >= 127))
                )
            )
        ):
            if c.isascii() and c.isalpha() and c not in "fF" and pos + 1 < n and text[pos + 1] in _FAST_INVIS:
                j = pos + 1
                while j < n and text[j] in _FAST_INVIS:
                    j += 1
                if j < n:
                    tj = text[j]
                    if tj.isascii() and tj.isalnum():
                        return False
                    if tj == "\\":
                        k = j + 1
                        while k < n and text[k] in _FAST_INVIS:
                            k += 1
                        if k < n and " " <= text[k] <= "~" and text[k] not in "xuUN\\:|%":
                            return False
            v = peek_vis(pos)
            if not v:
                return False
            d = _dclean(v, True).lower()
            if d and d[0] in "/\\":
                return not _is_cont(buf, d[0], pos)
            if d.startswith("file:"):
                return True
            if len(d) > 1 and d[0].isalpha() and d[1] in ":|":
                if d[0] == "e":
                    pre = _dclean("".join(buf[-160:])[-160:], True).lower()
                    if pre.endswith("fil") and (len(pre) == 3 or not pre[-4].isalpha()):
                        return False
                # Keep %2f/%5c undecoded when checking file:// authority/userinfo so user%2fpa:ss@ doesn't split.
                raw_tok = _cur_tok(buf)
                ct_raw = _clean(raw_tok)
                if _NEED_STRIP.search(ct_raw):
                    ct_raw = _strip_ansi(ct_raw, sep=False, kt=False)
                ct_raw_l = ct_raw.lower()
                pr = max(ct_raw_l.rfind("file://"), ct_raw_l.rfind("file:\\\\"))
                if pr != -1 and not any(ch in ct_raw_l[pr + 7:] for ch in "/\\"):
                    return False
                ct = _dclean(raw_tok).lower()
                p = max(ct.rfind("file://"), ct.rfind("file:\\\\"))
                if p != -1 and not any(ch in ct[p + 7:] for ch in "/\\"):
                    return False
                if d[1] == ":":
                    p2 = max(ct.rfind("//"), ct.rfind("\\\\"))
                    if p2 != -1 and not any(ch in ct[p2 + 2:] for ch in "/\\:"):
                        return False
                return True
        return False

    def key_tail(buf, pos):
        nonlocal dk_i, dk_r, dk_bufs, dk_c, dk_last_checked, dk_last_hit
        if not kt or olen < 108 or pos >= n:
            return False
        c = text[pos]
        if not (c.isalnum() or c in "_-%\\"):
            return False
        has_tl = (last_j >= 0 and olen - last_j <= 90) or (last_aa >= 0 and olen - last_aa <= 4)
        has_esc = (last_esc >= 0 and last_esc >= olen - 4096) or dk_c
        if not (has_tl or has_esc):
            return False
        if has_esc and not dk_r and not dk_c and len(dk_bufs) == 1 and len(buf) == dk_i + 1:
            seg1 = buf[dk_i]
            if len(seg1) == 1 and " " <= seg1 <= "~" and seg1 not in "%\\":
                b0 = dk_bufs[0]
                if b0.endswith(_KEY_SENTINEL) and seg1 != "s":
                    s1 = b0
                else:
                    s1 = b0 + seg1
                    if len(s1) >= 171 and "\\" not in s1 and "%" not in s1[-171:]:
                        t171 = s1[-171:]
                        if "sk-" not in t171:
                            s1 = _KEY_SENTINEL + (_partial_sk_tail(t171) if "s" in t171[-10:] else "")
                        else:
                            s1 = t171
                    elif len(s1) > 384:
                        s1 = s1[-384:]
                dk_bufs = (s1,)
                dk_i = len(buf)
                dk_last_checked = dk_bufs
                hit1 = False
                if len(s1) >= 108 and (seg1.isalnum() or seg1 in "_-"):
                    if (
                        (s1[-2:] == "AA" and (s1[-108] == "s" or (len(s1) >= 110 and s1[-110] == "s")))
                        or (
                            len(s1) >= 132
                            and (
                                (
                                    s1[-66] == "T" and s1[-59] == "J"
                                    and (s1[-132] == "s" or (len(s1) >= 133 and s1[-133] == "s") or (len(s1) >= 135 and s1[-135] == "s"))
                                )
                                or (
                                    len(s1) >= 148 and s1[-82] == "T" and s1[-75] == "J"
                                    and ((len(s1) >= 164 and s1[-164] == "s") or (len(s1) >= 165 and s1[-165] == "s") or (len(s1) >= 167 and s1[-167] == "s"))
                                )
                            )
                        )
                    ):
                        hit1 = bool(_KEY_TAIL.search(s1))
                dk_last_hit = hit1
                return hit1
        if has_tl:
            tl = "".join(buf[-167:])[-167:]
            if (
                tl
                and (
                    (tl[-2:] == "AA" and (tl[-108] == "s" or (len(tl) >= 110 and tl[-110] == "s")))
                    or (
                        len(tl) >= 132
                        and (
                            (
                                tl[-66] == "T" and tl[-59] == "J"
                                and (tl[-132] == "s" or (len(tl) >= 133 and tl[-133] == "s") or (len(tl) >= 135 and tl[-135] == "s"))
                            )
                            or (
                                len(tl) >= 148 and tl[-82] == "T" and tl[-75] == "J"
                                and ((len(tl) >= 164 and tl[-164] == "s") or (len(tl) >= 165 and tl[-165] == "s") or (len(tl) >= 167 and tl[-167] == "s"))
                            )
                        )
                    )
                )
                and _KEY_TAIL.search(tl)
            ):
                return True
        if has_esc:
            lc = buf[-1][-1]
            if not (lc.isalnum() or lc in "_-}"):
                return False
            ch = dk_r + "".join(buf[dk_i:])
            if len(ch) > 4096:
                # Stream-compact oversized buffers in bounded chunks without wiping active dk_bufs.
                while len(ch) > 4096:
                    cut = 2048
                    if (qp := ch.rfind("%", cut - 9, cut)) != -1:
                        cut = qp
                    if (qb := ch.rfind("\\", max(0, cut - 95), cut)) != -1:
                        cut = qb
                    if cut <= 0:
                        cut = 2048
                    chunk = ch[:cut]
                    d_chunk = chunk if ("%" not in chunk and "\\" not in chunk) else _dec(chunk, 3, True)
                    dk_bufs, dk_c = _dk_update(dk_bufs, d_chunk, dk_c)
                    ch = ch[cut:]
                    dk_r = ch
                    dk_i = len(buf)
            if "%" not in ch and "\\" not in ch:
                d = ch
            else:
                d = _dec(ch, 3, True)
                if _tail_pending(d):
                    pct = d[-1] in "%\ufffd" or d[-2:-1] == "%"
                    if (pct and len(ch) > 48) or len(ch) > 160:
                        if pct:
                            rel = _pct_cut(ch)
                        else:
                            p = ch.rfind("\\", max(0, len(ch) - 95))
                            rel = len(ch[:p].rstrip("\\")) if p > 0 else 0
                        if rel > 0:
                            dk_bufs, dk_c = _dk_update(dk_bufs, _dec(ch[:rel], 3, True), dk_c)
                            dk_r = ch[rel:]
                            dk_i = len(buf)
                    return False
            dk_bufs, dk_c = _dk_update(dk_bufs, d, dk_c)
            dk_i = len(buf)
            dk_r = ""
            if dk_bufs == dk_last_checked:
                return dk_last_hit
            dk_last_checked = dk_bufs
            hit = False
            for s in dk_bufs:
                if not dk_c:
                    if ("T3BlbkFJ" in s or (s.endswith("AA") and "sk-ant-" in s)) and _KEY_TAIL.search(s):
                        hit = True
                        break
                else:
                    cs = _clean(s)
                    if _key_chars_possible(cs) and _kt_hit(cs):
                        hit = True
                        break
            dk_last_hit = hit
            return hit
        return False

    def str_hdr(pos, dcs):
        if dcs:
            m = _DCS_HDR.match(text, pos)
            return m.end() if m and needs_sep(["x"], m.end()) else pos
        m = _OSC_HDR.match(text, pos)
        return m.end() if m and text[m.end() - 1] != ";" and needs_sep(["x"], m.end()) else pos

    while i < n:
        if not csi and i >= ns:
            ch0 = text[i]
            if not (ch0 == "\n" or " " <= ch0 <= "~"):
                ns = i
            elif i + 1 < n and not (text[i + 1] == "\n" or " " <= text[i + 1] <= "~"):
                ns = i + 1
            else:
                nm = _NEED_STRIP.search(text, i)
                if nm is None:
                    out.append(text[i:])
                    break
                ns = nm.start()
        if not csi and i < ns:
            ch = text[i:min(ns, i + 64)]
            lc = len(ch)
            i += lc
            if kt:
                if (
                    "\\" in ch
                    or "%" in ch
                    or (out and ("%" in out[-1][-2:] or (len(out[-1]) == 1 and len(out) > 1 and out[-2][-1] == "%")))
                ):
                    last_esc = olen + lc - 1
                if "J" in ch:
                    last_j = olen + ch.rfind("J")
                if "AA" in ch:
                    last_aa = olen + ch.rfind("AA") + 1
                elif prev_out == "A" and ch[0] == "A":
                    last_aa = olen
                prev_out = ch[-1]
            nl = ch.rfind("\n")
            sp = max(ch.rfind(" "), nl)
            if sp != -1:
                out.append(ch[:sp + 1])
                olen += sp + 1
                tok_s, tok_o = len(out), olen
                if nl != -1:
                    if nl == sp:
                        line_s, line_o = len(out), olen
                    else:
                        # Handle newline earlier than space in this chunk.
                        line_s, line_o = len(out) - 1, olen - (sp + 1 - (nl + 1))
                    tail_after_nl = ch[nl + 1:]
                    line_has_v = (
                        "v" in tail_after_nl
                        or "V" in tail_after_nl
                        or "l" in tail_after_nl
                        or "L" in tail_after_nl
                    )
                elif not line_has_v and ("v" in ch or "V" in ch or "l" in ch or "L" in ch):
                    line_has_v = True
                if sp + 1 < lc:
                    out.append(ch[sp + 1:])
                    olen += lc - sp - 1
            else:
                if not line_has_v and ("v" in ch or "V" in ch or "l" in ch or "L" in ch):
                    line_has_v = True
                out.append(ch)
                olen += lc
            continue
        if not csi:
            cur_c = text[i]
            if cur_c in _FAST_INVIS:
                i += 1
                while i < n and text[i] in _FAST_INVIS:
                    i += 1
            elif skip_strs and cur_c == "\x1b" and i + 1 < n and text[i + 1] == "]":
                if m_osc := _OSC_BEL_FAST.match(text, i):
                    i = m_osc.end()
                else:
                    i = skip_str(i + 2, "]", True)
            elif cur_c == "\x1b" and i + 1 < n and text[i + 1] == "[":
                if m_csi := _CSI_SIMPLE.match(text, i + 2):
                    i = m_csi.end()
                else:
                    i += 2
                    csi = 1
            elif (
                cur_c == "\x9b"
                and (bare_csi or (i + 1 < n and 0x30 <= ord(text[i + 1]) <= 0x3F))
                and (m_csi := _CSI_SIMPLE.match(text, i + 1))
            ):
                i = m_csi.end()
            elif cur_c in _WS_CTRL:
                out.append(" ")
                olen += 1
                prev_out = " "
                tok_s, tok_o = len(out), olen
                if cur_c in "\r\x0b\x0c\x85":
                    line_s, line_o = len(out), olen
                    line_has_v = False
                i += 1
                continue
            else:
                res = step_ctrl(i, csi, True)
                if res is None:
                    out.append(cur_c)
                    if not line_has_v and (cur_c in "vVlL" or not cur_c.isascii()):
                        line_has_v = True
                    if kt:
                        if cur_c == "J":
                            last_j = olen
                        elif cur_c == "A" and prev_out == "A":
                            last_aa = olen
                        prev_out = cur_c
                    olen += 1
                    i += 1
                    continue
                if res == (i, 0):
                    csi = 0
                    continue
                i, csi = res
        else:
            while csi and i < n:
                c_csi = text[i]
                if "@" <= c_csi <= "~":
                    i += 1
                    csi -= 1
                    continue
                if " " <= c_csi <= "?":
                    i += 1
                    while i < n and " " <= text[i] <= "?":
                        i += 1
                    continue
                if c_csi == "\x1b" and i + 1 < n:
                    nx_csi = text[i + 1]
                    if nx_csi == "[":
                        i += 2
                        csi = csi + 1 if nested else 1
                        continue
                    if nested and skip_strs and (nx_csi == "]" or nx_csi in _ESC_STR):
                        if nx_csi == "]" and only_bel_osc and str_ab in ("", "*"):
                            if i + 2 >= no_osc:
                                i += 2
                                continue
                            q = text.find("\x07", i + 2)
                            if q != -1:
                                i = q + 1
                            else:
                                no_osc = min(no_osc, i + 2)
                                i += 2
                            continue
                        i = skip_str(i + 2, nx_csi, True)
                        continue
                res = step_ctrl(i, csi, True)
                if res is None:
                    out.append(c_csi)
                    if not line_has_v and (c_csi in "vVlL" or not c_csi.isascii()):
                        line_has_v = True
                    if kt:
                        if c_csi == "J":
                            last_j = olen
                        elif c_csi == "A" and prev_out == "A":
                            last_aa = olen
                        prev_out = c_csi
                    olen += 1
                    i += 1
                    continue
                if res == (i, 0):
                    csi = 0
                    break
                i, csi = res
        if not csi and out and i < n:
            nxt_c = text[i]
            if nxt_c == "\x1b" or nxt_c == "\x9b" or nxt_c == "\n" or nxt_c in _FAST_INVIS or nxt_c in _WS_CTRL:
                continue
            need_s = False
            if sep:
                if nxt_c in "/\\%" or not nxt_c.isascii():
                    need_s = needs_sep(out, i)
                elif nxt_c.isalpha() and nxt_c not in "fF" and i + 1 < n:
                    nx1 = text[i + 1]
                    if nx1 in ":|%\\":
                        need_s = needs_sep(out, i)
                    elif nx1 in _FAST_INVIS:
                        if not (i + 2 < n and text[i + 2].isascii() and text[i + 2].isalnum()):
                            need_s = needs_sep(out, i)
                    elif not (" " <= nx1 <= "~"):
                        need_s = needs_sep(out, i)
                elif nxt_c in "fF":
                    need_s = needs_sep(out, i)
            if not need_s and kt and olen >= 108:
                if (
                    not ((last_j >= 0 and olen - last_j <= 90) or (last_aa >= 0 and olen - last_aa <= 4))
                    and not dk_r
                    and len(dk_bufs) == 1
                    and dk_bufs[0].endswith(_KEY_SENTINEL)
                    and dk_bufs == dk_last_checked
                    and not dk_last_hit
                ):
                    nd = len(out) - dk_i
                    if nd == 0:
                        continue
                    if nd == 1 and len(out[dk_i]) == 1 and " " <= out[dk_i] <= "~" and out[dk_i] not in "s%\\":
                        dk_i = len(out)
                        continue
                    if 1 <= nd <= 3:
                        seg = "".join(out[dk_i:])
                        if (
                            len(seg) <= 4
                            and seg.isascii()
                            and "s" not in seg
                            and "%" not in seg
                            and "\\\\" not in seg
                            and not seg.endswith("\\")
                            and all(" " <= ch_s <= "~" for ch_s in seg)
                        ):
                            ok_bs = True
                            bi = seg.find("\\")
                            while bi != -1:
                                if seg[bi + 1] in "xuUN\\":
                                    ok_bs = False
                                    break
                                bi = seg.find("\\", bi + 1)
                            if ok_bs:
                                dk_i = len(out)
                                continue
                if key_tail(out, i):
                    out.append(" ")
                    olen += 1
                    prev_out = " "
                    tok_s, tok_o = len(out), olen
                continue
            if need_s:
                out.append(" ")
                olen += 1
                prev_out = " "
                tok_s, tok_o = len(out), olen
    return "".join(out)


# ---------------------------------------------------------------------------
# Multi-pass normalization view generator
# ---------------------------------------------------------------------------

def _dec_outs(v):
    raw = _unquote_fast(v) if ("%" in v and _PCT_HEX.search(v)) else v
    if "@" in raw or (":" in raw and ("%" in raw or "\\" in raw) and "file:" in raw.lower()):
        raw = _norm(raw)
    u1 = _HEX_12.sub(_decode_hex, raw) if "\\" in raw else raw
    outs = [u1]
    if "\\\\" in raw:
        u2 = _HEX_ESC.sub(_decode_hex, raw.replace("\\\\", "\\"))
        if u2 != u1:
            outs.append(u2)
        if "\\\\\\" in raw:
            u3 = _HEX_ESC.sub(_decode_hex, _BS_RUN.sub(r"\\", raw))
            if u3 != u1 and u3 != u2:
                outs.append(u3)
    return outs


def _normalize_views(text):
    seen = {text}
    smap = {}
    both_sep = set()
    seen_d0 = set()
    seen_d1 = set()
    r1 = []
    r1_seen = set()

    def emit(s):
        if s not in seen:
            seen.add(s)
            yield s

    cleaned = _clean(text)
    yield from emit(cleaned)
    v0 = _norm(cleaned)
    yield from emit(v0)
    sig0 = _ansi_sig(cleaned) if _NEED_STRIP.search(cleaned) else None
    hi0 = bool(sig0 and len(sig0[3]) > 7)
    only_invis0 = bool(sig0 == (False, False, False, ()) and "\x1b" not in cleaned)

    # Pass 0: strip raw ANSI/VT500/invisibles across sig0 modes.
    for m in (_strip_modes(cleaned, sig0) if sig0 else ()):
        s = _strip_ansi(cleaned, nested=m[0], bare_csi=m[1], sep=m[2], skip_strs=m[3], str_ab=m[4])
        yield from emit(s)
        vs = _norm(s)
        yield from emit(vs)
        if (not m[4] or not hi0) and ("%" in vs or "\\" in vs):
            if smap.setdefault(vs, m)[2] != m[2]:
                both_sep.add(vs)
        elif m[4] and hi0 and m[2] and ("%" in vs or "\\" in vs) and vs not in smap:
            d0 = _dec(vs, 2, False)
            nd = _norm(d0)
            yield from emit(nd)
            if _NEED_STRIP.search(d0):
                cd0 = _clean(d0)
                key0 = (cd0, m[2])
                if key0 not in seen_d0:
                    seen_d0.add(key0)
                    sg_d = _ansi_sig(cd0)
                    if len(sg_d[3]) <= 7:
                        d_modes = _strip_modes(cd0, sg_d, use_sep=False)
                    elif hi0 and len(sg_d[3]) > 12:
                        d_modes = [(True, False, False, True, "")]
                    else:
                        # Avoid combinatorial explosion on decoded 3+ kind payloads while still
                        # covering nested/non-nested, bare C1 CSI, and skip_strs toggles.
                        d_modes = [(True, False, False, True, ""), (False, False, False, True, "")]
                        if sg_d[2]:
                            d_modes.append((True, False, False, False, ""))
                        if sg_d[1]:
                            d_modes.append((True, True, False, True, ""))
                    for dm in d_modes:
                        yield from emit(
                            _norm(
                                _strip_ansi(
                                    cd0,
                                    nested=dm[0],
                                    bare_csi=dm[1],
                                    sep=m[2],
                                    skip_strs=dm[3],
                                    str_ab=dm[4],
                                )
                            )
                        )

    # Pass 1: decode percent/hex/unicode escapes once and strip newly revealed ANSI.
    pass1_items = list(smap.items())
    if ("%" in v0 or "\\" in v0) and v0 not in smap:
        pass1_items.append((v0, None))
    heavy0 = bool(sig0 and sig0[0] and sig0[1] and sig0[2] and len(smap) > 8)

    for v, mode in pass1_items:
        sg0 = None
        add_f = v in both_sep
        std_m = bool(mode and mode[0] and not mode[1] and mode[3] and not mode[4])
        for idx, nxt in enumerate(_dec_outs(v)):
            cn = _clean(nxt)
            c = _fu(cn)
            yield from emit(c)
            if not _NEED_STRIP.search(nxt):
                if c != v and ("%" in c or "\\" in c) and (idx == 0 or mode is None) and c not in r1_seen:
                    r1_seen.add(c)
                    r1.append((c, None if mode is None else (mode[2], add_f, None)))
                continue
            sg = _ansi_sig(cn)
            if idx == 0:
                sg0 = sg
            if mode is None and not (only_invis0 and smap) and idx == 0 and c != v and ("%" in c or "\\" in c) and c not in r1_seen:
                r1_seen.add(c)
                r1.append((c, None))
            if mode is None:
                if (idx == 0 or sg != sg0) and not (only_invis0 and smap) and not (hi0 and len(sg[3]) > 12):
                    ms = [m for m in _strip_modes(cn, sg) if not (smap and m[4] and hi0 and len(sg[3]) > 7)]
                else:
                    ms = [(True, False, True, True, ""), (True, False, False, True, "")]
            elif hi0 and len(sg[3]) > 12 and not std_m:
                ms = [mode]
            elif idx == 0 or sg != sg0:
                small_sg = len(sg[3]) <= 7 and not hi0 and not heavy0
                ms = [
                    m for m in _strip_modes(cn, sg)
                    if (m[2] == mode[2] or (add_f and not m[2]) or (not mode[2] and m == (True, False, True, True, "")))
                    and (
                        (
                            not m[4]
                            and (
                                small_sg
                                or std_m
                                or (m[0] and m[3])
                                or (m[0] != mode[0]) + (m[1] != mode[1]) + (m[3] != mode[3]) <= 1
                            )
                        )
                        or (
                            m[4]
                            and (
                                (std_m and (not hi0 or len(sg[3]) <= 7))
                                or (small_sg and (m[0] or m[0] == mode[0] or sg[0]) and (not m[1] or m[1] == mode[1]))
                            )
                        )
                    )
                ] or [mode]
            else:
                ms = [mode]

            for m in ms:
                sc = _norm(_strip_ansi(cn, nested=m[0], bare_csi=m[1], sep=m[2], skip_strs=m[3], str_ab=m[4]))
                yield from emit(sc)
                if sc != v and ("%" in sc or "\\" in sc):
                    is_std = m[0] and not m[1] and m[3] and not m[4]
                    if (idx and sg == sg0) or (mode is not None and m != mode and not (is_std and not mode[1] and mode[3])):
                        d1 = _dec(sc, 1, False)
                        nd = _norm(d1)
                        if nd not in seen:
                            yield from emit(nd)
                            if _NEED_STRIP.search(d1):
                                cd1 = _clean(d1)
                                key1 = (cd1, m[2])
                                if key1 not in seen_d1:
                                    seen_d1.add(key1)
                                    sg1 = _ansi_sig(cd1)
                                    d1_modes = [(True, False, m[2], True, "")]
                                    if len(sg1[3]) <= 7 and not (hi0 and len(sg[3]) > 7) and not heavy0:
                                        if sg1[0] or sg1[2]:
                                            d1_modes.append((False, False, m[2], True, ""))
                                        if sg1[2]:
                                            d1_modes.append((True, False, m[2], False, ""))
                                            d1_modes.append((False, False, m[2], False, ""))
                                        if sg1[1]:
                                            d1_modes.append((True, True, m[2], True, ""))
                                            if sg1[0] or sg1[2]:
                                                d1_modes.append((False, True, m[2], True, ""))
                                        if sg1[3]:
                                            for sm in _strip_modes(cd1, sg1, False):
                                                if sm[4]:
                                                    d1_modes.append((sm[0], sm[1], m[2], sm[3], sm[4]))
                                    for dm in dict.fromkeys(d1_modes):
                                        yield from emit(_norm(_strip_ansi(cd1, nested=dm[0], bare_csi=dm[1], sep=dm[2], skip_strs=dm[3], str_ab=dm[4])))
                    elif ((mode is None and (not smap or is_std)) or m == mode or (is_std and not mode[1] and mode[3])) and sc not in r1_seen:
                        r1_seen.add(sc)
                        r1.append((sc, (m[2], add_f, m, mode is None and bool(smap) and len(sg[3]) > 4, not is_std)))

    # Round 2: second decoding layer for double-encoded payloads.
    for v, tag in r1:
        sg0 = None
        for idx, nxt in enumerate(_dec_outs(v)):
            cn = _clean(nxt)
            c = _fu(cn)
            yield from emit(c)
            if "%" in c or "\\" in c:
                yield from emit(_norm(_dec(c, 1, True)))
            if not _NEED_STRIP.search(nxt):
                continue
            sg = _ansi_sig(cn)
            if sg == sg0 and idx:
                continue
            if not idx:
                sg0 = sg
            if tag is None:
                ms = [m for m in _strip_modes(cn, sg) if not (hi0 and m[4] and len(sg[3]) > 7)]
            elif tag[2] is None:
                ms = [
                    m for m in _strip_modes(cn, sg)
                    if (m[2] == tag[0] or (tag[1] and not m[2])) and not (hi0 and m[4] and len(sg[3]) > 7)
                ]
            elif tag[3]:
                ms = [tag[2]]
            else:
                allow_nested_f = len(sg[3]) <= 7 and not (hi0 and len(sg[3]) > 7)
                base_ms = [tag[2], (True, False, tag[0], True, "")]
                if allow_nested_f and (sg[0] or sg[2]):
                    base_ms.append((False, False, tag[0], True, ""))
                if not tag[4] or (allow_nested_f and not hi0 and not (heavy0 and len(r1) > 12)):
                    if sg[1]:
                        base_ms.append((True, True, tag[0], True, ""))
                        if allow_nested_f and (sg[0] or sg[2]):
                            base_ms.append((False, True, tag[0], True, ""))
                    if sg[2]:
                        base_ms.append((True, False, tag[0], False, ""))
                        if allow_nested_f:
                            base_ms.append((False, False, tag[0], False, ""))
                    if sg[1] and sg[2]:
                        base_ms.append((True, True, tag[0], False, ""))
                        if allow_nested_f:
                            base_ms.append((False, True, tag[0], False, ""))
                    if allow_nested_f and sg[3]:
                        for sm in _strip_modes(cn, sg):
                            if sm[4] and (sm[2] == tag[0] or (tag[1] and not sm[2])):
                                base_ms.append(sm)
                ms = list(dict.fromkeys(base_ms))
            for m in ms:
                yield from emit(_norm(_strip_ansi(cn, nested=m[0], bare_csi=m[1], sep=m[2], skip_strs=m[3], str_ab=m[4])))


# ---------------------------------------------------------------------------
# Matching and public API
# ---------------------------------------------------------------------------

def _path_hit(t):
    if ":" not in t and "\\" not in t and "|" not in t and not _PATH_SLASH_FAST.search(t):
        return False
    n = len(t)
    cur = 0
    tail_end = -1
    while cur < n:
        m = PATH_START.search(t, cur)
        if m is None:
            return False
        if m.group("home") is not None:
            return True
        cur = m.end()
        if cur >= n or t[cur] != "\\":
            continue
        if cur >= tail_end:
            tail_end = _TOKEN_TAIL.match(t, cur, n).end()
        pos = cur
        hard_break = False
        esc_start = -1
        while pos < tail_end:
            if t[pos] != "\\":
                nxt_bs = t.find("\\", pos, tail_end)
                if nxt_bs == -1:
                    pos = tail_end
                    break
                pos = nxt_bs
            bs_start = pos
            bs_end = pos
            while bs_end < n and t[bs_end] == "\\":
                bs_end += 1
            if bs_end == n:
                pos = n
                hard_break = True
                break
            if bs_end <= pos + 2 and t[bs_end] == "/":
                pos = bs_end + 1
                continue
            if bs_end <= pos + 2 and (cm := _URL_CONT_ESC.match(t, bs_end)):
                pos = cm.end()
                continue
            if t[bs_end] in _URL_BOUNDARY_CHARS:
                if t[bs_end] in "nrtfv" and bs_end + 1 < n and t[bs_end + 1] in ":|":
                    if t[bs_end + 1] == "|":
                        win_end = _TOKEN_TAIL.match(t, bs_end + 2, n).end()
                        nxt_sc_w = _NEXT_SCHEME.search(t, bs_end + 2, win_end)
                        if nxt_sc_w:
                            win_end = nxt_sc_w.start("esc") if nxt_sc_w.group("esc") is not None else nxt_sc_w.start("sc")
                        if _MIXED_HOME.search(t, bs_start, win_end):
                            return True
                    break
                if t[bs_end] in "fF" and t[bs_end:bs_end + 5].lower() == "file:":
                    break
                pos = bs_end + 1
                hard_break = True
                if t[bs_end] in "nrtfv\"'":
                    esc_start = bs_start
                break
            if hm := _URL_HARD_HEX_ESC.match(t, bs_end):
                pos = hm.end()
                hard_break = True
                esc_start = bs_start
                break
            break
        if pos >= tail_end:
            cur = pos
            continue
        if hard_break:
            if _SCHEME_AT.match(t, pos):
                cur = esc_start if esc_start >= 0 else pos
                continue
            if (dp := _URL_DIFF_PFX_AT.match(t, pos)) and _SCHEME_AT.match(t, dp.end()):
                cur = dp.start("ansi") if dp.group("ansi") is not None else dp.end()
                continue
            nxt_sc = _NEXT_SCHEME.search(t, pos, tail_end)
            esc_pos = nxt_sc.start("esc") if (nxt_sc and nxt_sc.group("esc") is not None) else -1
            check_end = esc_pos if esc_pos >= 0 else (nxt_sc.start("sc") if nxt_sc else tail_end)
            if pos < check_end:
                if _MIXED_HOME.search(t, pos, check_end):
                    return True
                for pm in PATH_START.finditer(t, pos, check_end):
                    if pm.group("home") is not None:
                        return True
            if nxt_sc:
                if nxt_sc.group("ansi") is not None:
                    cur = nxt_sc.start("ansi")
                elif esc_pos >= 0 and nxt_sc.end("esc") == nxt_sc.start("sc"):
                    cur = esc_pos
                else:
                    cur = nxt_sc.start("sc")
            else:
                cur = max(pos, tail_end)
            continue
        nxt_sc = _NEXT_SCHEME.search(t, pos, tail_end)
        u_bound = (
            nxt_sc.start("esc")
            if (nxt_sc and nxt_sc.group("esc") is not None)
            else (nxt_sc.start("sc") if nxt_sc else tail_end)
        )
        g0 = m.group(0)
        sl = g0.find("/", g0.find("://") + 3)
        start = m.start() + sl if sl != -1 else m.end()
        if _MIXED_HOME.search(t, start, u_bound):
            return True
        for pm in PATH_START.finditer(t, pos, u_bound):
            if pm.group("home") is not None:
                return True
        scan_end = u_bound
        if scan_end < n and t[scan_end] == "|" and scan_end > pos and t[scan_end - 1].isalpha():
            pipe_end = _TOKEN_TAIL.match(t, scan_end + 1, n).end()
            nxt_sc_p = _NEXT_SCHEME.search(t, scan_end + 1, pipe_end)
            if nxt_sc_p:
                pipe_end = nxt_sc_p.start("esc") if nxt_sc_p.group("esc") is not None else nxt_sc_p.start("sc")
            if _MIXED_HOME.search(t, max(start, scan_end - 1), pipe_end):
                return True
            for pm in PATH_START.finditer(t, max(pos, scan_end - 1), pipe_end):
                if pm.group("home") is not None:
                    return True
            scan_end = pipe_end
        cur = max(cur + 1, scan_end)
    return False


@functools.lru_cache(maxsize=512)
def _match_chunk(t):
    if _path_hit(t):
        return True
    if "\\" not in t:
        return False
    sv = t.replace("\\/", "/") if "\\/" in t else t
    if sv != t and "@" in sv:
        sv = _FILE_USERINFO.sub(r"\1", sv)
    b = _BOUNDARY_ESC.sub(" ", sv)
    return b != t and _path_hit(b)


def _match_home(text, ok=None):
    tl = text.lower() if text.isascii() else text.casefold()
    if "users/" not in tl and "users\\" not in tl and "home/" not in tl and "home\\" not in tl:
        return False
    if not _HOME_HINT.search(text):
        return False
    if " " not in text:
        return _match_chunk(text)

    def chk(rx):
        last_hi = -1
        for hm in rx.finditer(text):
            if hm.start() < last_hi:
                continue
            lo = text.rfind(" ", 0, hm.start()) + 1
            hi = text.find(" ", hm.end())
            last_hi = len(text) if hi == -1 else hi
            if lo and ("\x1b" in text[max(0, lo - 16):lo] or "\x9b" in text[max(0, lo - 16):lo]):
                lo = max(0, text.rfind("\x1b", 0, lo), text.rfind("\x9b", 0, lo))
            ch = text[lo:None if hi == -1 else hi]
            if ok is not None and ch in ok:
                if hi == -1:
                    break
                continue
            if _match_chunk(ch):
                return True
            if ok is not None:
                ok.add(ch)
            if hi == -1:
                break
        return False

    if ("volumes/" in tl or "volumes\\" in tl) and chk(_VOL_HINT):
        return True
    if ("\x1b" in text or "\x9b" in text) and _CSI_SP.search(text):
        return chk(_HOME_HINT)
    ts = set(text.split(" "))
    if ok is not None:
        ts -= ok
    for tok in ts:
        if _HOME_HINT.search(tok) and _match_chunk(tok):
            return True
    if ok is not None:
        ok.update(ts)
    return False


def _kmatch(t):
    return (
        ("sk-" in t or "AKIA" in t or "gh" in t or "xox" in t or "AIza" in t or "-----BEGIN " in t)
        and bool(KEYS.search(t))
    )


def _is_plain_ascii(text):
    return (
        text.isascii()
        and "%" not in text
        and "\\" not in text
        and not CONTROL.search(text)
        and not ("@" in text and "file:" in text.lower())
    )


def has_home_path(text):
    ok = set()
    if _match_home(text, ok):
        return True
    if _is_plain_ascii(text):
        return False
    return any(_match_home(v, ok) for v in _normalize_views(text))


def _has_key(text):
    if _kmatch(text):
        return True
    if text.isascii() and "%" not in text and "\\" not in text and not CONTROL.search(text):
        return False
    return any(_kmatch(v) for v in _normalize_views(text))


def _has_obfuscated_key(text):
    if text.isascii() and "%" not in text and "\\" not in text and not CONTROL.search(text):
        return False
    raw_keys = [m.group(0) for m in KEYS.finditer(text)]
    if not raw_keys:
        return _has_key(text)
    if _has_key(KEYS.sub("[redacted]", text)):
        return True
    for v in _normalize_views(text):
        if _kmatch(v) and [m.group(0) for m in KEYS.finditer(v)] != raw_keys:
            return True
    return False


def shown(text, also="\\|`"):
    t = str(text)
    has_raw_k = _kmatch(t)
    sub = KEYS.sub("[redacted]", t) if has_raw_k else t
    hk = False
    obf_k = False
    for ln in t.split("\n"):
        ok = set()
        raw_ln_keys = [m.group(0) for m in KEYS.finditer(ln)] if has_raw_k else []
        ln_hk = bool(raw_ln_keys)
        ln_hh = _match_home(ln, ok)
        if ln_hh:
            return "[redacted home-directory path]"
        if not (ln.isascii() and "%" not in ln and "\\" not in ln and not CONTROL.search(ln) and not ("@" in ln and "file:" in ln.lower())):
            for v in _normalize_views(ln):
                if _match_home(v, ok):
                    return "[redacted home-directory path]"
                if _kmatch(v):
                    ln_hk = True
                    if raw_ln_keys and [m.group(0) for m in KEYS.finditer(v)] != raw_ln_keys:
                        obf_k = True
                    elif not raw_ln_keys:
                        obf_k = True
        hk |= ln_hk
    if sub != t:
        for ln in sub.split("\n"):
            if _match_home(ln, set()):
                return "[redacted home-directory path]"
    if obf_k or (sub != t and _has_key(sub)):
        return "[redacted]"
    if hk and not has_raw_k:
        return "[redacted]"
    out = []
    for c in sub:
        if c.isprintable() and c not in also and c not in "<>":
            out.append(c)
        else:
            o = ord(c)
            out.append(f"\\x{o:02x}" if o < 256 else f"\\u{o:04x}" if o < 65536 else f"\\U{o:08x}")
    return "".join(out).replace("##[", "#\\x23[")


def _scan_line(line):
    ok = set()
    hk = _kmatch(line)
    hh = _match_home(line, ok)
    if (hk and hh) or _is_plain_ascii(line):
        return hk, hh
    for v in _normalize_views(line):
        hk = hk or _kmatch(v)
        hh = hh or _match_home(v, ok)
        if hk and hh:
            break
    return hk, hh


def scan_text(label, text):
    found = []
    for i, ln in enumerate(text.split("\n"), 1):
        hk, hh = _scan_line(ln)
        if hk:
            found.append(f"key shape at {label}:{i}")
        if hh:
            found.append(f"home-directory path at {label}:{i} (use a relative path or an environment variable)")
    return found


def scan_change(tree, changes, messages=(), his=lambda path: False):
    """changes: (status, path); messages: commit messages; his(path): caller's WALL-FOUNDER check."""
    found = []
    for k, (status, path) in enumerate(changes, 1):
        if his(path):
            continue
        if CONTROL.search(path):
            found.append(f"control character in a path name (changed path {k} of {len(changes)})")
            continue
        safe = KEYS.sub("[redacted]", path)
        redacted = has_home_path(path) or _has_key(safe) or _has_obfuscated_key(path)
        label = f"changed path {k} of {len(changes)}" if redacted else safe
        found += scan_text(label if redacted else f"the name of {label!r}", path)
        if status[:1] == "D":
            continue
        try:
            full = os.path.join(tree, path)
            st = os.lstat(full)
            if stat.S_ISLNK(st.st_mode):
                target = os.readlink(full)
                if CONTROL.search(target):
                    found.append(f"control character in symlink target of {label}")
                else:
                    found += scan_text(f"symlink target of {label}", target)
            elif stat.S_ISREG(st.st_mode):
                with open(full, encoding="utf-8", errors="replace") as fh:
                    found += scan_text(label, fh.read())
        except OSError as exc:
            if not isinstance(exc, FileNotFoundError):
                found.append(f"unreadable changed path {k} of {len(changes)}")
    for k, message in enumerate(messages, 1):
        found += scan_text(f"commit message {k}", message)
    return found
