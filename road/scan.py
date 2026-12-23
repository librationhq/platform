#!/usr/bin/env python3
"""road/scan.py: O(N) scan for key shapes (#767), personal home paths (#762), and safe printing (#959).
Scans every changed path name and plain file/symlink target (never followed); control chars in names fail
without opening; findings never echo secrets or home paths. Caller-named `his` (WALL-FOUNDER) paths are
never opened, readlinked, stated, or tested. Standard library only; Python 3.12+."""
import functools, os, re, stat, unicodedata
from urllib.parse import unquote
_KEY_EXACT = r"sk-(?:proj|svcacct|service|admin)-(?:[A-Za-z0-9_-]{74}|[A-Za-z0-9_-]{58})T3BlbkFJ(?:[A-Za-z0-9_-]{74}|[A-Za-z0-9_-]{58})|sk-ant-(?:api03|admin01)-[A-Za-z0-9_-]{93}AA"
KEYS = re.compile(rf"AKIA[0-9A-Z]{{16}}|-----BEGIN [A-Z ]*PRIVATE KEY-----|gh[pousr]_[A-Za-z0-9]{{30,}}|xox[abpr]-[A-Za-z0-9-]{{10,}}|sk-[A-Za-z0-9]{{32,}}|AIza[0-9A-Za-z_-]{{35}}|(?:{_KEY_EXACT})(?![A-Za-z0-9_-])|sk-ant-oat01-[A-Za-z0-9_-]{{67,}}")  # OpenAI + Anthropic
_KEY_TAIL, _SK_PFX, CONTROL, _HOME_HINT = re.compile(rf"(?:{_KEY_EXACT})\Z"), re.compile(r"sk-(?:proj|svcacct|service|admin|ant)-"), re.compile(r"[\x00-\x1f\x7f]"), re.compile(r"(?i:users|home)[\\/]")
_NEED_STRIP = re.compile(r"[\x00-\x09\x0b-\x1f\x7f-\x9f\u00ad\u180b-\u180f\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufe00-\ufe0f\ufeff\U000e0100-\U000e01ef]|[^\x00-\x7f]")
_FILE_USERINFO, _HEX_ESC, _HEX_U1 = re.compile(r"(?i:(file:(?:/|\\(?!(?:x[0-9a-f]{2}|u[0-9a-f]{4}|u\{[0-9a-f]{1,6}\}|U[0-9a-f]{8}|N\{))){2,}+))(?:[^/\r\n\"'`<>\\\s@]*+@)++"), re.compile(r"\\(?:x([0-9A-Fa-f]{2})|u([0-9A-Fa-f]{4})|u\{([0-9A-Fa-f]{1,6})\}|U([0-9A-Fa-f]{8})|N\{([^{}\r\n]{1,128})\})"), re.compile(r"(?<!\\)\\(?:x([0-9A-Fa-f]{2})|u([0-9A-Fa-f]{4})|u\{([0-9A-Fa-f]{1,6})\}|U([0-9A-Fa-f]{8})|N\{([^{}\r\n]{1,128})\})")
_BOUNDARY_ESC, _TOKEN_TAIL = re.compile(r"\\[nrtfv](?=(?:[/\\]|(?i:file:)|[A-Za-z][:|]))"), re.compile(r"[^\s\"'`<>,;|()\[\]{}]*+")
_HOMOGLYPHS = str.maketrans({"\u2044": "/", "\u2215": "/", "\uff0f": "/", "\u29f8": "/", "\u2216": "\\", "\u29f9": "\\", "\uff3c": "\\", "\uff1a": ":"})
_ESC_STR, _C1_STR, _WS_CTRL, _HEX = {"P", "X", "^", "_"}, {"\x90", "\x98", "\x9e", "\x9f"}, "\t\r\x0b\x0c\x85", frozenset("0123456789abcdefABCDEF")
_STR_INTRO, _SI_RE, _BS_RUN, _CSI_OPEN, _CSI_NEST, _PCT_HEX = ("\x1b]", "\x1bP", "\x1bX", "\x1b^", "\x1b_", "\x90", "\x98", "\x9d", "\x9e", "\x9f"), re.compile(r"\x1b[\]PX^_]|[\x90\x98\x9d-\x9f]"), re.compile(r"\\{2,}"), re.compile(r"(?:\x1b\[|\x9b)[\x20-\x3f]*+(?![\x40-\x7e])|\x9b[\x40-\x7e]"), re.compile(r"(?:\x1b\[|\x9b)[\x20-\x3f]*+(?:[\x00-\x1f\x7f-\x9f]|[^\x00-\x7f])"), re.compile(r"%[0-9A-Fa-f]{2}")
_OSC_HDR, _OSC_END, _STR_END, _DCS_HDR, _OSC_AB, _STR_AB = re.compile(r"[0-9;]++"), re.compile(r"[\x07\x9c\x18\x1a]|\x1b\\"), re.compile(r"[\x9c\x18\x1a]|\x1b\\"), re.compile(r"[\x30-\x3f]*+[\x20-\x2f]*+[\x40-\x5b\x5d-\x7e]"), re.compile(r"[\x07\x9c\x18\x1a]|\x1b\\|(?=\x1b(?!\\)|[\x80-\x9f])"), re.compile(r"[\x9c\x18\x1a]|\x1b\\|(?=\x1b(?!\\)|[\x80-\x9f])")
_S, _ACCT, _U_ACCT, _H_ACCT, _PLAIN = r"[\\/]", r"\.*+[\w-]", r"(?!libration-ci(?![\w.-]))\.*+[\w-]", r"(?![nrt](?![\w.-]))\.*+[\w-]", re.compile(r"[\x21-\x24\x26-\x5b\x5d-\x7e]{8,}+")
_FH, _FHOST_SEG, _WSL_BAD = rf"(?:file:(?:{_S}{{2}}(?:(?:[a-z0-9._-]++|\[[0-9a-f:.]++\])(?::[0-9]++)?)?)?)", frozenset(("users", "home", "private", "var", "mnt", "cygdrive", "system", "volumes", "wsl.localhost", "wsl$", "?", ".", "??", "globalroot", "unc", "device")), frozenset(("private", "var", "mnt", "cygdrive", "system", "volumes"))
_CONT_DONE = re.compile(rf"(?i:\A(?:(?:{_FH}{_S}*+)?(?:{_S}{{2}}[?.]{_S}++)?[a-z][:|](?:\.?+{_S}*+)?users{_S}*+|{_FH}?{_S}++(?:users|home|private|var|mnt{_S}++[a-z]|cygdrive{_S}++[a-z]|system{_S}++volumes{_S}++data|volumes{_S}++[^/\s\\]++)(?:{_S}++(?:users|home))?{_S}*+|(?:file:)?{_S}{{2}}(?:(?:(?:\?\?|[?.]){_S}++)?(?:globalroot{_S}++(?:\?\?{_S}++)?)?(?:unc|device){_S}++[^/\s\\]++{_S}++users|wsl(?:\.localhost|\$){_S}++[^/\s\\]++{_S}++home|[^/\s\\]++{_S}++(?:users|home)){_S}*+|{_S}(?:(?:\?\?|[?.]){_S}++)?(?:globalroot{_S}++(?:\?\?{_S}++)?)?(?:unc|device){_S}++[^/\s\\]++{_S}++users{_S}*+|file:{_S}{{0,3}})\Z)")
_CONT_PART = re.compile(rf"(?i:\A(?:(?P<drv>(?:{_FH}{_S}*+)?(?:{_S}{{2}}[?.]{_S}++)?[a-z][:|](?:\.?+{_S}*+)?)|(?P<mnt>{_FH}?{_S}++(?:mnt|cygdrive){_S}*+)|(?P<sys>{_FH}?{_S}++system{_S}*+)|(?P<sv>{_FH}?{_S}++system{_S}++volumes{_S}*+)|(?P<vol>{_FH}?{_S}++volumes{_S}*+)|(?P<wsl>{_FH}?{_S}{{2}}wsl(?:\.localhost|\$){_S}*+)|(?P<wsld>{_FH}?{_S}{{2}}wsl(?:\.localhost|\$){_S}++[^/\s\\]++{_S}*+)|(?P<fhost>file:{_S}{{2}}(?:[a-z0-9._-]++|\[[0-9a-f:.]++\])(?::[0-9]++)?{_S}*+)|(?P<ntq>{_FH}?{_S}{{1,2}}(?:\?\?|[?.]){_S}*+)|(?P<ntg>{_FH}?{_S}{{1,2}}(?:(?:\?\?|[?.]){_S}++)?globalroot{_S}*+)|(?P<ntd>{_FH}?{_S}{{1,2}}(?:(?:\?\?|[?.]){_S}++)?(?:globalroot{_S}++(?:\?\?{_S}++)?)?(?:unc|device){_S}*+)|(?P<nts>{_FH}?{_S}{{1,2}}(?:(?:\?\?|[?.]){_S}++)?(?:globalroot{_S}++(?:\?\?{_S}++)?)?(?:unc|device){_S}++[^/\s\\]++{_S}*+)|(?P<unc>(?:file:)?{_S}{{2}}[^/\s\\]++{_S}*+))\Z)")
_WIN_USERS, _POSIX_HOME = rf"(?i:Users){_S}++{_ACCT}", rf"(?:Users/++{_U_ACCT}|Users\\++{_U_ACCT}|home/++{_ACCT}|home\\++{_H_ACCT})"
_URL_SKIP = r"(?<![/\w.+-])(?!(?i:file)://)[A-Za-z][A-Za-z0-9+.-]*+(?<!(?i:[^A-Za-z0-9]file))://[^\s\"'`<>\\,;|()\[\]{}]++"
_MNT_HOME = rf"(?:(?:(?i:private|System/++Volumes/++Data|var|Volumes/++[^/\r\n\"'`<>\\]++))/++{_POSIX_HOME}|(?i:mnt|cygdrive)/++[A-Za-z]{_S}++(?:{_POSIX_HOME}|{_WIN_USERS}))"
_NT_BODY = rf"(?:(?:\?\?|[?.]){_S}++)?(?:(?i:GLOBALROOT){_S}++(?:\?\?{_S}++)?)?(?:(?i:UNC)|(?i:Device)){_S}++[^/\s\"'`<>\\]++{_S}++{_WIN_USERS}"
_WSL_BODY, _UNC_BODY = rf"(?i:wsl(?:\.localhost|\$)){_S}++[^/\s\"'`<>\\]++{_S}++(?i:home)(?:/++{_ACCT}|\\++{_H_ACCT})", rf"[^/\s\"'`<>\\]++{_S}++(?:(?i:Users){_S}++{_U_ACCT}|(?i:home)(?:/++{_ACCT}|\\++{_H_ACCT}))"
_WIN_DRIVE = rf"(?:{_S}{{2}}[?.]{_S}++)?[A-Za-z][:|](?:{_S}++|\.{_S}++)?{_WIN_USERS}"
_MIXED_HOME, _FILE_TAIL = re.compile(rf"(?<![/\\]){_S}++(?:{_MNT_HOME}|{_POSIX_HOME})|(?<![/\\]){_S}{{2}}(?:{_NT_BODY}|{_WSL_BODY}|{_UNC_BODY})|{_S}{_WIN_DRIVE}"), rf"(?:{_MNT_HOME}|{_POSIX_HOME}|{_WIN_DRIVE}|{_NT_BODY}|{_WSL_BODY})"
_FILE_URI = rf"(?i:file:)(?:{_S}{{3,}}+(?:{_FILE_TAIL}|{_UNC_BODY})|{_S}{{2}}(?!{_S})(?:(?:(?:[A-Za-z0-9._-]++|\[[0-9A-Fa-f:.]++\])(?::[0-9]++)?{_S}++)?{_FILE_TAIL}|{_UNC_BODY})|{_S}(?!{_S}){_FILE_TAIL}|{_WIN_DRIVE})"
PATH_START = re.compile(rf"(?P<url>{_URL_SKIP})|(?P<home>(?<!\w){_FILE_URI}|(?<![\w.~-]){_WIN_DRIVE}|(?<![\w./\\~-])(?:/++(?:{_MNT_HOME}|{_POSIX_HOME})|{_S}{{1,2}}{_NT_BODY}|{_S}{{2}}(?:{_WSL_BODY}|{_UNC_BODY}))|{_S}(?:Users/++{_U_ACCT}|home/++{_ACCT})[^\s/\"'`<>\\]*+\\|\\(?:(?i:Users)\\++{_U_ACCT}|(?i:home)\\++{_H_ACCT}))")
def _is_invis(c, o): return o < 0x20 or o == 0x7F or 0x80 <= o <= 0x9F or (o >= 0xAD and (unicodedata.category(c) == "Cf" or 0xFE00 <= o <= 0xFE0F or 0xE0100 <= o <= 0xE01EF or 0x180B <= o <= 0x180F))
@functools.lru_cache(maxsize=512)
def _strip_ansi(text, *, nested=True, bare_csi=False, sep=True, skip_strs=True, kt=True, str_ab=0):
    """Single-pass O(N) stack stripper for CSI/OSC/DCS/ISO-2022/VT500/C0/C1/Cf/VS invisibles."""
    if (text.isascii() and not CONTROL.search(text)) or not _NEED_STRIP.search(text): return text
    out, n, i, csi, no_osc, no_str, last_esc, dk_i, dk_s, dk_c, tok_s = [], len(text), 0, 0, len(text), len(text), -999, 0, "", False, 0; sc = [(n, -1), (n, (n, -1)), (n, (n, -1))]
    def skip_str(pos, osc, upd=True):
        nonlocal no_osc, no_str
        if pos >= (no_osc if osc else no_str): return pos
        if (not nested or str_ab) and pos + 1 < n and text[pos] == "\x1b" and (text[pos + 1] in "]PX^_" if str_ab else text[pos + 1] != "\\"): return pos
        if str_ab:
            if not (sc[0][0] <= pos <= sc[0][1]): sc[0] = (pos, m.start() if (m := _SI_RE.search(text, pos)) else n)
            idx = 1 if osc else 2
            if not (sc[idx][0] <= pos <= sc[idx][1][0]): sc[idx] = (pos, m.span() if (m := (_OSC_END if osc else _STR_END).search(text, pos)) else (n, n))
            if (ep := sc[idx][1])[0] < n and sc[0][1] >= ep[0]: return ep[1]
        if m := ((_OSC_END if osc else _STR_END) if (nested and not str_ab) else (_OSC_AB if osc else _STR_AB)).search(text, pos): return m.end()
        if upd: no_osc, no_str = (min(no_osc, pos), no_str) if osc else (no_osc, min(no_str, pos))
        return pos
    def step_ctrl(pos, d, hdr):
        c, o = text[pos], ord(text[pos])
        if d:
            if c in "\x18\x1a": return pos + 1, 0
            if c == "\x1b" and pos + 1 < n and text[pos + 1] == "[": return pos + 2, d + 1 if nested else 1
            if c == "\x9b" and (bare_csi or (pos + 1 < n and 0x30 <= ord(text[pos + 1]) <= 0x3F)): return pos + 1, d + 1 if nested else 1
            if nested and skip_strs and ((c == "\x1b" and pos + 1 < n and ((nx := text[pos + 1]) == "]" or nx in _ESC_STR)) or c == "\x9d" or c in _C1_STR): return skip_str(pos + (2 if c == "\x1b" else 1), (nx == "]" if c == "\x1b" else c == "\x9d"), hdr), d
            if 0x40 <= o <= 0x7E: return pos + 1, d - 1
            if not nested and 0x80 <= o <= 0x9F and c not in "\x90\x98\x9b\x9d\x9e\x9f": return pos + 1, 0
            return (pos + 1, d) if (0x20 <= o <= 0x3F or (c not in "\x1b\x9b\n" and (nested or not (0x80 <= o <= 0x9F)) and _is_invis(c, o))) else (pos, 0)
        if c == "\x1b":
            if (nx := text[pos + 1] if pos + 1 < n else "") == "[": return pos + 2, 1
            if nx == "]" or nx in _ESC_STR: return (skip_str(pos + 2, nx == "]", hdr) if skip_strs else (str_hdr(pos + 2, nx == "P") if hdr else pos + 2)), 0
            if nx in "\\78cDEHM=>": return pos + 2, 0
            if pos + 2 < n and ((nx in "()*+-." and 0x30 <= ord(text[pos + 2]) <= 0x7E) or (nx == "/" and 0x40 <= ord(text[pos + 2]) <= 0x5F and (text[pos + 2] not in "USVPMC" or (pos + 3 < n and text[pos + 3] in "/\\"))) or (nx == "%" and text[pos + 2] in "@G") or (nx == "#" and text[pos + 2] in "34568") or (nx == "$" and text[pos + 2] in "@AB")): return pos + 3, 0
            return (pos + 4, 0) if pos + 3 < n and ((nx == "$" and text[pos + 2] in "()*+") or (nx == "%" and text[pos + 2] == "/")) and 0x30 <= ord(text[pos + 3]) <= 0x7E else (pos + 1, 0)
        if c == "\x9b": return (pos + 1, int(bare_csi or (pos + 1 < n and 0x30 <= ord(text[pos + 1]) <= 0x3F)))
        return ((skip_str(pos + 1, c == "\x9d", hdr) if skip_strs else (str_hdr(pos + 1, c == "\x90") if hdr else pos + 1)), 0) if (c == "\x9d" or c in _C1_STR) else ((pos + 1, 0) if (c not in _WS_CTRL and c != "\n" and _is_invis(c, o)) else None)
    def peek_vis(pos):
        v, j, d, esc = [], pos, 0, False
        while j < n and len(v) < 48:
            if not d and " " <= text[j] <= "~": ch = text[j]; j += 1
            elif (res := step_ctrl(j, d, False)) is not None: j, d = res; continue
            else: ch = text[j]; j += 1
            if ch in "%\\": esc = True
            if v and (ch in " \n\r\t" or ((ch == "/" or (ch == "\\" and v[0] in "/\\")) and not all(x in "/\\" for x in v))) and not (esc and "{" in v and "}" not in v): break
            v.append(ch)
            if not esc and ((len(v) == 14) if v[0] in "/\\" else (len(v) == 5 or (len(v) == 2 and (v[1] in ":|" or (v[1] not in "iI" if v[0] in "fF" else True))))): break
            elif esc and v[0] == "%" and ((lv := len(v)) in (2, 3, 4, 6, 9)):
                if (lv == 2 and v[1] not in _HEX) or (lv == 3 and v[2] not in _HEX): return ""
                if lv == 3 and (v[1] + v[2]).lower() in ("2f", "5c"): break
                if (lv == 4 and v[1] in "4567" and (v[1] + v[2]).lower() not in ("46", "66") and v[3] not in ":|%\\") or (lv == 6 and v[1] in "4567" and (v[1] + v[2]).lower() not in ("46", "66") and v[3] == "%" and v[4] in "234567" and (v[4] + v[5]).lower() not in ("25", "3a", "7c", "5c", "7f")) or (lv == 9 and "".join(v) == "%25%25%25"): return ""
        return "".join(v)
    def _dclean(s, bs=False): return _strip_ansi(s, sep=False, kt=False) if _NEED_STRIP.search(s := _clean(_dec(s, 3, True, bs)) if ("%" in s or "\\" in s) else _clean(s)) else s
    def _cur_tok(buf): return "".join(buf[tok_s:]) if len(buf) - tok_s <= 256 else ("file://" + td[td.rfind("@") + 1:] if _dclean("".join(buf[tok_s:tok_s + 48])).lower().startswith(("file://", "file:\\\\")) and "@" in (td := _dclean("".join(buf[-256:]).replace("\\/", "/"))) else "".join(buf[-256:]))
    def _is_cont(buf, nx, pos):
        tok = _cur_tok(buf)
        td = _strip_ansi(td, sep=False, kt=False) if _NEED_STRIP.search(td := _clean(_dec(tok.replace("\\/", "/"), 2, False, False)) if ("%" in tok or "\\" in tok) else tok) else td
        def chk(td):
            tl = _FILE_USERINFO.sub(r"\1", td.lower()) if ("@" in td and "file:" in td.lower()) else td.lower()
            if tl in ("/", "//", "\\", "\\\\"): return False if tl == "\\\\" else (nx == "/" and not (tl == "//" and peek_vis(pos).startswith("//"))) if tl[0] == "/" else (nx == "\\" and not peek_vis(pos).startswith("\\\\"))
            if _CONT_DONE.search(tl): return not (tl.rstrip("/\\").endswith(("users", "home")) and not td.rstrip("/\\").endswith(("Users", "home")) and not (len(tl) > 1 and tl[1] in ":|") and not (tl.startswith(("file://", "file:\\\\")) or (tl.startswith(("//", "\\\\")) and tl[2:3] not in "/\\") or tl.lstrip("/").startswith(("mnt/", "cygdrive/")) or (tl.startswith("file:") and len(tl) > 7 and tl[5] in "/\\" and tl[7] in ":|") or (tl.startswith("\\") and nx == "\\")))
            if not (m := _CONT_PART.search(tl)) or not (sr := _dclean(peek_vis(pos), False).lstrip("/\\").split("/", 1)[0].split("\\", 1)[0]): return False
            seg, g = sr.lower(), m.lastgroup
            if g in ("drv", "nts", "sys", "sv", "wsld"): return seg == ("users" if g in ("drv", "nts") else "volumes" if g == "sys" else "data" if g == "sv" else "home")
            if g in ("mnt", "vol", "wsl", "ntd"): return (len(seg) == 1 and seg.isalpha()) if g == "mnt" else (not (sr in ("Users", "home") or (nx == "\\" and seg in ("users", "home")))) if g == "vol" else (seg not in (_WSL_BAD if g == "wsl" else ("users", "home")))
            return (seg in (_FHOST_SEG if g == "fhost" else ("globalroot", "unc", "device")) or (len(seg) == 2 and seg[0].isalpha() and seg[1] in ":|")) if g in ("fhost", "ntq") else (seg in ("??", "unc", "device") if g == "ntg" else seg in ("users", "home"))
        return chk(td) or ("\\\\" in tok and chk(_clean(_dec(tok.replace("\\/", "/"), 2, False, True))))
    def needs_sep(buf, pos):
        if not buf or pos >= n or not ((prev := buf[-1]).isalnum() or prev in "_-.~/\\"): return False
        if (c := text[pos]) in "/\\": return not _is_cont(buf, c, pos)
        if c == "%" and pos + 2 < n and text[pos + 1] in _HEX and text[pos + 2] in _HEX:
            if (b := int(text[pos + 1:pos + 3], 16)) in (0x2F, 0x5C): return not _is_cont(buf, chr(b), pos)
            if (b < 0xC2 or b > 0xF4) and b != 0x25 and not (0x41 <= b <= 0x5A or 0x61 <= b <= 0x7A): return False
        if c == "%" or (c.isalpha() and (c in "fF" or (pos + 1 < n and (text[pos + 1] in ":|%\\" or ord(text[pos + 1]) < 32 or ord(text[pos + 1]) >= 127)))):
            if not (v := peek_vis(pos)): return False
            if (d := _dclean(v, True).lower()) and d[0] in "/\\": return not _is_cont(buf, d[0], pos)
            if d.startswith("file:"): return True
            if len(d) > 1 and d[0].isalpha() and d[1] in ":|": return not ((d[0] == "e" and (pre := _dclean("".join(buf[-160:]), True).lower()).endswith("fil") and (len(pre) == 3 or not pre[-4].isalpha())) or (d[1] == ":" and (ct := _dclean(_cur_tok(buf)).lower()).startswith(("file://", "file:\\\\")) and not any(ch in ct[7:].rsplit("@", 1)[-1] for ch in "/\\:")))
        return False
    def key_tail(buf, pos):
        nonlocal dk_i, dk_s, dk_c
        if not kt or (lo := len(buf)) < 108 or pos >= n or not ((c := text[pos]).isalnum() or c in "_-%\\"): return False
        if ((buf[-1] == "A" and buf[-2] == "A" and (buf[-108] == "s" or (lo >= 110 and buf[-110] == "s"))) or (lo >= 132 and ((buf[-66] == "T" and buf[-59] == "J") or (lo >= 148 and buf[-82] == "T" and buf[-75] == "J")))) and _KEY_TAIL.search("".join(buf[-167:])): return True
        if last_esc >= lo - 4096 and (buf[-1].isalnum() or buf[-1] in "_-}"):
            if lo - dk_i > 4096: dk_i, dk_s, dk_c = lo - 4096, "", False
            if _tail_pending(d := _dec(ch := "".join(buf[dk_i:lo]), 3, True)):
                if (pct := (d[-1] in "%\ufffd" or d[-2:-1] == "%")) and lo - dk_i > 48 or lo - dk_i > 160:
                    if (cut := dk_i + (_pct_cut(ch) if pct else (len(ch[:p].rstrip("\\")) if (p := ch.rfind("\\", max(0, len(ch) - 140))) > 0 else 0))) > dk_i: dk_s, dk_c = _dk_push(dk_s, _dec("".join(buf[dk_i:cut]), 3, True), dk_c); dk_i = cut
                return False
            dk_s, dk_c = _dk_push(dk_s, d, dk_c); dk_i, s = lo, dk_s
            if not dk_c: return bool(("T3BlbkFJ" in s or (s.endswith("AA") and "sk-ant-" in s)) and _KEY_TAIL.search(s))
            if len(s) < 108 or "s" not in (cs := _clean(s)) or "-" not in cs: return False
            sa_o = (0, 1) if (m1 := _SI_RE.search(cs)) and _SI_RE.search(cs, m1.end()) else (0,)
            return bool(any(_KEY_TAIL.search(_strip_ansi(cs, nested=nv, bare_csi=b, sep=False, skip_strs=k, kt=False, str_ab=sa)) for k in ((True, False) if any(x in cs for x in _STR_INTRO) else (True,)) for nv in (True, False) for b in ((False, True) if "\x9b" in cs else (False,)) for sa in (sa_o if k else (0,))))
        return False
    def str_hdr(pos, dcs):
        if dcs: return m.end() if (m := _DCS_HDR.match(text, pos)) and needs_sep(["x"], m.end()) else pos
        return m.end() if (m := _OSC_HDR.match(text, pos)) and text[m.end() - 1] != ";" and needs_sep(["x"], m.end()) else pos
    while i < n:
        c = text[i]
        if not csi and "!" <= c <= "~":
            if c not in "%\\" and not (out and (out[-1] == "%" or (len(out) >= 2 and out[-2] == "%"))) and (pm := _PLAIN.match(text, i)): out.extend(pm.group(0)); i = pm.end(); continue
            if c == "\\" or (c in _HEX and len(out) >= 2 and out[-2] == "%" and out[-1] in _HEX): last_esc = len(out)
            out.append(c); i += 1; continue
        if not csi and (c == " " or c in _WS_CTRL or c == "\n"): out.append(" " if c != "\n" else c); tok_s = len(out); i += 1; continue
        if (res := step_ctrl(i, csi, True)) is None: out.append(c); i += 1; continue
        if res == (i, 0): csi = 0; continue
        i, csi = res
        if not csi and ((sep and needs_sep(out, i)) or (kt and len(out) >= 108 and key_tail(out, i))): out.append(" "); tok_s = len(out)
    return "".join(out)
