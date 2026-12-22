#!/usr/bin/env python3
"""road/scan.py: O(N) scan of a change for key shapes (#767) and personal home-directory paths (#762),
and how author-chosen text is printed (#959).

Every changed path is scanned: its name, and its contents when it is a plain file (or symlink target via
os.readlink, never followed). A path with a control character in its name is itself a finding and is not
opened. A finding never echoes a matched secret or personal home-directory path.

ONE kind of path is never opened, readlinked, stated, or tested: one the CALLER says is the founder's own
(`his`; road/check-fast passes the path map's answer, class WALL-FOUNDER). Nothing here decides that from a
name: a folder that only looks like one of his is scanned like any other.
Standard library only; runs on Python 3.12+."""
import functools, os, re, stat, unicodedata
from urllib.parse import unquote

_KEY_EXACT = (r"sk-(?:proj|svcacct|service|admin)-(?:[A-Za-z0-9_-]{74}|[A-Za-z0-9_-]{58})T3BlbkFJ(?:[A-Za-z0-9_-]{74}|[A-Za-z0-9_-]{58})"
              r"|sk-ant-(?:api03|admin01)-[A-Za-z0-9_-]{93}AA")
KEYS = re.compile(
    r"AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----|gh[pousr]_[A-Za-z0-9]{30,}"
    r"|xox[abpr]-[A-Za-z0-9-]{10,}|sk-[A-Za-z0-9]{32,}|AIza[0-9A-Za-z_-]{35}"
    # OpenAI (Gitleaks v8.30.0 + TruffleHog 4ef51f69) and Anthropic (Gitleaks v8.30.0 + OpenClaw b8b06c48).
    rf"|(?:{_KEY_EXACT})(?![A-Za-z0-9_-])|sk-ant-oat01-[A-Za-z0-9_-]{{67,}}"
)
_KEY_TAIL = re.compile(rf"(?:{_KEY_EXACT})\Z")
CONTROL, _HOME_HINT = re.compile(r"[\x00-\x1f\x7f]"), re.compile(r"(?i:users|home)")
_NEED_STRIP = re.compile(r"[\x00-\x09\x0b-\x1f\x7f-\x9f\u00ad\u180b-\u180f\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufe00-\ufe0f\ufeff\U000e0100-\U000e01ef]|[^\x00-\x7f]")
_FILE_USERINFO = re.compile(r"(?i:(file:[\\/]{2,}+))(?:[^/\r\n\"'`<>\\\s@]++@)++")
_HEX_ESC = re.compile(r"\\(?:x([0-9A-Fa-f]{2})|u([0-9A-Fa-f]{4})|u\{([0-9A-Fa-f]{1,6})\}|U([0-9A-Fa-f]{8})|N\{([^{}\r\n]{1,128})\})")
_BOUNDARY_ESC = re.compile(r"\\[nrtfv](?=(?:[/\\]|(?i:file:)|[A-Za-z][:|]))")
_HOMOGLYPHS = str.maketrans({"\u2044": "/", "\u2215": "/", "\uff0f": "/", "\u29f8": "/", "\u2216": "\\", "\u29f9": "\\", "\uff3c": "\\", "\uff1a": ":"})
_ESC_STR, _C1_STR, _WS_CTRL = {"P", "X", "^", "_"}, {"\x90", "\x98", "\x9e", "\x9f"}, "\t\r\x0b\x0c\x85"
_STR_INTRO = ("\x1b]", "\x1bP", "\x1bX", "\x1b^", "\x1b_", "\x90", "\x98", "\x9d", "\x9e", "\x9f")
_OSC_END, _STR_END, _DCS_HDR = re.compile(r"[\x07\x9c\x18\x1a]|\x1b\\"), re.compile(r"[\x9c\x18\x1a]|\x1b\\"), re.compile(r"[\x30-\x3f]*+[\x20-\x2f]*+[\x40-\x7e]")
_CS, _CONT_WORDS = r"(?:\\/|/|%2f)", ("users", "home", "private", "var", "mnt", "cygdrive", "system", "volumes", "wsl")
_CONT_PATH = re.compile(rf"(?i:(?:[/\\:|]|%2f|%5c)(?:users|home)|(?<![\w.~-])(?:\\/|[/\\]|%2f|%5c)(?:private|var"
                        rf"|mnt(?:{_CS}++[a-z])?|cygdrive(?:{_CS}++[a-z])?|system(?:{_CS}++volumes(?:{_CS}++data)?)?"
                        rf"|volumes(?:{_CS}++[^/\s\\]++)?|wsl(?:\.localhost|\$)(?:(?:\\/|[/\\]|%2f|%5c)++[^/\s\\]++)?))\Z")
