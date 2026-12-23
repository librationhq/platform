#!/usr/bin/env python3
"""road/scan.py: O(N) scan for key shapes (#767), personal home paths (#762), and safe printing (#959).
Scans every changed path name and plain file/symlink target (never followed); control chars in names fail
without opening; findings never echo secrets or home paths. Caller-named `his` (WALL-FOUNDER) paths are
never opened, readlinked, stated, or tested. Standard library only; Python 3.12+."""
import functools, os, re, stat, unicodedata
from urllib.parse import unquote
_KEY_EXACT = r"sk-(?:proj|svcacct|service|admin)-(?:[A-Za-z0-9_-]{74}|[A-Za-z0-9_-]{58})T3BlbkFJ(?:[A-Za-z0-9_-]{74}|[A-Za-z0-9_-]{58})|sk-ant-(?:api03|admin01)-[A-Za-z0-9_-]{93}AA"
KEYS = re.compile(rf"AKIA[0-9A-Z]{{16}}|-----BEGIN [A-Z ]*PRIVATE KEY-----|gh[pousr]_[A-Za-z0-9]{{30,}}|xox[abpr]-[A-Za-z0-9-]{{10,}}|sk-[A-Za-z0-9]{{32,}}|AIza[0-9A-Za-z_-]{{35}}|(?:{_KEY_EXACT})(?![A-Za-z0-9_-])|sk-ant-oat01-[A-Za-z0-9_-]{{67,}}")  # OpenAI + Anthropic
_KEY_TAIL, CONTROL, _HOME_HINT = re.compile(rf"(?:{_KEY_EXACT})\Z"), re.compile(r"[\x00-\x1f\x7f]"), re.compile(r"(?i:users|home)")
_NEED_STRIP = re.compile(r"[\x00-\x09\x0b-\x1f\x7f-\x9f\u00ad\u180b-\u180f\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufe00-\ufe0f\ufeff\U000e0100-\U000e01ef]|[^\x00-\x7f]")
_FILE_USERINFO, _HEX_ESC = re.compile(r"(?i:(file:[\\/]{2,}+))(?:[^/\r\n\"'`<>\\\s@]++@)++"), re.compile(r"\\(?:x([0-9A-Fa-f]{2})|u([0-9A-Fa-f]{4})|u\{([0-9A-Fa-f]{1,6})\}|U([0-9A-Fa-f]{8})|N\{([^{}\r\n]{1,128})\})")
_BOUNDARY_ESC, _TOKEN_TAIL = re.compile(r"\\[nrtfv](?=(?:[/\\]|(?i:file:)|[A-Za-z][:|]))"), re.compile(r"[^\s\"'`<>,;|()\[\]{}]*+")
_HOMOGLYPHS = str.maketrans({"\u2044": "/", "\u2215": "/", "\uff0f": "/", "\u29f8": "/", "\u2216": "\\", "\u29f9": "\\", "\uff3c": "\\", "\uff1a": ":"})
_ESC_STR, _C1_STR, _WS_CTRL, _HEX = {"P", "X", "^", "_"}, {"\x90", "\x98", "\x9e", "\x9f"}, "\t\r\x0b\x0c\x85", frozenset("0123456789abcdefABCDEF")
_STR_INTRO, _BS_RUN, _CSI_OPEN, _PCT_HEX = ("\x1b]", "\x1bP", "\x1bX", "\x1b^", "\x1b_", "\x90", "\x98", "\x9d", "\x9e", "\x9f"), re.compile(r"\\{2,}"), re.compile(r"(?:\x1b\[|\x9b)[\x20-\x3f]*+(?![\x40-\x7e])"), re.compile(r"%[0-9A-Fa-f]{2}")
_OSC_END, _STR_END, _DCS_HDR, _OSC_AB, _STR_AB = re.compile(r"[\x07\x9c\x18\x1a]|\x1b\\"), re.compile(r"[\x9c\x18\x1a]|\x1b\\"), re.compile(r"[\x30-\x3f]*+[\x20-\x2f]*+[\x40-\x5b\x5d-\x7e]"), re.compile(r"[\x07\x9c\x18\x1a]|\x1b\\|(?=\x1b(?!\\)|[\x80-\x9f])"), re.compile(r"[\x9c\x18\x1a]|\x1b\\|(?=\x1b(?!\\)|[\x80-\x9f])")
_S, _ACCT, _U_ACCT, _H_ACCT = r"[\\/]", r"\.*+[\w-]", r"(?!libration-ci(?![\w.-]))\.*+[\w-]", r"(?![nrt](?![\w.-]))\.*+[\w-]"
_CONT_WORDS = ("users", "home", "private", "var", "mnt", "cygdrive", "system", "volumes", "wsl", "unc", "device", "file:", ":", "|")
_CONT_PATH = re.compile(rf"(?i:\A(?:[a-z][:|](?:\.|(?:\.?+{_S}*+)?(?:users|home)?){_S}*+|(?:file:(?:{_S}{{2}}(?:(?:[a-z0-9._-]++|\[[0-9a-f:.]++\])(?::[0-9]++)?)?)?)?{_S}++(?:users|home|private|var|mnt(?:{_S}++[a-z])?|cygdrive(?:{_S}++[a-z])?|system(?:{_S}++volumes(?:{_S}++data)?)?|volumes(?:{_S}++[^/\s\\]++)?|wsl(?:\.localhost|\$)(?:{_S}++[^/\s\\]++)?)(?:{_S}++(?:users|home))?{_S}*+|(?:file:)?{_S}{{2}}(?:(?:\?\?|[?.]){_S}++(?:globalroot{_S}++(?:\?\?{_S}++)?)?(?:unc|device){_S}++)?[^/\s\\]++{_S}++(?:users|home){_S}*+|file:{_S}{{0,3}})\Z)")
_WIN_USERS, _POSIX_HOME = rf"(?i:Users){_S}++{_ACCT}", rf"(?:Users/++{_U_ACCT}|Users\\++{_U_ACCT}|home/++{_ACCT}|home\\++{_H_ACCT})"
_URL_SKIP = r"(?<![/\w.+-])(?!(?i:file)://)[A-Za-z][A-Za-z0-9+.-]*+(?<!(?i:[^A-Za-z0-9]file))://[^\s\"'`<>\\,;|()\[\]{}]++"
_MNT_HOME = rf"(?:(?:(?i:private|System/++Volumes/++Data|var|Volumes/++[^/\r\n\"'`<>\\]++))/++{_POSIX_HOME}|(?i:mnt|cygdrive)/++[A-Za-z]{_S}++(?:{_POSIX_HOME}|{_WIN_USERS}))"
_NT_BODY = rf"(?:(?:\?\?|[?.]){_S}++)?(?:(?i:GLOBALROOT){_S}++(?:\?\?{_S}++)?)?(?:(?i:UNC)|(?i:Device)){_S}++[^/\r\n\"'`<>\\]++{_S}++{_WIN_USERS}"
_WSL_BODY, _UNC_BODY = rf"(?i:wsl(?:\.localhost|\$)){_S}++[^/\r\n\"'`<>\\]++{_S}++(?i:home)(?:/++{_ACCT}|\\++{_H_ACCT})", rf"[^/\r\n\"'`<>\\]++{_S}++(?:(?i:Users){_S}++{_U_ACCT}|(?i:home)(?:/++{_ACCT}|\\++{_H_ACCT}))"
_WIN_DRIVE = rf"(?:{_S}{{2}}[?.]{_S}++)?[A-Za-z][:|](?:{_S}++|\.{_S}++)?{_WIN_USERS}"
_MIXED_HOME, _FILE_TAIL = re.compile(rf"(?<![/\\]){_S}++(?:{_MNT_HOME}|{_POSIX_HOME})|(?<![/\\]){_S}{{2}}(?:{_NT_BODY}|{_WSL_BODY}|{_UNC_BODY})|{_S}{_WIN_DRIVE}"), rf"(?:{_MNT_HOME}|{_POSIX_HOME}|{_WIN_DRIVE}|{_NT_BODY}|{_WSL_BODY})"
_FILE_URI = rf"(?i:file:)(?:{_S}{{3,}}+(?:{_FILE_TAIL}|{_UNC_BODY})|{_S}{{2}}(?!{_S})(?:(?:(?:[A-Za-z0-9._-]++|\[[0-9A-Fa-f:.]++\])(?::[0-9]++)?{_S}++)?{_FILE_TAIL}|{_UNC_BODY})|{_S}(?!{_S}){_FILE_TAIL}|{_WIN_DRIVE})"
PATH_START = re.compile(rf"(?P<url>{_URL_SKIP})|(?P<home>(?<!\w){_FILE_URI}|(?<![\w.~-]){_WIN_DRIVE}|(?<![\w./\\~-])(?:/++(?:{_MNT_HOME}|{_POSIX_HOME})|{_S}{{1,2}}{_NT_BODY}|{_S}{{2}}(?:{_WSL_BODY}|{_UNC_BODY}))|{_S}(?:Users/++{_U_ACCT}|home/++{_ACCT})[^\s/\"'`<>\\]*+\\|\\(?:(?i:Users)\\++{_U_ACCT}|(?i:home)\\++{_H_ACCT}))")
def _is_invis(c, o): return o < 0x20 or o == 0x7F or 0x80 <= o <= 0x9F or (o >= 0xAD and (unicodedata.category(c) == "Cf" or 0xFE00 <= o <= 0xFE0F or 0xE0100 <= o <= 0xE01EF or 0x180B <= o <= 0x180F))
@functools.lru_cache(maxsize=512)
def _strip_ansi(text, *, nested=True, bare_csi=False, sep=True, skip_strs=True, kt=True):
    """Single-pass O(N) stack stripper for CSI/OSC/DCS/ISO-2022/VT500/C0/C1/Cf/VS invisibles."""
    if (text.isascii() and not CONTROL.search(text)) or not _NEED_STRIP.search(text): return text
    out, n, i, csi, no_osc, no_str, last_esc, dk_i, dk_s, dk_c = [], len(text), 0, 0, len(text), len(text), -999, 0, "", False
    kt_win = 2400 if ("\\N{" in text or "\\U" in text) else 1200 if ("\\u" in text or "%25" in text) else 700
    def skip_str(pos, osc):
        nonlocal no_osc, no_str
        if pos >= (no_osc if osc else no_str): return pos
        pat = (_OSC_END if osc else _STR_END) if nested else (_OSC_AB if osc else _STR_AB)
        if m := pat.search(text, pos): return m.end()
        no_osc, no_str = (min(no_osc, pos), no_str) if osc else (no_osc, min(no_str, pos))
        return pos
    def step_ctrl(pos, d, hdr):
        c, o = text[pos], ord(text[pos])
        if d:
            if c in "\x18\x1a": return pos + 1, 0
            if c == "\x1b" and pos + 1 < n and text[pos + 1] == "[": return pos + 2, d + 1 if nested else 1
            if c == "\x9b" and (bare_csi or (pos + 1 < n and 0x30 <= ord(text[pos + 1]) <= 0x3F)): return pos + 1, d + 1 if nested else 1
            if nested and skip_strs and ((c == "\x1b" and pos + 1 < n and ((nx := text[pos + 1]) == "]" or nx in _ESC_STR)) or c == "\x9d" or c in _C1_STR):
                return skip_str(pos + (2 if c == "\x1b" else 1), (nx == "]" if c == "\x1b" else c == "\x9d")), d
            if 0x40 <= o <= 0x7E: return pos + 1, d - 1
            if not nested and 0x80 <= o <= 0x9F and c not in "\x90\x98\x9b\x9d\x9e\x9f": return pos + 1, 0
            return (pos + 1, d) if (0x20 <= o <= 0x3F or (c not in "\x1b\x9b\n" and (nested or not (0x80 <= o <= 0x9F)) and _is_invis(c, o))) else (pos, 0)
        if c == "\x1b":
            nx = text[pos + 1] if pos + 1 < n else ""
            if nx == "[": return pos + 2, 1
            if nx == "]" or nx in _ESC_STR: return (skip_str(pos + 2, nx == "]") if skip_strs else (str_hdr(pos + 2, nx == "P") if hdr else pos + 2)), 0
            if nx in "\\78cDEHM=>": return pos + 2, 0
            if pos + 2 < n and ((nx in "()*+-." and 0x30 <= ord(text[pos + 2]) <= 0x7E) or (nx == "/" and 0x40 <= ord(text[pos + 2]) <= 0x5F and (text[pos + 2] not in "USVPMC" or (pos + 3 < n and text[pos + 3] in "/\\"))) or (nx == "%" and text[pos + 2] in "@G") or (nx == "#" and text[pos + 2] in "34568") or (nx == "$" and text[pos + 2] in "@AB")): return pos + 3, 0
            if pos + 3 < n and ((nx == "$" and text[pos + 2] in "()*+") or (nx == "%" and text[pos + 2] == "/")) and 0x30 <= ord(text[pos + 3]) <= 0x7E: return pos + 4, 0
            return pos + 1, 0
        if c == "\x9b": return (pos + 1, 1) if (bare_csi or (pos + 1 < n and 0x30 <= ord(text[pos + 1]) <= 0x3F)) else (pos + 1, 0)
        if c == "\x9d" or c in _C1_STR: return (skip_str(pos + 1, c == "\x9d") if skip_strs else (str_hdr(pos + 1, c == "\x90") if hdr else pos + 1)), 0
        return (pos + 1, 0) if (c not in _WS_CTRL and c != "\n" and _is_invis(c, o)) else None
    def peek_vis(pos):
        v, j, d, esc = [], pos, 0, False
        while j < n and len(v) < 48:
            if not d and " " <= text[j] <= "~": ch = text[j]; j += 1
            elif (res := step_ctrl(j, d, False)) is not None: j, d = res; continue
            else: ch = text[j]; j += 1
            if ch in "%\\": esc = True
            if v and (ch in " \n\r\t" or (ch == "/" and not (len(v) == 1 and v[0] == "/"))) and not (esc and "{" in v and "}" not in v): break
            v.append(ch)
            if not esc:
                if v[0] in "/\\":
                    if len(v) == 6 or (len(v) > 2 and v[-1] in "/\\"): break
                elif len(v) == 5 or (len(v) == 2 and (v[1] in ":|" or (v[1] not in "iI" if v[0] in "fF" else True))): break
            elif v[0] == "%" and ((lv := len(v)) in (2, 3, 4, 6, 9)):
                if (lv == 2 and v[1] not in _HEX) or (lv == 3 and v[2] not in _HEX): return ""
                if lv == 3 and (v[1] + v[2]).lower() in ("2f", "5c"): break
                if (lv == 4 and v[1] in "4567" and (v[1] + v[2]).lower() not in ("46", "66") and v[3] not in ":|%\\") or (lv == 6 and v[1] in "4567" and (v[1] + v[2]).lower() not in ("46", "66") and v[3] == "%" and v[4] in "01234567" and (v[4] + v[5]).lower() not in ("25", "3a", "7c", "5c")) or (lv == 9 and "".join(v) == "%25%25%25"): return ""
        return "".join(v)
    def _is_cont(buf, nx):
        k, lim = len(buf) - 1, max(0, len(buf) - 256)
        while k >= lim and buf[k] not in " \n": k -= 1
        td = _clean(_dec(tok.replace("\\/", "/"), 2)) if ("%" in (tok := "".join(buf[k + 1:])) or "\\" in tok) else tok
        tl = _FILE_USERINFO.sub(r"\1", td.lower()) if ("@" in td and "file:" in td.lower()) else td.lower()
        if tl in ("/", "\\", "//", "\\\\"): return True
        if not (any(w in tl for w in _CONT_WORDS) and _CONT_PATH.search(tl)): return False
        return not (tl.rstrip("/\\").endswith(("users", "home")) and not td.rstrip("/\\").endswith(("Users", "home")) and not (len(tl) > 1 and tl[1] in ":|") and not (tl.startswith(("file://", "file:\\\\")) or (tl.startswith(("//", "\\\\")) and tl[2:3] not in "/\\") or tl.lstrip("/").startswith(("mnt/", "cygdrive/")) or (tl.startswith("file:") and len(tl) > 7 and tl[5] in "/\\" and tl[7] in ":|") or (tl.startswith("\\") and nx == "\\")))
    def needs_sep(buf, pos):
        if not buf or pos >= n or not ((prev := buf[-1]).isalnum() or prev in "_-.~/\\"): return False
        c = text[pos]
        if c in "/\\": return not _is_cont(buf, c)
        if c == "%" and pos + 2 < n and text[pos + 1] in _HEX and text[pos + 2] in _HEX:
            if (b := int(text[pos + 1:pos + 3], 16)) in (0x2F, 0x5C): return not _is_cont(buf, chr(b))
            if (b < 0xC2 or b > 0xF4) and b != 0x25 and not (0x41 <= b <= 0x5A or 0x61 <= b <= 0x7A): return False
        if c == "%" or (c.isalpha() and (c in "fF" or (pos + 1 < n and (text[pos + 1] in ":|%\\" or ord(text[pos + 1]) < 32 or ord(text[pos + 1]) >= 127)))):
            if not (v := peek_vis(pos)): return False
            d = (_clean(_dec(v, 3, True)) if ("%" in v or "\\" in v) else v).lower()
            if d[:1] in "/\\": return not _is_cont(buf, d[0])
            if d.startswith("file:"): return True
            if len(d) > 1 and d[0].isalpha() and d[1] in ":|":
                return not (d[0] == "e" and (pre := (_clean(_dec(p, 3, True)) if ("%" in (p := "".join(buf[-160:])) or "\\" in p) else p).lower()).endswith("fil") and (len(pre) == 3 or not pre[-4].isalpha()))
        return False
    def key_tail(buf, pos):
        nonlocal dk_i, dk_s, dk_c
        if not kt or (lo := len(buf)) < 108 or pos >= n or not ((c := text[pos]).isalnum() or c in "_-%\\"): return False
        if ((buf[-1] == "A" and buf[-2] == "A" and (buf[-108] == "s" or (lo >= 110 and buf[-110] == "s"))) or (lo >= 132 and ((buf[-66] == "T" and buf[-59] == "J") or (lo >= 148 and buf[-82] == "T" and buf[-75] == "J")))) and _KEY_TAIL.search("".join(buf[-167:])): return True
        if last_esc >= lo - kt_win and (buf[-1].isalnum() or buf[-1] in "_-}"):
            if lo - dk_i > kt_win: dk_i, dk_s, dk_c = lo - kt_win, "", False
            ch = "".join(buf[dk_i:lo]); d = _dec(ch, 3, True)
            if _tail_pending(d):
                if (pct := (d[-1] in "%\ufffd" or d[-2:-1] == "%")) and lo - dk_i > 48 or lo - dk_i > 160:
                    rp = _pct_cut(ch) if pct else (len(ch[:p].rstrip("\\")) if (p := ch.rfind("\\", max(0, len(ch) - 140))) > 0 else 0)
                    if (cut := dk_i + rp) > dk_i: dk_s, dk_c = _dk_push(dk_s, _dec("".join(buf[dk_i:cut]), 3, True), dk_c); dk_i = cut
                return False
            dk_s, dk_c = _dk_push(dk_s, d, dk_c); dk_i, s = lo, dk_s
            if not dk_c: return bool(("T3BlbkFJ" in s or (s.endswith("AA") and "sk-ant-" in s)) and _KEY_TAIL.search(s))
            if len(s) < 108 or "s" not in (cs := _clean(s)) or "-" not in cs: return False
            return bool(_KEY_TAIL.search(_strip_ansi(cs, sep=False, skip_strs=True, kt=False)) or any(_KEY_TAIL.search(_strip_ansi(cs, nested=False, bare_csi=b, sep=False, skip_strs=k, kt=False)) for k in ((True, False) if any(x in cs for x in _STR_INTRO) else (True,)) for b in ((False, True) if "\x9b" in cs else (False,))))
        return False
    def str_hdr(pos, dcs):
        if dcs: return m.end() if (m := _DCS_HDR.match(text, pos)) and needs_sep(["x"], m.end()) else pos
        j = pos
        while j < n and text[j] in "0123456789;": j += 1
        return j if j > pos and text[j - 1] != ";" and needs_sep(["x"], j) else pos
    while i < n:
        c = text[i]
        if not csi and " " <= c <= "~":
            if c == "\\" or (c in _HEX and len(out) >= 2 and out[-2] == "%" and out[-1] in _HEX): last_esc = len(out)
            out.append(c); i += 1; continue
        if not csi and (c in _WS_CTRL or c == "\n"): out.append(" " if c != "\n" else c); i += 1; continue
        if (res := step_ctrl(i, csi, True)) is not None:
            ni, ncsi = res
            if ni == i and not ncsi: csi = 0; continue
            i, csi = ni, ncsi
            if not csi and ((sep and needs_sep(out, i)) or key_tail(out, i)): out.append(" ")
        else: out.append(c); i += 1
    return "".join(out)