def _clean(text): return text if text.isascii() else unicodedata.normalize("NFKC", text).translate(_HOMOGLYPHS)
def _norm(s): return _FILE_USERINFO.sub(r"\1", s) if "@" in (s := _clean(s)) else s
def _decode_hex(m):
    if (hx := m.group(1) or m.group(2) or m.group(3) or m.group(4)) is not None: return chr(cp) if (0 <= (cp := int(hx, 16)) <= 0x10FFFF and not (0xD800 <= cp <= 0xDFFF)) else m.group(0)
    try: return unicodedata.lookup(m.group(5))
    except KeyError: return m.group(0)
def _dk_push(dk_s, d, dk_c):
    if dk_c and not _esc_open(d) and not _OSC_AB.search(d) and _NEED_STRIP.search(d): d = _strip_ansi(_clean(d), sep=False, skip_strs=True, kt=False)
    if (dk_c or not (len(d) == 1 and " " <= d <= "~")) and _NEED_STRIP.search(raw := dk_s + d):
        if not _esc_open(raw): return _strip_ansi(_clean(raw), sep=False, skip_strs=True, kt=False)[-384:], False
        if len(raw) > 384:
            if ms := [m.start() for m in _SK_PFX.finditer(raw)]:
                s0, sl = ms[0], ms[-1]
                if sl > 0 and sl == s0 and len(raw) - sl <= 384: return raw[sl:], True
                if (op := max(((q + len(x)) for x in _STR_INTRO if (q := raw.rfind(x)) > s0 and not (_OSC_AB if x in ("\x1b]", "\x9d") else _STR_AB).search(raw, q + len(x))), default=0)) and op - s0 <= 384: return raw[s0:op], True
            return (c1, False) if "sk-" in (c1 := _strip_ansi(cl := _clean(raw), nested=False, sep=False, skip_strs=True, kt=False)[-384:]) else (_strip_ansi(cl, nested=True, sep=False, skip_strs=True, kt=False)[-384:], False)
        return raw, True
    return (dk_s + d)[-384:], False