_TOKEN_TAIL = re.compile(r"[^\s\"'`<>,;|()\[\]{}]*+")

_S, _ACCT, _U_ACCT, _H_ACCT = r"[\\/]", r"\.*+[\w-]", r"(?!libration-ci(?![\w.-]))\.*+[\w-]", r"(?![nrt](?![\w.-]))\.*+[\w-]"
_WIN_USERS = rf"(?i:Users){_S}++{_ACCT}"
_POSIX_HOME = rf"(?:Users/++{_U_ACCT}|Users\\++{_U_ACCT}|home/++{_ACCT}|home\\++{_H_ACCT})"
_URL_SKIP = r"(?<![/\w.+-])(?!(?i:file)://)[A-Za-z][A-Za-z0-9+.-]*+(?<!(?i:[^A-Za-z0-9]file))://[^\s\"'`<>\\,;|()\[\]{}]++"
_MNT_HOME = (rf"(?:(?:(?i:private|System/++Volumes/++Data|var|Volumes/++[^/\r\n\"'`<>\\]++))/++{_POSIX_HOME}"
             rf"|(?i:mnt|cygdrive)/++[A-Za-z]{_S}++(?:{_POSIX_HOME}|{_WIN_USERS}))")
_NT_BODY = (rf"(?:(?:\?\?|[?.]){_S}++)?(?:(?i:GLOBALROOT){_S}++(?:\?\?{_S}++)?)?"
            rf"(?:(?i:UNC)|(?i:Device)){_S}++[^/\r\n\"'`<>\\]++{_S}++{_WIN_USERS}")
_WSL_BODY = rf"(?i:wsl(?:\.localhost|\$)){_S}++[^/\r\n\"'`<>\\]++{_S}++(?i:home)(?:/++{_ACCT}|\\++{_H_ACCT})"
_UNC_BODY = rf"[^/\r\n\"'`<>\\]++{_S}++(?:(?i:Users){_S}++{_U_ACCT}|(?i:home)(?:/++{_ACCT}|\\++{_H_ACCT}))"
_WIN_DRIVE = rf"(?:{_S}{{2}}[?.]{_S}++)?[A-Za-z][:|](?:{_S}++|\.{_S}++)?{_WIN_USERS}"
_MIXED_HOME = re.compile(rf"(?<![/\\]){_S}++(?:{_MNT_HOME}|{_POSIX_HOME})|(?<![/\\]){_S}{{2}}(?:{_NT_BODY}|{_WSL_BODY}|{_UNC_BODY})|{_S}{_WIN_DRIVE}")
_FILE_TAIL = rf"(?:{_MNT_HOME}|{_POSIX_HOME}|{_WIN_DRIVE}|{_NT_BODY}|{_WSL_BODY})"
_FILE_URI = (rf"(?i:file:)(?:{_S}{{3,}}+(?:{_FILE_TAIL}|{_UNC_BODY})|{_S}{{2}}(?!{_S})"
             rf"(?:(?:[A-Za-z0-9._-]++{_S}++)?{_FILE_TAIL}|{_UNC_BODY})|{_S}(?!{_S}){_FILE_TAIL}|{_WIN_DRIVE})")
PATH_START = re.compile(rf"(?P<url>{_URL_SKIP})|(?P<home>(?<!\w){_FILE_URI}|(?<![\w.~-]){_WIN_DRIVE}"
                        rf"|(?<![\w./\\~-])(?:/++(?:{_MNT_HOME}|{_POSIX_HOME})|{_S}{{1,2}}{_NT_BODY}|{_S}{{2}}(?:{_WSL_BODY}|{_UNC_BODY}))"
                        rf"|{_S}(?:Users/++{_U_ACCT}|home/++{_ACCT})[^\s/\"'`<>\\]*+\\|\\(?:(?i:Users)\\++{_U_ACCT}|(?i:home)\\++{_H_ACCT}))")