def _clean(text): return text if text.isascii() else unicodedata.normalize("NFKC", text).translate(_HOMOGLYPHS)
def _norm(s): return _FILE_USERINFO.sub(r"\1", s) if "@" in (s := _clean(s)) else s
def _decode_hex(m):
    if (hx := m.group(1) or m.group(2) or m.group(3) or m.group(4)) is not None: return chr(cp) if (0 <= (cp := int(hx, 16)) <= 0x10FFFF and not (0xD800 <= cp <= 0xDFFF)) else m.group(0)
    try: return unicodedata.lookup(m.group(5))
    except KeyError: return m.group(0)
def _dk_push(dk_s, d, dk_c):
    if dk_c and not _esc_open(d) and (("\x1b" not in d and "\x9b" not in d and not _OSC_END.search(d)) or (len(dk_s) + len(d) > 300 and not _STR_END.search(d) and ("\x07" not in d or "\x1b]" in d or "\x9d" in d))) and _NEED_STRIP.search(d): d = _strip_ansi(_clean(d), sep=False, skip_strs=True, kt=False)
    if (dk_c or not (len(d) == 1 and " " <= d <= "~")) and _NEED_STRIP.search(raw := dk_s + d):
        if not _esc_open(raw): return _strip_ansi(_clean(raw), sep=False, skip_strs=True, kt=False)[-384:], False
        return (_strip_ansi(_clean(raw), nested=False, sep=False, skip_strs=True, kt=False)[-384:], False) if len(raw) > 384 else (raw, True)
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
def _dec(s, r=2, flat=False):
    if len(s) == 3 and s[0] == "%" and s[1] in _HEX and s[2] in _HEX and (b := int(s[1:], 16)) < 0x80: return chr(b)
    for _ in range(r):
        t = unquote(s) if ("%" in s and _PCT_HEX.search(s)) else s
        if "\\\\" in t: t = _BS_RUN.sub(r"\\", t) if flat else t.replace("\\\\", "\\")
        if "\\" in t: t = _HEX_ESC.sub(_decode_hex, t)
        if t == s: break
        s = t
    return s
