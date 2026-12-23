#!/usr/bin/env python3
"""road/scan.py: O(N) scan for key shapes (#767), home paths (#762), safe printing (#959); symlinks never followed; control chars fail closed; caller `his` (WALL-FOUNDER) untouched; stdlib only; Py 3.12+."""
import functools, os, re, stat, unicodedata; from urllib.parse import unquote
_KEY_EXACT = r"sk-(?:proj|svcacct|service|admin)-(?:[A-Za-z0-9_-]{74}|[A-Za-z0-9_-]{58})T3BlbkFJ(?:[A-Za-z0-9_-]{74}|[A-Za-z0-9_-]{58})|sk-ant-(?:api03|admin01)-[A-Za-z0-9_-]{93}AA"
KEYS = re.compile(rf"AKIA[0-9A-Z]{{16}}|-----BEGIN [A-Z ]*PRIVATE KEY-----|gh[pousr]_[A-Za-z0-9]{{30,}}|xox[abpr]-[A-Za-z0-9-]{{10,}}|sk-[A-Za-z0-9]{{32,}}|AIza[0-9A-Za-z_-]{{35}}|(?:{_KEY_EXACT})(?![A-Za-z0-9_-])|sk-ant-oat01-[A-Za-z0-9_-]{{67,}}")  # OpenAI + Anthropic
_KEY_TAIL, _SK_PFX, CONTROL, _HOME_HINT, _N_BAD = re.compile(rf"(?:{_KEY_EXACT})\Z"), re.compile(r"sk-(?:proj|svcacct|service|admin|ant)-"), re.compile(r"[\x00-\x1f\x7f]"), re.compile(r"(?i:users|home)[\\/]+[\w.-]"), re.compile(r"[^A-Z0-9 -]")
_NEED_STRIP, _HOMO_RE, _CSI_SP, _VOL_HINT = re.compile(r"[^\x0a\x20-\x7e]"), re.compile(r"[\u2044\u2215\u29f8\u2216\u29f9]"), re.compile(r"(?:\x1b\[|\x9b)[\x21-\x3f]*+ "), re.compile(r"(?i:volumes)[\\/]+[^/\\\r\n\"'`<> ]*+ [^/\\\r\n\"'`<>]*+[\\/]+(?:(?i:users)[\\/]+(?!libration-ci(?![\w.-]))\.*+[\w-]|(?i:home)[\\/]+(?:(?<=/)|(?![nrt](?![\w.-])))\.*+[\w-])")
_HE_B = r"(?:x[0-9A-Fa-f]{2}|u[0-9A-Fa-f]{4}|u\{[0-9A-Fa-f]{1,6}\}|U[0-9A-Fa-f]{8}|N\{[^{}\r\n]{1,88}\})"; _AT_P = r"(?:%(?:25){0,2}|\\++(?:x25|u0025|u\{0*25\}|U00000025|N\{(?i:percent sign)\}))(?:4|%34|\\++(?:x34|u0034|u\{0*34\}|U00000034|N\{(?i:digit four)\}))(?:0|%30|\\++(?:x30|u0030|u\{0*30\}|U00000030|N\{(?i:digit zero)\}))"; _AT_T = rf"(?:@|\\++(?:x40|u0040|u\{{0*40\}}|U00000040|N\{{(?i:commercial at)\}})|{_AT_P})"; _FILE_USERINFO, _HEX_ESC, _HEX_12 = re.compile(rf"((?i:file:)(?:/{{2,}}+|[/\\]{{2}}))(?:(?:[^/\r\n\"'`<>\\\s@%]|(?!{_AT_P})%|(?!{_AT_T})\\++{_HE_B})*+{_AT_T})++"), re.compile(r"\\(?:x([0-9A-Fa-f]{2})|u([0-9A-Fa-f]{4})|u\{([0-9A-Fa-f]{1,6})\}|U([0-9A-Fa-f]{8})|N\{([^{}\r\n]{1,88})\})"), re.compile(r"\\++(?:x([0-9A-Fa-f]{2})|u([0-9A-Fa-f]{4})|u\{([0-9A-Fa-f]{1,6})\}|U([0-9A-Fa-f]{8})|N\{([^{}\r\n]{1,88})\})")
_BOUNDARY_ESC, _TOKEN_TAIL = re.compile(r"\\[nrtfv](?=(?:[/\\]|(?i:file:)|[A-Za-z][:|]))"), re.compile(r"[^\s\"'`<>,;|()\[\]{}]*+")
_HOMOGLYPHS = str.maketrans({"\u2044": "/", "\u2215": "/", "\u29f8": "/", "\u2216": "\\", "\u29f9": "\\"})
_ESC_STR, _C1_MAP, _WS_CTRL, _HEX = {"P", "X", "^", "_"}, {"\x90": "P", "\x98": "X", "\x9d": "]", "\x9e": "^", "\x9f": "_"}, "\t\r\x0b\x0c\x85", frozenset("0123456789abcdefABCDEF")
_STR_KINDS, _STR_INTRO, _SI_RE, _BS_RUN, _CSI_OPEN, _CSI_NEST, _PCT_HEX = (("]", "\x9d"), ("P", "\x90"), ("X", "\x98"), ("^", "\x9e"), ("_", "\x9f")), ("\x1b]", "\x1bP", "\x1bX", "\x1b^", "\x1b_", "\x90", "\x98", "\x9d", "\x9e", "\x9f"), re.compile(r"\x1b[\]PX^_]|[\x90\x98\x9d-\x9f]"), re.compile(r"\\{2,}"), re.compile(r"(?:\x1b\[|\x9b)[\x20-\x3f]*+(?![\x40-\x7e])|\x9b[\x40-\x7e]"), re.compile(r"(?:\x1b\[|\x9b)[\x20-\x3f]*+(?:[\x00-\x1f\x7f-\x9f]|[^\x00-\x7f])"), re.compile(r"%[0-9A-Fa-f]{2}")
_OSC_HDR, _OSC_END, _STR_END, _DCS_HDR, _OSC_AB, _STR_AB = re.compile(r"[0-9;]++"), re.compile(r"[\x07\x9c\x18\x1a]|\x1b\\"), re.compile(r"[\x9c\x18\x1a]|\x1b\\"), re.compile(r"[\x30-\x3f]*+[\x20-\x2f]*+[\x40-\x5b\x5d-\x7e]"), re.compile(r"[\x07\x9c\x18\x1a]|\x1b\\|(?=\x1b(?!\\)|[\x80-\x9f])"), re.compile(r"[\x9c\x18\x1a]|\x1b\\|(?=\x1b(?!\\)|[\x80-\x9f])")
_S, _ACCT, _U_ACCT, _H_ACCT = r"[\\/]", r"\.*+[\w-]", r"(?!libration-ci(?![\w.-]))\.*+[\w-]", r"(?![nrt](?![\w.-]))\.*+[\w-]"
_FH, _FHOST_SEG, _WSL_BAD = rf"(?:file:(?:{_S}{{2}}(?:(?:[a-z0-9._-]++|\[[0-9a-f:.]++\])(?::[0-9]++)?)?)?)", frozenset(("users", "home", "private", "var", "mnt", "cygdrive", "system", "volumes", "wsl.localhost", "wsl$", "?", ".", "??", "globalroot", "unc", "device")), frozenset(("private", "var", "mnt", "cygdrive", "system", "volumes"))
_CONT_DONE = re.compile(rf"(?i:\A(?:(?:{_FH}{_S}*+)?(?:{_S}{{2}}[?.]{_S}++)?[a-z][:|](?:\.?+{_S}*+)?users{_S}*+|{_FH}?{_S}++(?:(?:private|var|mnt{_S}++[a-z]|cygdrive{_S}++[a-z]|system{_S}++volumes{_S}++data|volumes{_S}++[^/\s\\]++){_S}++)?(?:users|home){_S}*+|(?:file:)?{_S}{{2}}(?:(?:(?:\?\?|[?.]){_S}++)?(?:globalroot{_S}++(?:\?\?{_S}++)?)?(?:unc|device){_S}++[^/\s\\]++{_S}++users|wsl(?:\.localhost|\$){_S}++[^/\s\\]++{_S}++home|[^/\s\\]++{_S}++(?:users|home)){_S}*+|{_S}(?:(?:\?\?|[?.]){_S}++)?(?:globalroot{_S}++(?:\?\?{_S}++)?)?(?:unc|device){_S}++[^/\s\\]++{_S}++users{_S}*+|file:{_S}{{0,3}})\Z)")
_CONT_PART = re.compile(rf"(?i:\A(?:(?P<drv>(?:{_FH}{_S}*+)?(?:{_S}{{2}}[?.]{_S}++)?[a-z][:|](?:\.?+{_S}*+)?)|(?P<uh>{_FH}?{_S}++(?:private|var|mnt{_S}++[a-z]|cygdrive{_S}++[a-z]|system{_S}++volumes{_S}++data|volumes{_S}++[^/\s\\]++){_S}*+)|(?P<mnt>{_FH}?{_S}++(?:mnt|cygdrive){_S}*+)|(?P<sys>{_FH}?{_S}++system{_S}*+)|(?P<sv>{_FH}?{_S}++system{_S}++volumes{_S}*+)|(?P<vol>{_FH}?{_S}++volumes{_S}*+)|(?P<wsl>{_FH}?{_S}{{2}}wsl(?:\.localhost|\$){_S}*+)|(?P<wsld>{_FH}?{_S}{{2}}wsl(?:\.localhost|\$){_S}++[^/\s\\]++{_S}*+)|(?P<fhost>file:{_S}{{2}}(?:[a-z0-9._-]++|\[[0-9a-f:.]++\])(?::[0-9]++)?{_S}*+)|(?P<ntq>{_FH}?{_S}{{1,2}}(?:\?\?|[?.]){_S}*+)|(?P<ntg>{_FH}?{_S}{{1,2}}(?:(?:\?\?|[?.]){_S}++)?globalroot{_S}*+)|(?P<ntd>{_FH}?{_S}{{1,2}}(?:(?:\?\?|[?.]){_S}++)?(?:globalroot{_S}++(?:\?\?{_S}++)?)?(?:unc|device){_S}*+)|(?P<nts>{_FH}?{_S}{{1,2}}(?:(?:\?\?|[?.]){_S}++)?(?:globalroot{_S}++(?:\?\?{_S}++)?)?(?:unc|device){_S}++[^/\s\\]++{_S}*+)|(?P<unc>(?:file:)?{_S}{{2}}[^/\s\\]++{_S}*+))\Z)")
_WIN_USERS, _POSIX_HOME = rf"(?i:Users){_S}++{_ACCT}", rf"(?:Users/++{_U_ACCT}|Users\\++{_U_ACCT}|home/++{_ACCT}|home\\++{_H_ACCT})"
_URL_SKIP = r"(?:(?:\x1b\[|\x9b)[\x20-\x3f]*+[\x40-\x7e]|(?<![A-Za-z/\\])(?=(?i:https?://))|(?<![/\\\w.]))(?!(?i:file)://)[A-Za-z][A-Za-z0-9+.-]++(?<!(?i:[^A-Za-z0-9]file))://[^\s\"'`<>\\,;|()\[\]{}]++"
_MNT_HOME = rf"(?:(?:(?i:private|System/++Volumes/++Data|var|Volumes/++[^/\r\n\"'`<>\\]++))/++{_POSIX_HOME}|(?i:mnt|cygdrive)/++[A-Za-z]{_S}++(?:{_POSIX_HOME}|{_WIN_USERS}))"
_NT_BODY = rf"(?:(?:\?\?|[?.]){_S}++)?(?:(?i:GLOBALROOT){_S}++(?:\?\?{_S}++)?)?(?:(?i:UNC)|(?i:Device)){_S}++[^/\s\"'`<>\\]++{_S}++{_WIN_USERS}"
_WSL_BODY, _UNC_BODY = rf"(?i:wsl(?:\.localhost|\$)){_S}++[^/\s\"'`<>\\]++{_S}++(?i:home)(?:/++{_ACCT}|\\++{_H_ACCT})", rf"[^/\s\"'`<>\\]++{_S}++(?:(?i:Users){_S}++{_U_ACCT}|(?i:home)(?:/++{_ACCT}|\\++{_H_ACCT}))"
_WIN_DRIVE = rf"(?:{_S}{{2}}[?.]{_S}++)?[A-Za-z][:|](?:{_S}++|\.{_S}++)?{_WIN_USERS}"
_MIXED_HOME, _FILE_TAIL = re.compile(rf"(?<![/\\]){_S}++(?:{_MNT_HOME}|{_POSIX_HOME})|(?<![/\\]){_S}{{2}}(?:{_NT_BODY}|{_WSL_BODY}|{_UNC_BODY})|{_S}{_WIN_DRIVE}"), rf"(?:{_MNT_HOME}|{_POSIX_HOME}|{_WIN_DRIVE}|{_NT_BODY}|{_WSL_BODY})"
_FILE_URI = rf"(?i:file:)(?:{_S}{{3,}}+(?:{_FILE_TAIL}|{_UNC_BODY})|{_S}{{2}}(?!{_S})(?:(?:(?:[A-Za-z0-9._-]++|\[[0-9A-Fa-f:.]++\])(?::[0-9]++)?{_S}++)?{_FILE_TAIL}|{_UNC_BODY})|{_S}(?!{_S}){_FILE_TAIL}|{_WIN_DRIVE})"
PATH_START = re.compile(rf"(?P<url>{_URL_SKIP})|(?P<home>(?<!\w){_FILE_URI}|(?<![\w.~-]){_WIN_DRIVE}|(?<![\w./\\~-])(?:/++(?:{_MNT_HOME}|{_POSIX_HOME})|{_S}{{1,2}}{_NT_BODY}|{_S}{{2}}(?:{_WSL_BODY}|{_UNC_BODY}))|{_S}(?:Users/++{_U_ACCT}|home/++{_ACCT})[^\s/\"'`<>\\]*+\\|\\(?:(?i:Users)\\++{_U_ACCT}|(?i:home)\\++{_H_ACCT}))")
def _is_invis(c, o): return o < 0x20 or o == 0x7F or 0x80 <= o <= 0x9F or (o >= 0xAD and (unicodedata.category(c) == "Cf" or 0xFE00 <= o <= 0xFE0F or 0xE0100 <= o <= 0xE01EF or 0x180B <= o <= 0x180F))
@functools.lru_cache(maxsize=512)
def _strip_ansi(text, *, nested=True, bare_csi=False, sep=True, skip_strs=True, kt=True, str_ab=""):
    """Single-pass O(N) stack stripper for CSI/OSC/DCS/ISO-2022/VT500/C0/C1/Cf/VS invisibles."""
    if (nm := _NEED_STRIP.search(text)) is None: return text
    out, olen, n, i, csi, no_osc, no_str, last_esc, dk_i, dk_r, dk_s, dk_c, tok_s, tok_o, ns = [], 0, len(text), 0, 0, len(text), len(text), -999, 0, "", "", False, 0, 0, nm.start(); sc = [(n, -1), (n, (n, -1)), (n, (n, -1))]
    def skip_str(pos, kind, upd=True):
        nonlocal no_osc, no_str
        if pos >= (no_osc if (osc := kind == "]") else no_str): return pos
        if str_ab == "3":
            if pos + 1 < n and text[pos] == "\x1b" and text[pos + 1] in "]PX^_": return pos
            if not (sc[0][0] <= pos <= sc[0][1]): sc[0] = (pos, m.start() if (m := _SI_RE.search(text, pos)) else n)
            if not (sc[idx := 1 if osc else 2][0] <= pos <= sc[idx][1][0]): sc[idx] = (pos, m.span() if (m := (_OSC_END if osc else _STR_END).search(text, pos)) else (n, n))
            if (ep := sc[idx][1])[0] < n and sc[0][1] >= ep[0]: return ep[1]
        use_end = nested if not str_ab else (False if str_ab == "3" else (True if str_ab == "*" else (kind != str_ab[1] if str_ab[0] == "!" else kind == str_ab)))
        if not use_end and pos + 1 < n and text[pos] == "\x1b" and text[pos + 1] != "\\": return pos
        if m := ((_OSC_END if osc else _STR_END) if use_end else (_OSC_AB if osc else _STR_AB)).search(text, pos): return m.end()
        if upd: no_osc, no_str = (min(no_osc, pos), no_str) if osc else (no_osc, min(no_str, pos))
        return pos
    def step_ctrl(pos, d, hdr):
        c, o = text[pos], ord(text[pos])
        if d:
            if c in "\x18\x1a": return pos + 1, 0
            if c == "\x1b" and pos + 1 < n and text[pos + 1] == "[": return pos + 2, d + 1 if nested else 1
            if c == "\x9b" and (bare_csi or (pos + 1 < n and 0x30 <= ord(text[pos + 1]) <= 0x3F)): return pos + 1, d + 1 if nested else 1
            if nested and skip_strs and ((c == "\x1b" and pos + 1 < n and ((nx := text[pos + 1]) == "]" or nx in _ESC_STR)) or c in _C1_MAP): return skip_str(pos + (2 if c == "\x1b" else 1), nx if c == "\x1b" else _C1_MAP[c], hdr), d
            if 0x40 <= o <= 0x7E: return pos + 1, d - 1
            if not nested and 0x80 <= o <= 0x9F and c not in "\x90\x98\x9b\x9d\x9e\x9f": return pos + 1, 0
            return (pos + 1, d) if (0x20 <= o <= 0x3F or (c not in "\x1b\x9b\n" and (nested or not (0x80 <= o <= 0x9F)) and _is_invis(c, o))) else (pos, 0)
        if c == "\x1b":
            if (nx := text[pos + 1] if pos + 1 < n else "") == "[": return pos + 2, 1
            if nx == "]" or nx in _ESC_STR: return (skip_str(pos + 2, nx, hdr) if skip_strs else (str_hdr(pos + 2, nx == "P") if hdr else pos + 2)), 0
            if nx in "\\78cDEHM=>" or (nx == "/" and pos + 2 < n and text[pos + 2] == "\\"): return pos + 2, 0
            if pos + 2 < n and ((nx in "()*+-." and 0x30 <= ord(text[pos + 2]) <= 0x7E) or (nx == "/" and 0x40 <= ord(text[pos + 2]) <= 0x5F and not (pos + 3 < n and (text[pos + 3] in ":|" or _is_invis(text[pos + 3], ord(text[pos + 3])))) and (text[pos + 2] not in "USVPMCGDH" or (pos + 3 < n and text[pos + 3] in "/\\"))) or (nx == "%" and text[pos + 2] in "@G") or (nx == "#" and text[pos + 2] in "34568") or (nx == "$" and text[pos + 2] in "@AB")): return pos + 3, 0
            return (pos + 4, 0) if pos + 3 < n and ((nx == "$" and text[pos + 2] in "()*+") or (nx == "%" and text[pos + 2] == "/")) and 0x30 <= ord(text[pos + 3]) <= 0x7E else (pos + 1, 0)
        if c == "\x9b": return (pos + 1, int(bare_csi or (pos + 1 < n and 0x30 <= ord(text[pos + 1]) <= 0x3F)))
        return ((skip_str(pos + 1, _C1_MAP[c], hdr) if skip_strs else (str_hdr(pos + 1, c == "\x90") if hdr else pos + 1)), 0) if c in _C1_MAP else ((pos + 1, 0) if (c not in _WS_CTRL and c != "\n" and _is_invis(c, o)) else None)
    def peek_vis(pos):
        v, j, d, esc, sl = [], pos, 0, False, 0
        while j < n and len(v) < 48:
            if not d and " " <= text[j] <= "~": ch = text[j]; j += 1
            elif (res := step_ctrl(j, d, False)) is not None: j, d = res; continue
            else: ch = text[j]; j += 1
            if ch in "%\\": esc = True
            if v and (ch in " \n\r\t" or ((ch == "/" or (ch == "\\" and v[0] in "/\\" and not (j < n and (text[j] in "xuUN" or _is_invis(text[j], ord(text[j])))))) and len(v) > sl)) and not (esc and "{" in v and "}" not in v): break
            sl += (len(v) == sl and ch in "/\\"); v.append(ch)
            if not esc and ((len(v) - sl == 14) if v[0] in "/\\" else (len(v) == 5 or (len(v) == 2 and (v[1] in ":|" or (v[1] not in "iI" if v[0] in "fF" else True))))): break
            elif esc and v[0] == "%" and ((lv := len(v)) in (2, 3, 4, 6, 9)):
                if (lv == 2 and v[1] not in _HEX) or (lv == 3 and v[2] not in _HEX): return ""
                if lv == 3 and (v[1] + v[2]).lower() in ("2f", "5c"): break
                if (lv == 4 and v[1] in "4567" and (v[1] + v[2]).lower() not in ("46", "66") and v[3] not in ":|%\\") or (lv == 6 and v[1] in "4567" and (v[1] + v[2]).lower() not in ("46", "66") and v[3] == "%" and v[4] in "234567" and (v[4] + v[5]).lower() not in ("25", "3a", "7c", "5c", "7f")) or (lv == 9 and "".join(v) == "%25%25%25"): return ""
        return "".join(v)
    def _dclean(s, bs=False): return _strip_ansi(s, sep=False, kt=False) if _NEED_STRIP.search(s := _clean(_dec(s, 3, True, bs)) if ("%" in s or "\\" in s) else _clean(s)) else s
    def _cur_tok(buf): return "".join(buf[tok_s:]) if olen - tok_o <= 256 else ("file://" + td[td.rfind("@") + 1:] if _dclean("".join(buf[tok_s:tok_s + 48])[:48]).lower().startswith(("file://", "file:\\\\")) and "@" in (td := _dclean("".join(buf[-256:])[-256:].replace("\\/", "/"))) else "".join(buf[-256:])[-256:])
    def _is_cont(buf, nx, pos):
        tok = _cur_tok(buf); td = _strip_ansi(td, sep=False, kt=False) if _NEED_STRIP.search(td := _clean(_dec(tok.replace("\\/", "/"), 2, False, False)) if ("%" in tok or "\\" in tok) else tok) else td
        def chk(td):
            tl = _FILE_USERINFO.sub(r"\1", td.lower()) if ("@" in td and "file:" in td.lower()) else td.lower()
            if tl in ("/", "//", "\\", "\\\\"): return False if tl == "\\\\" else (nx == "/" and not (tl == "//" and peek_vis(pos).startswith("//"))) if tl[0] == "/" else (nx == "\\" and not peek_vis(pos).startswith("\\\\"))
            if _CONT_DONE.search(tl): return not (tl.rstrip("/\\").endswith(("users", "home")) and not td.rstrip("/\\").endswith(("Users", "home")) and not (len(tl) > 1 and tl[1] in ":|") and not (tl.startswith(("file://", "file:\\\\")) or (tl.startswith(("//", "\\\\")) and tl[2:3] not in "/\\") or tl.lstrip("/").split("/", 1)[0].split("\\", 1)[0] in ("mnt", "cygdrive", "??", "?", ".", "globalroot", "unc", "device") or (tl.startswith("file:") and len(tl) > 7 and tl[5] in "/\\" and tl[7] in ":|") or (tl.startswith("\\") and nx == "\\")))
            if not (m := _CONT_PART.search(tl)) or not (sr := (pv := _dclean(peek_vis(pos), False)).lstrip("/\\").split("/", 1)[0].split("\\", 1)[0]): return False
            seg, g = sr.lower(), m.lastgroup
            if g not in ("drv", "uh") and pv.startswith(("//", "\\\\")) or (g == "uh" and pv.startswith("\\\\") and "mnt" not in tl and "cygdrive" not in tl): return False
            if g in ("drv", "nts", "sys", "sv", "wsld"): return seg == ("users" if g in ("drv", "nts") else "volumes" if g == "sys" else "data" if g == "sv" else "home")
            if g in ("mnt", "vol", "wsl", "ntd"): return (len(seg) == 1 and seg.isalpha()) if g == "mnt" else (seg not in _WSL_BAD and (not (sr in ("Users", "home") or (nx == "\\" and seg in ("users", "home"))) if g == "vol" else seg not in ("users", "home")))
            return (seg in (_FHOST_SEG if g == "fhost" else ("globalroot", "unc", "device")) or (len(seg) == 2 and seg[0].isalpha() and seg[1] in ":|")) if g in ("fhost", "ntq") else (seg in ("??", "unc", "device") if g == "ntg" else seg in ("users", "home"))
        return chk(td) or ("\\\\" in tok and chk(_clean(_dec(tok.replace("\\/", "/"), 2, False, True))))
    def needs_sep(buf, pos):
        if not buf or pos >= n or not ((prev := buf[-1][-1]).isalnum() or prev in "_-.~/\\"): return False
        if (c := text[pos]) in "/\\": return not _is_cont(buf, c, pos)
        if c == "%" and pos + 2 < n and text[pos + 1] in _HEX and text[pos + 2] in _HEX:
            if (b := int(text[pos + 1:pos + 3], 16)) in (0x2F, 0x5C): return not _is_cont(buf, chr(b), pos)
            if (b < 0xC2 or b > 0xF4) and b != 0x25 and not (0x41 <= b <= 0x5A or 0x61 <= b <= 0x7A): return False
        if c == "%" or (c.isalpha() and (c in "fF" or (pos + 1 < n and (text[pos + 1] in ":|%\\" or ord(text[pos + 1]) < 32 or ord(text[pos + 1]) >= 127)))):
            if not (v := peek_vis(pos)): return False
            if (d := _dclean(v, True).lower()) and d[0] in "/\\": return not _is_cont(buf, d[0], pos)
            if d.startswith("file:"): return True
            if len(d) > 1 and d[0].isalpha() and d[1] in ":|": return not ((d[0] == "e" and (pre := _dclean("".join(buf[-160:])[-160:], True).lower()).endswith("fil") and (len(pre) == 3 or not pre[-4].isalpha())) or ((ct := _dclean(_cur_tok(buf)).lower()) and ((p := max(ct.rfind("file://"), ct.rfind("file:\\\\"))) != -1 and not any(ch in ct[p + 7:] for ch in "/\\") or (d[1] == ":" and (p := max(ct.rfind("//"), ct.rfind("\\\\"))) != -1 and not any(ch in ct[p + 2:] for ch in "/\\:")))))
        return False
    def key_tail(buf, pos):
        nonlocal dk_i, dk_r, dk_s, dk_c
        if not kt or olen < 108 or pos >= n or not ((c := text[pos]).isalnum() or c in "_-%\\"): return False
        if (tl := "".join(buf[-167:])[-167:]) and ((tl[-2:] == "AA" and (tl[-108] == "s" or (len(tl) >= 110 and tl[-110] == "s"))) or (len(tl) >= 132 and ((tl[-66] == "T" and tl[-59] == "J") or (len(tl) >= 148 and tl[-82] == "T" and tl[-75] == "J")))) and _KEY_TAIL.search(tl): return True
        if last_esc >= olen - 4096 and ((lc := buf[-1][-1]).isalnum() or lc in "_-}"):
            if len(ch := dk_r + "".join(buf[dk_i:])) > 4096: ch, dk_s, dk_c = ch[-4096:], "", False
            if _tail_pending(d := _dec(ch, 3, True)):
                if (pct := (d[-1] in "%\ufffd" or d[-2:-1] == "%")) and len(ch) > 48 or len(ch) > 160:
                    if (rel := _pct_cut(ch) if pct else (len(ch[:p].rstrip("\\")) if (p := ch.rfind("\\", max(0, len(ch) - 95))) > 0 else 0)) > 0: dk_s, dk_c = _dk_push(dk_s, _dec(ch[:rel], 3, True), dk_c); dk_r, dk_i = ch[rel:], len(buf)
                return False
            dk_s, dk_c = _dk_push(dk_s, d, dk_c); dk_i, dk_r, s = len(buf), "", dk_s
            if not dk_c: return bool(("T3BlbkFJ" in s or (s.endswith("AA") and "sk-ant-" in s)) and _KEY_TAIL.search(s))
            return False if len(s) < 108 or "s" not in (cs := _clean(s)) or "-" not in cs else any(_KEY_TAIL.search(_strip_ansi(cs, nested=m[0], bare_csi=m[1], sep=False, skip_strs=m[3], kt=False, str_ab=m[4])) for m in _strip_modes(cs, _ansi_sig(cs), False))
        return False
    def str_hdr(pos, dcs): return (m.end() if (m := _DCS_HDR.match(text, pos)) and needs_sep(["x"], m.end()) else pos) if dcs else (m.end() if (m := _OSC_HDR.match(text, pos)) and text[m.end() - 1] != ";" and needs_sep(["x"], m.end()) else pos)
    while i < n:
        if not csi and i >= ns:
            if (nm := _NEED_STRIP.search(text, i)) is None: out.append(text[i:]); break
            ns = nm.start()
        if not csi and i < ns:
            ch = text[i:min(ns, i + 64)]; lc = len(ch); i += lc
            if kt and ("\\" in ch or "%" in ch or (out and ("%" in out[-1][-2:] or (len(out[-1]) == 1 and len(out) > 1 and out[-2][-1] == "%")))): last_esc = olen + lc - 1
            if (sp := max(ch.rfind(" "), ch.rfind("\n"))) != -1: out.append(ch[:sp + 1]); olen += sp + 1; tok_s, tok_o = len(out), olen; (out.append(ch[sp + 1:]) or (olen := olen + lc - sp - 1)) if sp + 1 < lc else None
            else: out.append(ch); olen += lc
            continue
        if not csi and text[i] in _WS_CTRL: out.append(" "); olen += 1; tok_s, tok_o = len(out), olen; i += 1; continue
        if (res := step_ctrl(i, csi, True)) is None: out.append(text[i]); olen += 1; i += 1; continue
        if res == (i, 0): csi = 0; continue
        i, csi = res
        if not csi and ((sep and needs_sep(out, i)) or (kt and olen >= 108 and key_tail(out, i))): out.append(" "); olen += 1; tok_s, tok_o = len(out), olen
    return "".join(out)