def _is_invis(c, o):
    return o < 0x20 or o == 0x7F or 0x80 <= o <= 0x9F or (
        o >= 0xAD and (unicodedata.category(c) == "Cf" or 0xFE00 <= o <= 0xFE0F or 0xE0100 <= o <= 0xE01EF or 0x180B <= o <= 0x180F))

@functools.lru_cache(maxsize=128)
def _strip_ansi(text, *, nested=True, bare_csi=False, sep=True, skip_strs=True):
    """Single-pass O(N) stack stripper for CSI/OSC/DCS/ISO-2022/VT500/C0/C1/Cf/VS invisibles."""
    if (text.isascii() and not CONTROL.search(text)) or not _NEED_STRIP.search(text): return text
    out, n, i, csi, no_osc, no_str = [], len(text), 0, 0, len(text), len(text)
    def skip_str(pos, osc):
        nonlocal no_osc, no_str
        if pos >= (no_osc if osc else no_str): return pos
        if m := (_OSC_END if osc else _STR_END).search(text, pos): return m.end()
        no_osc, no_str = (min(no_osc, pos), no_str) if osc else (no_osc, min(no_str, pos))
        return pos
    def step_ctrl(pos, d, hdr):
        c, o = text[pos], ord(text[pos])
        if d:
            if c in "\x18\x1a": return pos + 1, 0
            if c == "\x1b" and pos + 1 < n and text[pos + 1] == "[": return pos + 2, d + 1 if nested else 1
            if c == "\x9b" and (bare_csi or (pos + 1 < n and 0x30 <= ord(text[pos + 1]) <= 0x3F)): return pos + 1, d + 1 if nested else 1
            if nested and skip_strs and ((c == "\x1b" and pos + 1 < n and text[pos + 1] == "]") or c == "\x9d"): return skip_str(pos + (2 if c == "\x1b" else 1), True), d
            if 0x40 <= o <= 0x7E: return pos + 1, d - 1
            return (pos + 1, d) if 0x20 <= o <= 0x3F else (pos, 0)
        if c == "\x1b":
            nx = text[pos + 1] if pos + 1 < n else ""
            if nx == "[": return pos + 2, 1
            if nx == "]" or nx in _ESC_STR: return (skip_str(pos + 2, nx == "]") if skip_strs else (str_hdr(pos + 2, nx == "P") if hdr else pos + 2)), 0
            if nx == "\\": return pos + 2, 0
            if nx in "()*+" and pos + 2 < n and 0x30 <= ord(text[pos + 2]) <= 0x7E: return pos + 3, 0
            return pos + 1, 0
        if c == "\x9b": return (pos + 1, 1) if (bare_csi or (pos + 1 < n and 0x30 <= ord(text[pos + 1]) <= 0x3F)) else (pos + 1, 0)
        if c == "\x9d" or c in _C1_STR: return (skip_str(pos + 1, c == "\x9d") if skip_strs else (str_hdr(pos + 1, c == "\x90") if hdr else pos + 1)), 0
        return (pos + 1, 0) if (c not in _WS_CTRL and c != "\n" and _is_invis(c, o)) else None
    def peek_vis(pos):
        v, j, d = [], pos, 0
        while j < n and len(v) < 7:
            if not d and " " <= text[j] <= "~": v.append(text[j].lower()); j += 1
            elif (res := step_ctrl(j, d, False)) is not None: j, d = res; continue
            else: v.append(text[j].lower()); j += 1
            if len(v) == 2 and v[1] not in ":|%" and (v[0] != "f" or v[1] != "i"): break
        return "".join(v)
    def needs_sep(buf, pos):
        if not buf or pos >= n or not ((prev := buf[-1]).isalnum() or prev in "_-.~"): return False
        c = text[pos]
        if c.isalpha() and (c in "fF" or (pos + 1 < n and (text[pos + 1] in ":|%" or ord(text[pos + 1]) < 32 or ord(text[pos + 1]) >= 127))):
            v = peek_vis(pos)
            if v.startswith(("file:", "file%3a")) or (len(v) > 1 and (v[1] in ":|" or v[1:4] in ("%3a", "%7c")) and not (v[0] == "e" and len(buf) >= 3 and "".join(buf[-3:]).lower() == "fil" and (len(buf) == 3 or not buf[-4].isalpha()))): return True
        if (c in "/\\" or text[pos:pos + 3].lower() in ("%2f", "%5c")) and not ((tl := "".join(buf[-48:]).lower()) and any(k in tl for k in _CONT_WORDS) and _CONT_PATH.search(tl)): return True
        lo = len(buf)
        if lo >= 108 and (c.isalnum() or c in "_-") and (
            (prev == "A" and buf[-2] == "A" and (buf[-108] == "s" or (lo >= 110 and buf[-110] == "s")))
            or (lo >= 132 and ((buf[-66] == "T" and buf[-59] == "J") or (lo >= 148 and buf[-82] == "T" and buf[-75] == "J")))
        ): return bool(_KEY_TAIL.search("".join(buf[-167:])))
        return False
    def str_hdr(pos, dcs):
        if dcs: return m.end() if (m := _DCS_HDR.match(text, pos)) and needs_sep(["x"], m.end()) else pos
        j = pos
        while j < n and text[j] in "0123456789;": j += 1
        return j if j > pos and text[j - 1] != ";" and needs_sep(["x"], j) else pos
    while i < n:
        c = text[i]
        if not csi and " " <= c <= "~": out.append(c); i += 1; continue
        if not csi and c in _WS_CTRL: out.append(" "); i += 1; continue
        if not csi and c == "\n": out.append(c); i += 1; continue
        if (res := step_ctrl(i, csi, True)) is not None:
            ni, ncsi = res
            if ni == i and not ncsi: csi = 0; continue
            i, csi = ni, ncsi
            if sep and not csi and needs_sep(out, i): out.append(" ")
        else: out.append(c); i += 1
    return "".join(out)

