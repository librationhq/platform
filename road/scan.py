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

KEYS = re.compile(
    r"AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----|gh[pousr]_[A-Za-z0-9]{30,}"
    r"|xox[abpr]-[A-Za-z0-9-]{10,}|sk-[A-Za-z0-9]{32,}|AIza[0-9A-Za-z_-]{35}"
    # OpenAI (Gitleaks v8.30.0 + TruffleHog 4ef51f69) and Anthropic (Gitleaks v8.30.0 + OpenClaw b8b06c48).
    r"|sk-(?:proj|svcacct|service|admin)-(?:[A-Za-z0-9_-]{74}|[A-Za-z0-9_-]{58})"
    r"T3BlbkFJ(?:[A-Za-z0-9_-]{74}|[A-Za-z0-9_-]{58})(?![A-Za-z0-9_-])"
    r"|sk-ant-(?:api03|admin01)-[A-Za-z0-9_-]{93}AA(?![A-Za-z0-9_-])"
    r"|sk-ant-oat01-[A-Za-z0-9_-]{67,}"
)
CONTROL, _HOME_HINT = re.compile(r"[\x00-\x1f\x7f]"), re.compile(r"(?i:users|home)")
_NEED_STRIP = re.compile(r"[\x00-\x09\x0b-\x1f\x7f-\x9f\u00ad\u180b-\u180f\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufe00-\ufe0f\ufeff\U000e0100-\U000e01ef]|[^\x00-\x7f]")
_FILE_USERINFO = re.compile(r"(?i:(file:[\\/]{2,}+))(?:[^/\r\n\"'`<>\\\s@]++@)++")
_HEX_ESC = re.compile(r"\\(?:x([0-9A-Fa-f]{2})|u([0-9A-Fa-f]{4})|u\{([0-9A-Fa-f]{1,6})\}|U([0-9A-Fa-f]{8})|N\{([^{}\r\n]{1,128})\})")
_BOUNDARY_ESC = re.compile(r"\\[nrtfv](?=(?:[/\\]|(?i:file:)|[A-Za-z]:))")
_HOMOGLYPHS = str.maketrans({"\u2044": "/", "\u2215": "/", "\uff0f": "/", "\u29f8": "/", "\u2216": "\\", "\u29f9": "\\", "\uff3c": "\\", "\uff1a": ":"})
_ESC_STR, _C1_STR, _WS_CTRL = {"P", "X", "^", "_"}, {"\x90", "\x98", "\x9e", "\x9f"}, "\t\r\x0b\x0c\x85"
_STR_INTRO = ("\x1b]", "\x1bP", "\x1bX", "\x1b^", "\x1b_", "\x90", "\x98", "\x9d", "\x9e", "\x9f")
_OSC_END, _STR_END = re.compile(r"[\x07\x9c\x18\x1a]|\x1b\\"), re.compile(r"[\x9c\x18\x1a]|\x1b\\")
_CONT_PATH = re.compile(r"(?i:(?:[/\\:|]|%2f|%5c)(?:users|home)|(?<![\w.~-])(?:[/\\]|%2f|%5c)(?:private|var"
                        r"|mnt(?:(?:/|%2f)+[a-z])?|cygdrive(?:(?:/|%2f)+[a-z])?|system(?:(?:/|%2f)+volumes(?:(?:/|%2f)+data)?)?"
                        r"|volumes(?:(?:/|%2f)+[^/\s\\]+)?|wsl(?:\.localhost|\$)(?:[/\\][^/\s\\]+)?))\Z")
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

def _peek_vis(text, i, lim=7):
    out, n, j = [], len(text), i
    while j < n and len(out) < lim and j - i < 40:
        c, o = text[j], ord(text[j])
        if c == "\x1b" and j + 1 < n and text[j + 1] == "[":
            j += 2
            while j < n and 0x20 <= ord(text[j]) <= 0x3F: j += 1
            j += (j < n and 0x40 <= ord(text[j]) <= 0x7E)
        elif o < 0x20 or o == 0x7F or 0x80 <= o <= 0x9F or (o >= 0xAD and unicodedata.category(c) == "Cf"): j += 1
        else: out.append(c); j += 1
    return "".join(out).lower()

def _needs_sep(out, text, i):
    if not out or not (out[-1].isalnum() or out[-1] == "_") or i >= len(text): return False
    c = text[i]
    if c.isalpha() and (c in "fF" or (i + 1 < len(text) and (text[i + 1] in ":|%" or ord(text[i + 1]) < 32 or ord(text[i + 1]) >= 127))):
        v = _peek_vis(text, i)
        if v.startswith(("file:", "file%3a")) or (len(v) > 1 and (v[1] in ":|" or v[1:4] in ("%3a", "%7c"))): return True
    return (c in "/\\" or text[i:i + 3].lower() in ("%2f", "%5c")) and not _CONT_PATH.search("".join(out[-48:]))