def _esc_open(s): return bool(_CSI_OPEN.search(s)) or any((q := s.rfind(x)) != -1 and not (_OSC_END if x in ("\x1b]", "\x9d") else _STR_END).search(s, q + len(x)) for x in _STR_INTRO) or ((p := s.rfind("\x1b")) != -1 and (p == len(s) - 1 or (s[p + 1] in "()*+-./%$#" and (p == len(s) - 2 or (s[p + 1] in "$%" and p == len(s) - 3 and s[p + 2] in "()*+/")))))
def _pct_cut(ch):
    k = len(ch)
    for _ in range(4):
        if (q := ch.rfind("%", max(0, k - 9), k)) == -1: break
        k = q
        if ch[q + 1:q + 2] not in "289abAB": break
    return k if k < len(ch) else max(0, len(ch) - 24)
def _tail_pending(d): return bool(d) and (d[-1] in "%\\\ufffd" or (d[-2:-1] == "%" and d[-1] in _HEX) or ((p := d.rfind("\\", max(0, len(d) - 131))) != -1 and (((t := d[p + 1:])[0] == "x" and len(t) < 3) or (t[0] == "u" and (len(t) < 5 or (t[:2] == "u{" and "}" not in t and len(t) < 9))) or (t[0] == "U" and len(t) < 9) or (t[0] == "N" and (len(t) == 1 or (t[:2] == "N{" and "}" not in t and "{" not in t[2:]))))))
def _dec(s, r=2, flat=False, bs=True):
    if len(s) == 3 and s[0] == "%" and s[1] in _HEX and s[2] in _HEX and (b := int(s[1:], 16)) < 0x80: return chr(b)
    for _ in range(r):
        t = unquote(s) if ("%" in s and _PCT_HEX.search(s)) else s
        if bs and "\\\\" in t: t = _BS_RUN.sub(r"\\", t) if flat else t.replace("\\\\", "\\")
        if (t := _HEX_ESC.sub(_decode_hex, t) if "\\" in t else t) == s: break
        s = t
    return s