def _clean(text): return text if text.isascii() else (t.translate(_HOMOGLYPHS) if _HOMO_RE.search(t := unicodedata.normalize("NFKC", text)) else t)
def _fu(s): return _FILE_USERINFO.sub(r"\1", s) if ("@" in s or (":" in s and ("%" in s or "\\" in s) and "file:" in s.lower())) else s
def _norm(s): return _fu(_clean(s))
def _decode_hex(m):
    if (hx := m.group(1) or m.group(2) or m.group(3) or m.group(4)) is not None: return chr(cp) if (0 <= (cp := int(hx, 16)) <= 0x10FFFF and not (0xD800 <= cp <= 0xDFFF)) else m.group(0)
    try: return unicodedata.lookup(m.group(5))
    except KeyError: return m.group(0)
def _dk_push(dk_s, d, dk_c):
    if dk_c and not _esc_open(d) and not _OSC_AB.search(d) and _NEED_STRIP.search(d): d = _strip_ansi(_clean(d), sep=False, skip_strs=True, kt=False)
    if (dk_c or not (len(d) == 1 and " " <= d <= "~")) and _NEED_STRIP.search(raw := dk_s + d):
        if not _esc_open(raw) and not (any(x in raw for x in _STR_INTRO) or "\x9b" in raw or _CSI_NEST.search(raw)): return _strip_ansi(_clean(raw), sep=False, skip_strs=True, kt=False)[-384:], False
        if len(raw) > 384:
            if ms := [m.start() for m in _SK_PFX.finditer(raw)]:
                s0, sl = ms[0], ms[-1]; op, ix = max(((q + len(x), x) for x in _STR_INTRO if (q := raw.rfind(x)) > s0 and not (_OSC_AB if x in ("\x1b]", "\x9d") else _STR_AB).search(raw, q + len(x))), default=(0, ""))
                if op and (cp := (_strip_ansi(_clean(raw[s0:op]), nested=False, bare_csi="\x9b" in raw, sep=False, skip_strs=True, kt=False) + ix) if op - s0 > 180 else raw[s0:op]):
                    if (op > sl or len(_strip_ansi(_clean(raw[sl:]), nested=False, bare_csi="\x9b" in raw, sep=False, skip_strs=True, kt=False)) > 170) and len(cp) <= 384: return cp, True
                    if op <= sl and len(raw) - sl <= 384: return (cp + raw[sl:] if len(cp) + (len(raw) - sl) <= 384 else raw[sl:]), True
                elif sl > 0 and len(raw) - sl <= 384 and (sl == s0 or not _esc_open(raw[s0:sl])): return raw[sl:], True
            cl = _clean(raw); cands = [_strip_ansi(cl, nested=m[0], bare_csi=m[1], sep=False, skip_strs=True, kt=False, str_ab=m[4])[-384:] for m in _strip_modes(cl, _ansi_sig(cl), False) if m[3]]
            return next((c for c in cands if _KEY_TAIL.search(c)), min((c for c in cands if "sk-" in c), key=len, default=cands[-1])), False
        return raw, True
    return (dk_s + d)[-384:], False