def _strip_variants(text):
    seps, e, c1, hs = (True, False) if any(ch in text for ch in "/\\%:|") else (True,), "\x1b[" in text, "\x9b" in text, any(x in text for x in _STR_INTRO)
    return (_strip_ansi(text, nested=n, bare_csi=b, sep=s, skip_strs=k) for k in ((True, False) if hs else (True,)) for n, b in [(True, False)] + [(False, False)] * (e or c1 or hs) + [(True, True), (False, True)] * c1 for s in seps)
def _normalize_views(text):
    seen, expanded = {text}, set()
    def emit(s):
        if s not in seen: seen.add(s); yield s
        if "\\" in s:
            sv = _FILE_USERINFO.sub(r"\1", sv) if "@" in (sv := s.replace("\\/", "/") if "\\/" in s else "") else sv
            for b in (_BOUNDARY_ESC.sub(" ", s), *((sv, _BOUNDARY_ESC.sub(" ", sv)) if sv else ())):
                if b not in seen: seen.add(b); yield b
    cleaned, seeds = _clean(text), []; yield from emit(cleaned)
    for s in _strip_variants(cleaned):
        if s not in seen: seeds.append(s)
        yield from emit(s)
    for base in (cleaned, *seeds):
        v0 = _norm(base); yield from emit(v0); frontier = [v0]
        for r in range(2):
            nxt_front = []
            for v in frontier:
                if v in expanded or ("%" not in v and "\\" not in v): continue
                expanded.add(v); raw = unquote(v) if ("%" in v and _PCT_HEX.search(v)) else v
                u1 = _HEX_ESC.sub(_decode_hex, raw) if "\\" in raw else raw
                u2 = _HEX_ESC.sub(_decode_hex, raw.replace("\\\\", "\\")) if "\\\\" in raw else u1
                outs = tuple(dict.fromkeys((u1, u2, *([_dec(raw, 1, True)] if "\\\\\\" in raw else ()))))
                for nxt in outs:
                    c = _norm(nxt); yield from emit(c)
                    if r and ("%" in c or "\\" in c): yield from emit(_norm(_dec(c, 1, True)))
                    if not r and c != v and c not in expanded and c not in nxt_front and len(nxt_front) < 20 and ("%" in c or "\\" in c): nxt_front.append(c)
                for nxt in outs:
                    if not _NEED_STRIP.search(nxt): continue
                    added = 0
                    for raw_c in _strip_variants(_clean(nxt)):
                        c = _norm(raw_c); yield from emit(c)
                        if not r and added < 16 and c != v and c not in expanded and c not in nxt_front and ("%" in c or "\\" in c): nxt_front.append(c); added += 1
            if not (frontier := nxt_front): break