def _clean(text):
    return text if text.isascii() else unicodedata.normalize("NFKC", text).translate(_HOMOGLYPHS)

def _norm(s):
    s = _clean(s)
    return _FILE_USERINFO.sub(r"\1", s) if "@" in s else s

def _decode_hex(m):
    hx = m.group(1) or m.group(2) or m.group(3) or m.group(4)
    if hx is not None:
        cp = int(hx, 16)
        return chr(cp) if (0 <= cp <= 0x10FFFF and not (0xD800 <= cp <= 0xDFFF)) else m.group(0)
    try: return unicodedata.lookup(m.group(5))
    except KeyError: return m.group(0)

def _strip_variants(text):
    seps = (True, False) if any(ch in text for ch in "/\\%:|") else (True,)
    e, c1 = "\x1b[" in text, "\x9b" in text
    base = [(True, False)] + [(False, False)] * (e or c1) + [(True, True), (False, True)] * c1
    ks = (True, False) if any(x in text for x in _STR_INTRO) else (True,)
    return (_strip_ansi(text, nested=n, bare_csi=b, sep=s, skip_strs=k) for k in ks for n, b in base for s in seps)

def _normalize_views(text):
    seen, expanded = {text}, set()
    def emit(s):
        if s not in seen: seen.add(s); yield s
        if "\\" in s:
            sv = s.replace("\\/", "/") if "\\/" in s else ""
            sv = _FILE_USERINFO.sub(r"\1", sv) if "@" in sv else sv
            for b in (_BOUNDARY_ESC.sub(" ", s), *((sv, _BOUNDARY_ESC.sub(" ", sv)) if sv else ())):
                if b not in seen: seen.add(b); yield b
    cleaned, seeds = _clean(text), []
    yield from emit(cleaned)
    for s in _strip_variants(cleaned):
        if s not in seen: seeds.append(s)
        yield from emit(s)
    for base in (cleaned, *seeds):
        v0 = _norm(base); yield from emit(v0); frontier = [v0]
        for _ in range(2):
            nxt_front = []
            for v in frontier:
                if v in expanded or ("%" not in v and "\\" not in v): continue
                expanded.add(v)
                raw = unquote(v) if "%" in v else v
                u1 = _HEX_ESC.sub(_decode_hex, raw) if "\\" in raw else raw
                u2 = _HEX_ESC.sub(_decode_hex, raw.replace("\\\\", "\\")) if "\\\\" in raw else u1
                for nxt in ((u1,) if u2 == u1 else (u1, u2)):
                    cands = (nxt, *_strip_variants(_clean(nxt))) if _NEED_STRIP.search(nxt) else (nxt,)
                    for raw_c in cands:
                        c = _norm(raw_c); yield from emit(c)
                        if c != v and c not in expanded and len(nxt_front) < 16 and ("%" in c or "\\" in c): nxt_front.append(c)
            if not nxt_front: break
            frontier = nxt_front