def _esc_open(s): return bool(_CSI_OPEN.search(s)) or any((q := s.rfind(x)) != -1 and not (_OSC_END if x in ("\x1b]", "\x9d") else _STR_END).search(s, q + len(x)) for x in _STR_INTRO) or ((p := s.rfind("\x1b")) != -1 and (p == len(s) - 1 or (s[p + 1] in "()*+-./%$#" and (p == len(s) - 2 or (s[p + 1] in "$%" and p == len(s) - 3 and s[p + 2] in "()*+/")))))
def _pct_cut(ch):
    k = len(ch)
    for _ in range(4):
        if (q := ch.rfind("%", max(0, k - 9), k)) == -1: break
        if ch[(k := q) + 1:q + 2] not in "289abAB": break
    return k if k < len(ch) else max(0, len(ch) - 24)
def _tail_pending(d): return bool(d) and (d[-1] in "%\\\ufffd" or (d[-2:-1] == "%" and d[-1] in _HEX) or ((p := d.rfind("\\", max(0, len(d) - 91))) != -1 and (((t := d[p + 1:])[0] == "x" and len(t) < 3) or (t[0] == "u" and (len(t) < 5 or (t[:2] == "u{" and "}" not in t and len(t) < 9))) or (t[0] == "U" and len(t) < 9) or (t[0] == "N" and (len(t) == 1 or (t[:2] == "N{" and "}" not in t and not _N_BAD.search(t[2:])))))))
def _dec(s, r=2, flat=False, bs=True):
    if len(s) == 3 and s[0] == "%" and s[1] in _HEX and s[2] in _HEX and (b := int(s[1:], 16)) < 0x80: return chr(b)
    for _ in range(r):
        t = unquote(s) if ("%" in s and _PCT_HEX.search(s)) else s
        if bs and "\\\\" in t: t = _BS_RUN.sub(r"\\", t) if flat else t.replace("\\\\", "\\")
        if s == (s := _HEX_ESC.sub(_decode_hex, t) if "\\" in t else t): break
    return s