def _ansi_sig(text): return (bool(_CSI_NEST.search(text)), "\x9b" in text, hs := any(x in text for x in _STR_INTRO), bool(hs and _OSC_END.search(text) and (m1 := _SI_RE.search(text)) and _SI_RE.search(text, m1.end())))
def _strip_modes(text, sig=None):
    e, c1, hs, sa = sig or _ansi_sig(text); seps = (True, False) if any(ch in (text.replace("\x1b\\", "") if "\x1b\\" in text else text) for ch in "/\\%:|") else (False,)
    return [(n, b, s, k, 0) for k in ((True, False) if hs else (True,)) for n, b in [(True, False)] + [(False, False)] * (e or (k and hs)) + [(True, True)] * c1 + [(False, True)] * (c1 and (e or (k and hs))) for s in seps] + [(n, b, s, True, 1) for n in ((True, False) if e else (True,)) for b in ((False, True) if c1 else (False,)) for s in seps] * sa
def _normalize_views(text):
    seen, expanded, smap = {text}, set(), {}
    def emit(s):
        if s not in seen: seen.add(s); yield s
        if "\\" in s:
            sv = _FILE_USERINFO.sub(r"\1", sv) if "@" in (sv := s.replace("\\/", "/") if "\\/" in s else "") else sv
            for b in (_BOUNDARY_ESC.sub(" ", s), *((sv, _BOUNDARY_ESC.sub(" ", sv)) if sv else ())):
                if b not in seen: seen.add(b); yield b
    cleaned, frontier = _clean(text), []; yield from emit(cleaned); v0 = _norm(cleaned); yield from emit(v0)
    if "%" in v0 or "\\" in v0: frontier.append((v0, None, -1))
    m0 = _strip_modes(cleaned, sig0 := _ansi_sig(cleaned))
    for m in m0:
        s = _strip_ansi(cleaned, nested=m[0], bare_csi=m[1], sep=m[2], skip_strs=m[3], str_ab=m[4]); yield from emit(s); vs = _norm(s); yield from emit(vs)
        if ("%" in vs or "\\" in vs) and vs not in smap: smap[vs] = m; frontier.append((vs, m, -1))
    lost = set(m0) - set(smap.values()); seen_sigs = {(False, sig0)} if not lost else set()
    lc1, ln0, lks, lsa, lsp = not sig0[1] or any(x[1] for x in lost), not sig0[0] or any(not x[0] for x in lost), not sig0[2] or any(not x[3] for x in lost), not sig0[3] or any(x[4] for x in lost), any(not x[2] for x in lost)
    for r in range(2):
        nxt_front = []
        for v, mode, lane in frontier:
            if (v, mode) in expanded or ("%" not in v and "\\" not in v): continue
            expanded.add((v, mode)); raw = unquote(v) if ("%" in v and _PCT_HEX.search(v)) else v; u1 = _HEX_U1.sub(_decode_hex, raw) if "\\" in raw else raw
            outs = [(u1, 0)] + (([(u2, 1)] if lane != 2 and (u2 := _HEX_ESC.sub(_decode_hex, raw.replace("\\\\", "\\"))) != u1 else []) + ([(u3, 2)] if lane <= 0 and "\\\\\\" in raw and (u3 := _dec(raw, 1, True)) not in (u1, u2) else []) if "\\\\" in raw else [])
            for nxt, ol in outs:
                c = _norm(nxt); yield from emit(c)
                if r and ("%" in c or "\\" in c): yield from emit(_norm(_dec(c, 1, True)))
                if not r and c != v and ("%" in c or "\\" in c) and (mode is None or not _NEED_STRIP.search(nxt)): nxt_front.append((c, mode, ol))
                if not _NEED_STRIP.search(nxt): continue
                cn = _clean(nxt); sk = (mode is None, sg := _ansi_sig(cn))
                if sk not in seen_sigs: seen_sigs.add(sk); ms = _strip_modes(cn, sg)
                else:
                    um = mode or (True, False, True, True, 0)
                    ms = [um] if mode is None else [(nv, bv, pv, kv, sv) for nv in ((um[0], False) if um[0] and any(sg[:3]) and ln0 else (um[0],)) for bv in ((um[1], True) if not um[1] and sg[1] and lc1 else (um[1],)) for pv in ((um[2], False) if um[2] and lsp and any(ch in cn for ch in "/\\%:|") else (um[2],)) for kv, sv in ([(um[3], um[4])] + ([(False, 0)] if um[3] and sg[2] and lks else []) + ([(True, 1)] if not um[4] and sg[3] and lsa else []))]
                for m in ms:
                    sc = _norm(_strip_ansi(cn, nested=m[0], bare_csi=m[1], sep=m[2], skip_strs=m[3], str_ab=m[4])); yield from emit(sc)
                    if not r and sc != v and ("%" in sc or "\\" in sc): nxt_front.append((sc, m, ol))
        if not (frontier := nxt_front): break