def _match_home(text):
    if not _HOME_HINT.search(text): return False
    ms = list(PATH_START.finditer(text))
    for idx, m in enumerate(ms):
        if m.group("home") is not None: return True
        if m.end() < len(text) and text[m.end()] == "\\":
            sl, lim = m.group(0).find("/", m.group(0).find("://") + 3), ms[idx + 1].start() if idx + 1 < len(ms) else len(text)
            if _MIXED_HOME.search(text[m.start() + sl if sl != -1 else m.end():_TOKEN_TAIL.match(text, m.end(), lim).end()]): return True
    return False
def has_home_path(text):
    """Return True iff text contains a personal home-directory path (plain, URI, or normalized encoding)."""
    return _match_home(text) or (not (text.isascii() and "%" not in text and "\\" not in text and not CONTROL.search(text) and not ("@" in text and "file:" in text.lower())) and any(_match_home(v) for v in _normalize_views(text)))
def _has_key(text): return bool(KEYS.search(text)) or (not (text.isascii() and "%" not in text and "\\" not in text and not CONTROL.search(text)) and any(KEYS.search(v) for v in _normalize_views(text)))
def shown(text, also="\\|`"):
    """Format author-chosen text safely on one line, redacting personal home paths and key shapes (#959)."""
    if has_home_path(text := str(text)): return "[redacted home-directory path]"
    if _has_key(text := KEYS.sub("[redacted]", text) if KEYS.search(text) else text): return "[redacted]"
    return "".join(c if c.isprintable() and c not in also and c not in "<>" else f"\\x{ord(c):02x}" if ord(c) < 256 else f"\\u{ord(c):04x}" if ord(c) < 65536 else f"\\U{ord(c):08x}" for c in text).replace("##[", "#\\x23[")