def _ansi_sig(text):
    e, c1, kc = bool(_CSI_NEST.search(text)), "\x9b" in text, tuple((k, text.count("\x1b" + k) + text.count(c)) for k, c in _STR_KINDS); ks = tuple(k for k, cnt in kc if cnt)
    return (e, c1, bool(ks), (((f"!{ks[0]}", "*") * e if len(ks) == 1 else ks + ("*",) * e if len(ks) == 2 else ks + tuple(f"!{k}" for k in ks) + ("*",) * e) + ("3",) * any(cnt >= 2 for _, cnt in kc)) if (ks and _OSC_END.search(text)) else ())
def _strip_modes(text, sig=None, use_sep=True):
    e, c1, hs, sas = sig or _ansi_sig(text); seps = ((True, False) if any(ch in (text.replace("\x1b\\", "") if "\x1b\\" in text else text) for ch in "/\\%:|") else (False,)) if use_sep else (False,)
    return [(n, b, s, k, "") for k in ((True, False) if hs else (True,)) for n, b in [(True, False)] + [(False, False)] * (e or (k and hs)) + [(True, True)] * c1 + [(False, True)] * (c1 and (e or (k and hs))) for s in seps] + [(n, b, s, True, sa) for sa in sas for n in ((False,) if sa == "*" else (True,) if (not e or (sa[0] == "!" and len(sas) <= 3)) else (True, False)) for b in ((False, True) if c1 and ((not e) or len(sas) <= 7 or sa in ("*", "3")) else (False,)) for s in seps]