def _match_home(text):
    if not _HOME_HINT.search(text): return False
    ms = list(PATH_START.finditer(text))
    for idx, m in enumerate(ms):
        if m.group("home") is not None or (m.end() < len(text) and text[m.end()] == "\\" and _MIXED_HOME.search(text[m.start() + sl if (sl := m.group(0).find("/", m.group(0).find("://") + 3)) != -1 else m.end():_TOKEN_TAIL.match(text, m.end(), ms[idx + 1].start() if idx + 1 < len(ms) else len(text)).end()])): return True
    return False
def has_home_path(text): return _match_home(text) or (not (text.isascii() and "%" not in text and "\\" not in text and not CONTROL.search(text) and not ("@" in text and "file:" in text.lower())) and any(_match_home(v) for v in _normalize_views(text)))
def _has_key(text): return bool(KEYS.search(text)) or (not (text.isascii() and "%" not in text and "\\" not in text and not CONTROL.search(text)) and any(KEYS.search(v) for v in _normalize_views(text)))
def shown(text, also="\\|`"):
    if has_home_path(text := str(text)): return "[redacted home-directory path]"
    return "[redacted]" if _has_key(text := KEYS.sub("[redacted]", text) if KEYS.search(text) else text) else "".join(c if c.isprintable() and c not in also and c not in "<>" else f"\\x{ord(c):02x}" if ord(c) < 256 else f"\\u{ord(c):04x}" if ord(c) < 65536 else f"\\U{ord(c):08x}" for c in text).replace("##[", "#\\x23[")