@functools.lru_cache(maxsize=32)
def _strip_ansi(text, *, nested=True, bare_csi=False, sep=True, skip_strs=True):
    """Single-pass O(N) stack stripper for CSI/OSC/DCS/ISO-2022/VT500/C0/C1/Cf/VS invisibles."""
    if (text.isascii() and not CONTROL.search(text)) or not _NEED_STRIP.search(text): return text
    out, n, i, csi, no_osc, no_str = [], len(text), 0, 0, False, False
    def skip_str(pos, osc):
        nonlocal no_osc, no_str
        if no_osc if osc else no_str: return pos
        if m := (_OSC_END if osc else _STR_END).search(text, pos): return m.end()
        no_osc, no_str = (True, no_str) if osc else (no_osc, True)
        return pos
    def str_hdr(pos, dcs):
        j = pos
        while j < n and text[j] in "0123456789;": j += 1
        if j == pos or text[j - 1] == ";": return pos
        if dcs and j < n and 0x40 <= ord(text[j]) <= 0x7E and _needs_sep(["x"], text, j + 1): return j + 1
        return j if _needs_sep(["x"], text, j) else pos

    while i < n:
        c, o = text[i], ord(text[i])
        if csi:
            if c in "\x18\x1a": csi, i = 0, i + 1
            elif c == "\x1b" and i + 1 < n and text[i + 1] == "[": csi, i = (csi + 1 if nested else 1), i + 2
            elif c == "\x9b" and (bare_csi or (i + 1 < n and 0x30 <= ord(text[i + 1]) <= 0x3F)): csi, i = (csi + 1 if nested else 1), i + 1
            elif nested and skip_strs and ((c == "\x1b" and i + 1 < n and text[i + 1] == "]") or c == "\x9d"): i = skip_str(i + (2 if c == "\x1b" else 1), True)
            elif 0x40 <= o <= 0x7E: csi, i = csi - 1, i + 1
            elif 0x20 <= o <= 0x3F: i += 1
            else: csi = 0; continue
            if sep and not csi and _needs_sep(out, text, i): out.append(" ")
            continue
        if c == "\x1b":
            nxt = text[i + 1] if i + 1 < n else ""
            if nxt == "[": csi, i = 1, i + 2; continue
            if nxt == "]" or nxt in _ESC_STR: i = skip_str(i + 2, nxt == "]") if skip_strs else str_hdr(i + 2, nxt == "P")
            elif nxt == "\\": i += 2
            elif nxt in "()*+" and i + 2 < n and 0x30 <= ord(text[i + 2]) <= 0x7E: i += 3
            else: i += 1
        elif c == "\x9b":
            if bare_csi or (i + 1 < n and 0x30 <= ord(text[i + 1]) <= 0x3F): csi, i = 1, i + 1; continue
            i += 1
        elif c == "\x9d" or c in _C1_STR: i = skip_str(i + 1, c == "\x9d") if skip_strs else str_hdr(i + 1, c == "\x90")
        elif c in _WS_CTRL: out.append(" "); i += 1; continue
        elif c == "\n": out.append(c); i += 1; continue
        elif o < 0x20 or o == 0x7F or 0x80 <= o <= 0x9F or (
            o >= 0xAD and (unicodedata.category(c) == "Cf" or 0xFE00 <= o <= 0xFE0F
                           or 0xE0100 <= o <= 0xE01EF or 0x180B <= o <= 0x180F)
        ): i += 1
        else: out.append(c); i += 1; continue
        if sep and _needs_sep(out, text, i): out.append(" ")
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
    seps = (True, False) if ("/" in text or "\\" in text or "%" in text or ":" in text) else (True,)
    e, c1 = "\x1b[" in text, "\x9b" in text
    modes = [(True, False, True)]
    if e or c1: modes.append((False, False, True))
    if c1: modes += [(True, True, True), (False, True, True)]
    if any(x in text for x in _STR_INTRO):
        modes += [(True, False, False), *((False, False, False),) * e, *((True, True, False),) * c1, *((False, True, False),) * (e and c1)]
    return (_strip_ansi(text, nested=n, bare_csi=b, sep=s, skip_strs=k) for n, b, k in modes for s in seps)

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
                nxt = (unquote(v) if "%" in v else v).replace("\\\\", "\\")
                if "\\" in nxt: nxt = _HEX_ESC.sub(_decode_hex, nxt)
                cands = tuple(_strip_variants(_clean(nxt))) if _NEED_STRIP.search(nxt) else (nxt,)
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