def _normalize_views(text):
    seen, smap, both_sep, r1, r1_seen = {text}, {}, set(), [], set()
    def emit(s):
        if s not in seen: seen.add(s); yield s
    cleaned = _clean(text); yield from emit(cleaned); v0 = _norm(cleaned); yield from emit(v0); sig0 = _ansi_sig(cleaned) if _NEED_STRIP.search(cleaned) else None; hi0 = bool(sig0 and len(sig0[3]) > 7)
    for m in (_strip_modes(cleaned, sig0) if sig0 else ()):
        s = _strip_ansi(cleaned, nested=m[0], bare_csi=m[1], sep=m[2], skip_strs=m[3], str_ab=m[4]); yield from emit(s); vs = _norm(s); yield from emit(vs)
        if (not m[4] or len(sig0[3]) <= 4) and ("%" in vs or "\\" in vs) and smap.setdefault(vs, m)[2] != m[2]: both_sep.add(vs)
        elif m[4] and len(sig0[3]) > 4 and (m[2] or not hi0) and ("%" in vs or "\\" in vs) and vs not in smap and (nd := _norm(d0 := _dec(vs, 2, False))) not in seen: yield from emit(nd); yield from (emit(_norm(_strip_ansi(_clean(d0), bare_csi="\x9b" in d0, sep=m[2]))) if (not hi0 or "\x9b" in d0) and _NEED_STRIP.search(d0) else ())
    def dec_outs(v):
        raw = _norm(raw) if ("@" in (raw := unquote(v) if ("%" in v and _PCT_HEX.search(v)) else v) or (":" in raw and ("%" in raw or "\\" in raw) and "file:" in raw.lower())) else raw; u1 = _HEX_12.sub(_decode_hex, raw) if "\\" in raw else raw
        return [u1] + ([u2] if "\\\\" in raw and (u2 := _HEX_ESC.sub(_decode_hex, raw.replace("\\\\", "\\"))) != u1 else []) + ([u3] if "\\\\\\" in raw and (u3 := _HEX_ESC.sub(_decode_hex, _BS_RUN.sub(r"\\", raw))) not in (u1, u2 if "\\\\" in raw else u1) else [])
    for v, mode in list(smap.items()) + ([(v0, None)] if ("%" in v0 or "\\" in v0) and v0 not in smap else []):
        sg0, add_f, std_m = None, v in both_sep, bool(mode and mode[0] and not mode[1] and mode[3] and not mode[4])
        for idx, nxt in enumerate(dec_outs(v)):
            cn = _clean(nxt); c = _fu(cn); yield from emit(c)
            if not _NEED_STRIP.search(nxt):
                if c != v and ("%" in c or "\\" in c) and (idx == 0 or mode is None) and c not in r1_seen: r1_seen.add(c); r1.append((c, None if mode is None else (mode[2], add_f, None)))
                continue
            sg = _ansi_sig(cn); sg0 = sg if idx == 0 else sg0
            if mode is None and idx == 0 and c != v and ("%" in c or "\\" in c) and c not in r1_seen: r1_seen.add(c); r1.append((c, None))
            ms = ([m for m in _strip_modes(cn, sg) if not (smap and m[4] and hi0 and len(sg[3]) > 7)] if (idx == 0 or sg != sg0) else [(True, False, True, True, ""), (True, False, False, True, "")]) if mode is None else ([m for m in _strip_modes(cn, sg) if (m[2] == mode[2] or (add_f and not m[2]) or (not mode[2] and m == (True, False, True, True, ""))) and ((not m[4] and (std_m or (m[0] and m[3]) or (m[0] != mode[0]) + (m[1] != mode[1]) + (m[3] != mode[3]) <= 1)) or (m[4] and ((std_m and (not hi0 or len(sg[3]) <= 7)) or (len(sg[3]) <= 4 and (m[0] or m[0] == mode[0]) and (not m[1] or m[1] == mode[1])))))] or [mode]) if (idx == 0 or sg != sg0) else [mode]
            for m in ms:
                sc = _norm(_strip_ansi(cn, nested=m[0], bare_csi=m[1], sep=m[2], skip_strs=m[3], str_ab=m[4])); yield from emit(sc)
                if sc != v and ("%" in sc or "\\" in sc):
                    is_std = m[0] and not m[1] and m[3] and not m[4]
                    if (idx and sg == sg0) or (mode is not None and m != mode and not (is_std and not mode[1] and mode[3])):
                        if (nd := _norm(d1 := _dec(sc, 1, False))) not in seen: yield from emit(nd); yield from (emit(_norm(_strip_ansi(_clean(d1), sep=m[2]))) if _NEED_STRIP.search(d1) else ())
                    elif ((mode is None and (not smap or is_std)) or m == mode or (is_std and not mode[1] and mode[3])) and sc not in r1_seen: r1_seen.add(sc); r1.append((sc, (m[2], add_f, m, mode is None and bool(smap), not is_std)))
    for v, tag in r1:
        sg0 = None
        for idx, nxt in enumerate(dec_outs(v)):
            cn = _clean(nxt); c = _fu(cn); yield from emit(c)
            if "%" in c or "\\" in c: yield from emit(_norm(_dec(c, 1, True)))
            if not _NEED_STRIP.search(nxt) or ((sg := _ansi_sig(cn)) == sg0 and idx): continue
            if not idx: sg0 = sg
            for m in ([m for m in _strip_modes(cn, sg) if not (hi0 and m[4] and len(sg[3]) > 7)] if tag is None else ([m for m in _strip_modes(cn, sg) if (m[2] == tag[0] or (tag[1] and not m[2])) and not (hi0 and m[4] and len(sg[3]) > 7)] if tag[2] is None else ([tag[2]] if tag[3] else list(dict.fromkeys([tag[2], (True, False, tag[0], True, "")] + ([] if tag[4] else ([(True, True, tag[0], True, "")] if sg[1] else []) + ([(True, False, tag[0], False, "")] if sg[2] else []) + ([(True, True, tag[0], False, "")] if sg[1] and sg[2] else []))))))): yield from emit(_norm(_strip_ansi(cn, nested=m[0], bare_csi=m[1], sep=m[2], skip_strs=m[3], str_ab=m[4])))