def _scan_line(line):
    hk, hh = bool(KEYS.search(line)), _match_home(line)
    if (hk and hh) or (line.isascii() and "%" not in line and "\\" not in line and not CONTROL.search(line) and not ("@" in line and "file:" in line.lower())): return hk, hh
    for v in _normalize_views(line):
        if not hk and KEYS.search(v): hk = True
        if not hh and _match_home(v): hh = True
        if hk and hh: break
    return hk, hh
def scan_text(label, text):
    """-> findings for key shapes and personal home-directory paths; matched spans are never shown."""
    found = []
    for i, line in enumerate(text.split("\n"), 1):
        hk, hh = _scan_line(line)
        if hk: found += [f"key shape at {label}:{i}"]
        if hh: found += [f"home-directory path at {label}:{i} (use a relative path or an environment variable)"]
    return found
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
            st = os.lstat(full := os.path.join(tree, path))
            if stat.S_ISLNK(st.st_mode): found += ([f"control character in symlink target of {label}"] if CONTROL.search(target := os.readlink(full)) else scan_text(f"symlink target of {label}", target))
            elif stat.S_ISREG(st.st_mode):
                with open(full, encoding="utf-8", errors="replace") as fh: found += scan_text(label, fh.read())
        except FileNotFoundError: continue
        except OSError: found.append(f"unreadable changed path {k} of {len(changes)}")
    for k, message in enumerate(messages, 1): found += scan_text(f"commit message {k}", message)
    return found