def _match_home(text):
    if not _HOME_HINT.search(text): return False
    ms = list(PATH_START.finditer(text))
    for idx, m in enumerate(ms):
        if m.group("home") is not None: return True
        if m.end() < len(text) and text[m.end()] == "\\":
            sl = m.group(0).find("/", m.group(0).find("://") + 3)
            lim = ms[idx + 1].start() if idx + 1 < len(ms) else len(text)
            if _MIXED_HOME.search(text[m.start() + sl if sl != -1 else m.end():_TOKEN_TAIL.match(text, m.end(), lim).end()]): return True
    return False


def has_home_path(text):
    """Return True iff text contains a personal home-directory path (plain, URI, or normalized encoding)."""
    if _match_home(text): return True
    if text.isascii() and "%" not in text and "\\" not in text and not CONTROL.search(text) and not ("@" in text and "file:" in text.lower()): return False
    return any(_match_home(v) for v in _normalize_views(text))

def _has_key(text):
    if KEYS.search(text): return True
    if text.isascii() and "%" not in text and "\\" not in text and not CONTROL.search(text): return False
    return any(KEYS.search(v) for v in _normalize_views(text))

def shown(text, also="\\|`"):
    """Format author-chosen text safely on one line, redacting personal home paths and key shapes (#959)."""
    text = str(text)
    if has_home_path(text): return "[redacted home-directory path]"
    text = KEYS.sub("[redacted]", text) if KEYS.search(text) else text
    if _has_key(text): return "[redacted]"
    return "".join(c if c.isprintable() and c not in also and c not in "<>" else
                   f"\\x{ord(c):02x}" if ord(c) < 256 else f"\\u{ord(c):04x}" if ord(c) < 65536 else f"\\U{ord(c):08x}"
                   for c in text).replace("##[", "#\\x23[")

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
        if hk: found.append(f"key shape at {label}:{i}")
        if hh: found.append(f"home-directory path at {label}:{i} (use a relative path or an environment variable)")
    return found

def scan_change(tree, changes, messages=(), his=lambda path: False):
    """changes: (status, path) of the change; messages: its commit messages; his(path): the caller's word that a
    path is the founder's own, the ONLY paths left unopened and untested. -> the findings, [] when clean."""
    found = []
    for k, (status, path) in enumerate(changes, 1):
        if his(path): continue
        if CONTROL.search(path): found.append(f"control character in a path name (changed path {k} of {len(changes)})"); continue
        safe = KEYS.sub("[redacted]", path)
        redacted = has_home_path(path) or _has_key(safe)
        label = f"changed path {k} of {len(changes)}" if redacted else safe
        found += scan_text(label if redacted else f"the name of {label!r}", path)
        if status[:1] == "D": continue
        try:
            st = os.lstat(full := os.path.join(tree, path))
            if stat.S_ISLNK(st.st_mode):
                target = os.readlink(full)
                found += ([f"control character in symlink target of {label}"] if CONTROL.search(target) else scan_text(f"symlink target of {label}", target))
            elif stat.S_ISREG(st.st_mode):
                with open(full, encoding="utf-8", errors="replace") as fh: found += scan_text(label, fh.read())
        except FileNotFoundError: continue
        except OSError: found.append(f"unreadable changed path {k} of {len(changes)}")
    for k, message in enumerate(messages, 1): found += scan_text(f"commit message {k}", message)
    return found