def _path_hit(t): return any(m.group("home") is not None or (m.end() < len(t) and t[m.end()] == "\\" and _MIXED_HOME.search(t[m.start() + sl if (sl := m.group(0).find("/", m.group(0).find("://") + 3)) != -1 else m.end():_TOKEN_TAIL.match(t, m.end(), ms[idx + 1].start() if idx + 1 < len(ms) else len(t)).end()])) for ms in (list(PATH_START.finditer(t)),) for idx, m in enumerate(ms))
@functools.lru_cache(maxsize=512)
def _match_chunk(t): return _path_hit(t) or ("\\" in t and (b := _BOUNDARY_ESC.sub(" ", _FILE_USERINFO.sub(r"\1", sv) if ((sv := t.replace("\\/", "/") if "\\/" in t else t) != t and "@" in sv) else sv)) != t and _path_hit(b))
def _match_home(text, ok=None):
    if ("users/" not in (tl := text.lower() if text.isascii() else text.casefold()) and "users\\" not in tl and "home/" not in tl and "home\\" not in tl) or not _HOME_HINT.search(text): return False
    if " " not in text: return _match_chunk(text)
    chk = lambda rx: any(_match_chunk(ch) or (ok is not None and ok.add(ch)) for hm in rx.finditer(text) for lo, hi in ((text.rfind(" ", 0, hm.start()) + 1, text.find(" ", hm.end())),) for ch in (text[(max(0, text.rfind("\x1b", 0, lo), text.rfind("\x9b", 0, lo)) if lo and ("\x1b" in text[max(0, lo - 16):lo] or "\x9b" in text[max(0, lo - 16):lo]) else lo):None if hi == -1 else hi],) if ok is None or ch not in ok)
    if ("volumes/" in tl or "volumes\\" in tl) and chk(_VOL_HINT): return True
    if ("\x1b" in text or "\x9b" in text) and _CSI_SP.search(text): return chk(_HOME_HINT)
    ts = set(text.split(" ")) - ok if ok is not None else set(text.split(" "))
    return True if any(_HOME_HINT.search(tok) and _match_chunk(tok) for tok in ts) else (bool(ok.update(ts)) if ok is not None else False)