def _scan_line(line):
    hk, hh = bool(KEYS.search(line)), _match_home(line)
    if (hk and hh) or (line.isascii() and "%" not in line and "\\" not in line and not CONTROL.search(line) and not ("@" in line and "file:" in line.lower())): return hk, hh
    for v in _normalize_views(line):
        hk, hh = hk or bool(KEYS.search(v)), hh or _match_home(v)
        if hk and hh: break
    return hk, hh
def scan_text(label, text):
    """-> findings for key shapes and personal home-directory paths; matched spans are never shown."""
    return [m for i, ln in enumerate(text.split("\n"), 1) for hk, hh in (_scan_line(ln),) for m in (([f"key shape at {label}:{i}"] if hk else []) + ([f"home-directory path at {label}:{i} (use a relative path or an environment variable)"] if hh else []))]
def scan_change(tree, changes, messages=(), his=lambda path: False):
    """changes: (status, path); messages: commit messages; his(path): caller's WALL-FOUNDER check."""
    found = []
    for k, (status, path) in enumerate(changes, 1):
        if his(path): continue
        if CONTROL.search(path): found.append(f"control character in a path name (changed path {k} of {len(changes)})"); continue
        label = f"changed path {k} of {len(changes)}" if (redacted := has_home_path(path) or _has_key(safe := KEYS.sub("[redacted]", path))) else safe
        found += scan_text(label if redacted else f"the name of {label!r}", path)
        if status[:1] == "D": continue
        try:
            if stat.S_ISLNK((st := os.lstat(full := os.path.join(tree, path))).st_mode): found += ([f"control character in symlink target of {label}"] if CONTROL.search(target := os.readlink(full)) else scan_text(f"symlink target of {label}", target))
            elif stat.S_ISREG(st.st_mode):
                with open(full, encoding="utf-8", errors="replace") as fh: found += scan_text(label, fh.read())
        except FileNotFoundError: continue
        except OSError: found.append(f"unreadable changed path {k} of {len(changes)}")
    return found + [f for k, message in enumerate(messages, 1) for f in scan_text(f"commit message {k}", message)]