def _kmatch(t): return ("sk-" in t or "AKIA" in t or "gh" in t or "xox" in t or "AIza" in t or "-----BEGIN " in t) and bool(KEYS.search(t))
def has_home_path(text): return _match_home(text, ok := set()) or (not (text.isascii() and "%" not in text and "\\" not in text and not CONTROL.search(text) and not ("@" in text and "file:" in text.lower())) and any(_match_home(v, ok) for v in _normalize_views(text)))
def _has_key(text): return _kmatch(text) or (not (text.isascii() and "%" not in text and "\\" not in text and not CONTROL.search(text)) and any(_kmatch(v) for v in _normalize_views(text)))
def shown(text, also="\\|`"):
    sub, hk = (KEYS.sub("[redacted]", t) if _kmatch(t := str(text)) else t), False
    for ln in sub.split("\n"):
        k, h = _scan_line(ln); hk |= k
        if h: return "[redacted home-directory path]"
    return "[redacted]" if hk else "".join(c if c.isprintable() and c not in also and c not in "<>" else f"\\x{ord(c):02x}" if ord(c) < 256 else f"\\u{ord(c):04x}" if ord(c) < 65536 else f"\\U{ord(c):08x}" for c in sub).replace("##[", "#\\x23[")
def _scan_line(line):
    ok = set(); hk, hh = _kmatch(line), _match_home(line, ok)
    if (hk and hh) or (line.isascii() and "%" not in line and "\\" not in line and not CONTROL.search(line) and not ("@" in line and "file:" in line.lower())): return hk, hh
    for v in _normalize_views(line):
        hk, hh = hk or _kmatch(v), hh or _match_home(v, ok)
        if hk and hh: break
    return hk, hh
def scan_text(label, text): return [m for i, ln in enumerate(text.split("\n"), 1) for hk, hh in (_scan_line(ln),) for m in (([f"key shape at {label}:{i}"] if hk else []) + ([f"home-directory path at {label}:{i} (use a relative path or an environment variable)"] if hh else []))]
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
        except OSError as exc:
            if not isinstance(exc, FileNotFoundError): found.append(f"unreadable changed path {k} of {len(changes)}")
    return found + [f for k, message in enumerate(messages, 1) for f in scan_text(f"commit message {k}", message)]
