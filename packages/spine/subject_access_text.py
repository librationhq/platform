"""Single-pass O(N) shared text scanner, redactor, and residual-leak verifier (PR-504b).

Architecture
------------
Both ``redact_text`` and ``find_residual_leaks`` call the exact same canonical
span engine ``scan_text_spans``. Because redaction and verification share one
deterministic scanner, redactor<->verifier drift is structurally impossible.

Every detector runs in strict worst-case O(N) time without nested-quantifier
backtracking:
1. O(N) Unicode/invisible projection with exact original-string index mapping.
2. O(N) URI & messaging-link scanner (tel/sms/smsto/mms/mmsto/mailto/callto/
   facetime/facetime-audio/tg/t.me/viber/skype/sip/sips/whatsapp/wa.me/
   whatsapp.com with arbitrary-length query strings in any parameter order).
3. O(N) plain, percent-encoded, glued, and token-stream obfuscated email
   scanner.
4. O(N) phone scanner (international, UK/EU trunk-zero, national, unmatched
   closing paren, extensions, Unicode digits including U+3007, exotic dashes)
   with false-positive guards for dates, timestamps, UUIDs, IPv4, decimals,
   and short numbers.
5. O(N) @handle and case-insensitive ``reporter-of:<id>`` scanner.

Priority Law (W6-3)
-------------------
``implicated_identities`` ALWAYS wins over ``own_identities`` and
``own_report_ids``. Only an exact, cleanly delimited, non-stealth span matching
own allowlists (and never ``redaction_marker``) is preserved.

Pure Python standard library only.
"""

from __future__ import annotations

from collections.abc import Collection
from dataclasses import dataclass
import unicodedata
from urllib.parse import parse_qsl, unquote

DEFAULT_REDACTION_MARKER: str = "[REDACTED]"

__all__ = (
    "DEFAULT_REDACTION_MARKER",
    "FindingSpan",
    "find_residual_leaks",
    "redact_text",
    "scan_text_spans",
)


@dataclass(frozen=True)
class FindingSpan:
    """Non-overlapping leak span in original string coordinates (value-free)."""

    start: int
    end: int
    kind: str


@dataclass(frozen=True)
class _RawSpan:
    norm_start: int
    norm_end: int
    kind: str
    canonical: str
    allowable: bool
    extra_keys: tuple[str, ...] = ()


# ---------------------------------------------------------------------------
# Strict ASCII lowercasing (NEVER str.casefold() so U+017F never folds to 's')
# ---------------------------------------------------------------------------

_ASCII_LOWER_TABLE = str.maketrans(
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
    "abcdefghijklmnopqrstuvwxyz",
)
_ASCII_NORM_TABLE = str.maketrans(
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ\t\v\f\r",
    "abcdefghijklmnopqrstuvwxyz   \n",
)


def _ascii_lower(text: str) -> str:
    """Lowercase ASCII A-Z only; preserve all non-ASCII code points verbatim."""
    return text.translate(_ASCII_LOWER_TABLE)


# ---------------------------------------------------------------------------
# Unicode projection tables (invisibles, digits, exotic separators, homoglyphs)
# ---------------------------------------------------------------------------

_EXTRA_INVISIBLE_CPS: frozenset[int] = frozenset(
    {
        0x034F,  # COMBINING GRAPHEME JOINER
        0x115F,  # HANGUL CHOSEONG FILLER
        0x1160,  # HANGUL JUNGSEONG FILLER
        0x180B,  # MONGOLIAN FREE VARIATION SELECTOR ONE
        0x180C,  # MONGOLIAN FREE VARIATION SELECTOR TWO
        0x180D,  # MONGOLIAN FREE VARIATION SELECTOR THREE
        0x180F,  # MONGOLIAN FREE VARIATION SELECTOR FOUR
        0x3164,  # HANGUL FILLER
        0xFFA0,  # HALFWIDTH HANGUL FILLER
    }
)

_EXOTIC_PHONE_SEPS: frozenset[int] = frozenset(
    {
        0x00B7,  # MIDDLE DOT
        0x02D7,  # MODIFIER LETTER MINUS SIGN
        0x2022,  # BULLET
        0x2024,  # ONE DOT LEADER
        0x2027,  # HYPHENATION POINT
        0x2212,  # MINUS SIGN
        0x2219,  # BULLET OPERATOR
        0x22C5,  # DOT OPERATOR
        0x2500,  # BOX DRAWINGS LIGHT HORIZONTAL
        0x2501,  # BOX DRAWINGS HEAVY HORIZONTAL
        0x25E6,  # WHITE BULLET
        0x2796,  # HEAVY MINUS SIGN
        0x2E31,  # WORD SEPARATOR MIDDLE DOT
        0x3002,  # IDEOGRAPHIC FULL STOP
        0x30FB,  # KATAKANA MIDDLE DOT
        0x30FC,  # KATAKANA-HIRAGANA PROLONGED SOUND MARK
        0xA789,  # MODIFIER LETTER COLON
        0xFF0E,  # FULLWIDTH FULL STOP
        0xFF65,  # HALFWIDTH KATAKANA MIDDLE DOT
        0xFF70,  # HALFWIDTH KATAKANA-HIRAGANA PROLONGED SOUND MARK
    }
)

_COLON_LOOKALIKES: frozenset[int] = frozenset(
    {
        0x02D0,  # MODIFIER LETTER TRIANGULAR COLON
        0x2236,  # RATIO
        0xA789,  # MODIFIER LETTER COLON
        0xFE13,  # PRESENTATION FORM FOR VERTICAL COLON
        0xFE55,  # SMALL COLON
        0xFF1A,  # FULLWIDTH COLON
    }
)

_PLUS_LOOKALIKES: frozenset[int] = frozenset(
    {
        0x2795,  # HEAVY PLUS SIGN
        0xFE62,  # SMALL PLUS SIGN
        0xFF0B,  # FULLWIDTH PLUS SIGN
    }
)

# Visual homoglyphs mapped ONLY for leak detection/redaction, NEVER for own-allowlist.
# Explicitly excludes U+017F (Latin Small Letter Long S) to avoid casefold scheme confusion.
_CONFUSABLE_MAP: dict[str, str] = {
    # Cyrillic lowercase & uppercase
    "\u0430": "a", "\u0410": "a",
    "\u0432": "b", "\u0412": "b",
    "\u0441": "c", "\u0421": "c",
    "\u0501": "d", "\u0500": "d",
    "\u0435": "e", "\u0415": "e",
    "\u0451": "e", "\u0401": "e",
    "\u0454": "e", "\u0404": "e",
    "\u0261": "g",
    "\u04bb": "h", "\u04ba": "h",
    "\u043d": "h", "\u041d": "h",
    "\u0456": "i", "\u0406": "i",
    "\u0457": "i", "\u0407": "i",
    "\u04cf": "i", "\u04c0": "i",
    "\u0458": "j", "\u0408": "j",
    "\u043a": "k", "\u041a": "k",
    "\u049b": "k", "\u049a": "k",
    "\u043c": "m", "\u041c": "m",
    "\u043e": "o", "\u041e": "o",
    "\u0440": "p", "\u0420": "p",
    "\u051b": "q", "\u051a": "q",
    "\u0455": "s", "\u0405": "s",
    "\u0442": "t", "\u0422": "t",
    "\u0443": "y", "\u0423": "y",
    "\u04af": "y", "\u04ae": "y",
    "\u0475": "v", "\u0474": "v",
    "\u051d": "w", "\u051c": "w",
    "\u0445": "x", "\u0425": "x",
    # Greek lowercase & uppercase
    "\u03b1": "a", "\u0391": "a",
    "\u03b2": "b", "\u0392": "b",
    "\u03b5": "e", "\u0395": "e",
    "\u0396": "z",
    "\u0397": "h",
    "\u03b9": "i", "\u0399": "i",
    "\u03ba": "k", "\u039a": "k",
    "\u03bc": "m", "\u039c": "m",
    "\u03bd": "v", "\u039d": "n",
    "\u03bf": "o", "\u039f": "o",
    "\u03c1": "p", "\u03a1": "p",
    "\u03c2": "c", "\u03f2": "c", "\u03f9": "c",
    "\u03c4": "t", "\u03a4": "t",
    "\u03c5": "u", "\u03a5": "u",
    "\u03c7": "x", "\u03a7": "x",
    "\u03c9": "w",
}


def _is_invisible(cp: int, cat: str) -> bool:
    return (
        cat == "Cf"
        or (0xFE00 <= cp <= 0xFE0F)
        or (0xE0100 <= cp <= 0xE01EF)
        or cp in _EXTRA_INVISIBLE_CPS
    )


class _ProjectedText:
    """O(N) normalized projection of an input string with exact index mapping."""

    __slots__ = (
        "orig",
        "norm",
        "confusable",
        "phone_view",
        "_identity",
        "_orig_start",
        "_stealth_prefix",
    )

    def __init__(self, text: str) -> None:
        self.orig = text
        if text.isascii():
            norm = text.translate(_ASCII_NORM_TABLE)
            self.norm = norm
            self.confusable = norm
            self.phone_view = norm
            self._identity = True
            self._orig_start: list[int] = []
            self._stealth_prefix: list[int] = []
            return

        self._identity = False
        norm_chars: list[str] = []
        conf_chars: list[str] = []
        phone_chars: list[str] = []
        orig_start: list[int] = []
        stealth_prefix: list[int] = [0]
        stealth_count = 0

        for idx, ch in enumerate(text):
            cp = ord(ch)
            if cp < 128:
                if 65 <= cp <= 90:
                    nc = chr(cp + 32)
                elif ch in ("\t", "\v", "\f"):
                    nc = " "
                elif ch == "\r":
                    nc = "\n"
                else:
                    nc = ch
                norm_chars.append(nc)
                conf_chars.append(nc)
                phone_chars.append(nc)
                orig_start.append(idx)
                stealth_prefix.append(stealth_count)
                continue

            cat = unicodedata.category(ch)
            if _is_invisible(cp, cat):
                continue

            if ch in ("\u2028", "\u2029", "\u0085"):
                norm_chars.append("\n")
                conf_chars.append("\n")
                phone_chars.append("\n")
                orig_start.append(idx)
                stealth_prefix.append(stealth_count)
                continue

            if ch.isspace():
                norm_chars.append(" ")
                conf_chars.append(" ")
                phone_chars.append(" ")
                orig_start.append(idx)
                stealth_prefix.append(stealth_count)
                continue

            is_stealth = False
            # Fullwidth ASCII U+FF01..U+FF5E
            if 0xFF01 <= cp <= 0xFF5E:
                ascii_ch = chr(cp - 0xFEE0)
                nc = _ascii_lower(ascii_ch)
                cc = nc
                pc = "-" if nc == "." else nc
                is_stealth = True
            elif cat == "Nd":
                d = str(unicodedata.digit(ch))
                nc = d
                cc = d
                pc = d
                is_stealth = True
            elif cp == 0x3007:  # Ideographic Number Zero 〇
                nc = "0"
                cc = "0"
                pc = "0"
                is_stealth = True
            elif cp in _PLUS_LOOKALIKES:
                nc = "+"
                cc = "+"
                pc = "+"
                is_stealth = True
            elif cp in _COLON_LOOKALIKES:
                nc = ch
                cc = ":"
                pc = "-" if cp in _EXOTIC_PHONE_SEPS else ch
                is_stealth = True
            elif cat == "Pd" or cp in _EXOTIC_PHONE_SEPS:
                nc = ch
                cc = ch
                pc = "-"
                is_stealth = True
            elif ch in _CONFUSABLE_MAP:
                nc = ch
                cc = _CONFUSABLE_MAP[ch]
                pc = ch
                is_stealth = True
            else:
                # Preserve non-ASCII letters (including U+017F Long S) verbatim.
                nc = ch
                cc = ch
                pc = ch

            if is_stealth:
                stealth_count += 1
            norm_chars.append(nc)
            conf_chars.append(cc)
            phone_chars.append(pc)
            orig_start.append(idx)
            stealth_prefix.append(stealth_count)

        self.norm = "".join(norm_chars)
        self.confusable = "".join(conf_chars)
        self.phone_view = "".join(phone_chars)
        self._orig_start = orig_start
        self._stealth_prefix = stealth_prefix

    def orig_span(self, ns: int, ne: int) -> tuple[int, int]:
        if self._identity:
            return ns, ne
        return self._orig_start[ns], self._orig_start[ne - 1] + 1

    def is_stealth(self, ns: int, ne: int) -> bool:
        """True if [ns, ne) contained any dropped invisible char or non-ASCII transform."""
        if self._identity:
            return False
        os_, oe_ = self._orig_start[ns], self._orig_start[ne - 1] + 1
        if (oe_ - os_) != (ne - ns):
            return True
        return self._stealth_prefix[ne] > self._stealth_prefix[ns]


# ---------------------------------------------------------------------------
# Character sets & constants
# ---------------------------------------------------------------------------

_ASCII_LETTERS = frozenset("abcdefghijklmnopqrstuvwxyz")
_ASCII_DIGITS = frozenset("0123456789")
_HEX_CHARS = frozenset("0123456789abcdef")
_HEX_LETTERS = frozenset("abcdef")
_ALNUM = _ASCII_LETTERS | _ASCII_DIGITS
_ID_BOUNDARY = _ALNUM | frozenset("_-")
_EMAIL_LOCAL_CHARS = _ALNUM | frozenset("._%+-")
_EMAIL_DOMAIN_CHARS = _ALNUM | frozenset(".-")
_HANDLE_BODY_CHARS = _ALNUM | frozenset("_")
_URL_STOP_CHARS = frozenset(" \n\"'<>")
_URL_TRIM_RIGHT = frozenset(".,;:!?)]}>")
_REPORTER_STOP_CHARS = frozenset(" \n\"'<>()[]{},;!?")

_COLON_SCHEMES_BY_FIRST: dict[str, tuple[str, ...]] = {
    "c": ("callto:",),
    "f": ("facetime-audio:", "facetime:"),
    "m": ("mailto:", "mmsto:", "mms:"),
    "s": ("smsto:", "sms:", "sips:", "sip:", "skype:"),
    "t": ("tel:", "tg://"),
    "v": ("viber://",),
    "w": ("whatsapp:",),
}

_PHONE_TARGET_SCHEMES = frozenset(
    {"tel:", "sms:", "smsto:", "mms:", "mmsto:", "callto:", "facetime:", "facetime-audio:"}
)

_BARE_MSG_HOSTS_BY_FIRST: dict[str, tuple[str, ...]] = {
    "a": ("api.whatsapp.com/", "api.whatsapp.com?"),
    "c": ("chat.whatsapp.com/", "chat.whatsapp.com?"),
    "m": ("m.whatsapp.com/", "m.whatsapp.com?"),
    "t": ("t.me/",),
    "w": (
        "wa.me/",
        "wa.me?",
        "whatsapp.com/",
        "whatsapp.com?",
        "www.whatsapp.com/",
        "www.whatsapp.com?",
        "web.whatsapp.com/",
        "web.whatsapp.com?",
    ),
}

_KIND_PRIORITY: dict[str, int] = {
    "uri": 5,
    "reporter_ref": 4,
    "email": 3,
    "phone": 2,
    "handle": 1,
}

_COMMON_EMAIL_TLDS: frozenset[str] = frozenset(
    {
        "edu", "org", "com", "net", "gov", "mil", "io", "co", "uk", "de",
        "fr", "ca", "au", "jp", "in", "us", "eu", "info", "biz", "me",
        "app", "dev", "ai", "xyz", "test", "example", "invalid",
    }
)

_AT_STOPWORDS: frozenset[str] = frozenset(
    {
        "a", "an", "and", "are", "as", "at", "available", "back", "be",
        "been", "begin", "but", "by", "check", "closed", "currently",
        "down", "end", "even", "for", "found", "from", "here", "hosted",
        "if", "in", "is", "just", "listed", "live", "located", "look",
        "looking", "meet", "not", "now", "on", "online", "only", "open",
        "or", "out", "over", "posted", "published", "see", "seen", "start",
        "stay", "still", "stop", "study", "than", "the", "then", "there",
        "to", "up", "visit", "wait", "was", "were", "with", "work",
    }
)


# ---------------------------------------------------------------------------
# Phone canonicalization helpers
# ---------------------------------------------------------------------------

def _phone_canonical_keys(
    digits: str,
    *,
    has_plus: bool,
    trunk_zero_group_idx: int = -1,
    groups: tuple[str, ...] = (),
    ext: str = "",
) -> tuple[str, tuple[str, ...]]:
    """Build canonical lookup keys for a phone number (incl. trunk-zero & ext)."""
    keys: list[str] = []
    primary = f"+{digits}" if has_plus else digits
    keys.append(primary)
    if has_plus:
        keys.append(digits)
    if ext:
        keys.append(f"{primary};ext={ext}")
        keys.append(f"{digits};ext={ext}")

    # UK/EU trunk-zero stripping: e.g. +CC (0AA) NNN NNNN or +CC (0) AA NNN NNNN -> +CCAANNNNNNN
    if has_plus and trunk_zero_group_idx == 1 and len(groups) >= 2:
        cc = groups[0]
        g1 = groups[1]
        if g1.startswith("0"):
            rest = g1[1:] + "".join(groups[2:])
            if rest:
                stripped = f"{cc}{rest}"
                keys.append(f"+{stripped}")
                keys.append(stripped)
                if ext:
                    keys.append(f"+{stripped};ext={ext}")
    elif has_plus and len(digits) >= 10:
        # Also normalize bare +CC0... where CC is 2-digit European/UK code (e.g. 44, 33, 49, 39, 31)
        if len(groups) >= 2 and groups[1].startswith("0"):
            stripped = groups[0] + groups[1][1:] + "".join(groups[2:])
            keys.append(f"+{stripped}")
            keys.append(stripped)

    # NANP +1XXXXXXXXXX <-> XXXXXXXXXX for implicated matching
    if has_plus and len(digits) == 11 and digits.startswith("1"):
        keys.append(digits[1:])

    deduped = tuple(dict.fromkeys(keys))
    if ext:
        primary_with_ext = f"{primary};ext={ext}"
        return primary_with_ext, deduped
    return primary, deduped


def _extract_phone_keys_from_raw(raw: str) -> tuple[str, ...]:
    """Extract normalized phone keys from a raw phone-like parameter string."""
    proj = _ProjectedText(raw)
    pv = proj.phone_view.strip()
    if not pv:
        return ()
    has_plus = pv.startswith("+")
    groups: list[str] = []
    cur: list[str] = []
    trunk_idx = -1
    in_paren = False
    for ch in pv:
        if ch in _ASCII_DIGITS:
            cur.append(ch)
        else:
            if cur:
                if in_paren and len(groups) == 1 and cur[0] == "0":
                    trunk_idx = 1
                groups.append("".join(cur))
                cur = []
            if ch == "(":
                in_paren = True
            elif ch == ")":
                in_paren = False
            elif ch in (";", "x", "e"):
                break
    if cur:
        groups.append("".join(cur))
    digits = "".join(groups)
    if not (7 <= len(digits) <= 15):
        return ()
    _, keys = _phone_canonical_keys(
        digits,
        has_plus=has_plus,
        trunk_zero_group_idx=trunk_idx,
        groups=tuple(groups),
    )
    # Also include +digits if raw was bare 11-15 digit international (e.g. wa.me/12015550142)
    out = list(keys)
    if not has_plus and 10 <= len(digits) <= 15:
        out.append(f"+{digits}")
        if len(digits) == 11 and digits.startswith("1"):
            out.append(digits[1:])
    return tuple(dict.fromkeys(out))


# ---------------------------------------------------------------------------
# Detector 1: Single-Pass O(N) URI & Messaging-Link Scanner
# ---------------------------------------------------------------------------

def _trim_url_end(s: str, start: int, end: int) -> int:
    """Trim trailing unbalanced sentence punctuation in O(trimmed_chars)."""
    while end > start and s[end - 1] in _URL_TRIM_RIGHT:
        ch = s[end - 1]
        if ch == ")" and s.count("(", start, end) >= s.count(")", start, end):
            break
        end -= 1
    return end


def _consume_url_token(s: str, start: int, n: int) -> int:
    end = start
    while end < n and s[end] not in _URL_STOP_CHARS:
        end += 1
    return _trim_url_end(s, start, end)


def _consume_phone_uri_body(pv: str, s: str, start: int, n: int) -> int:
    """Consume a phone-scheme URI target (including spaced phone groups and ;ext=)."""
    end = _consume_url_token(s, start, n)
    # If the target begins with a phone-like character, allow continuation across
    # single spaces into further digit groups (e.g. "tel:+1 201 555 0142").
    if start < end and (pv[start] in _ASCII_DIGITS or pv[start] in ("+", "(")):
        cur = end
        while cur + 1 < n and s[cur] == " ":
            nxt = cur + 1
            if pv[nxt] in _ASCII_DIGITS or (pv[nxt] == "(" and nxt + 1 < n and pv[nxt + 1] in _ASCII_DIGITS):
                cur = _consume_url_token(s, nxt, n)
            else:
                ext_end = _match_extension(s, cur, n)
                if ext_end > cur:
                    cur = ext_end
                break
        end = cur
    return end


def _extract_uri_extra_keys(uri: str) -> tuple[str, ...]:
    """Extract embedded phone/email/handle keys from a URI for implicated matching."""
    keys: list[str] = [uri]
    decoded = _ascii_lower(unquote(uri))
    if decoded != uri:
        keys.append(decoded)

    # Split query part if present (O(len(uri)), NO length cap, NO split("=", 1) bug!)
    q_idx = uri.find("?")
    base = uri[:q_idx] if q_idx >= 0 else uri
    query = uri[q_idx + 1:] if q_idx >= 0 else ""

    # Colon scheme target (e.g. tel:+12015550142;ext=42, mailto:alice@example.org)
    c_idx = base.find(":")
    if c_idx >= 0 and not base.startswith(("http://", "https://")):
        target = base[c_idx + 1:].lstrip("/ ")
        target_dec = _ascii_lower(unquote(target))
        if target_dec:
            keys.append(target_dec)
            if "@" in target_dec:
                for part in target_dec.split(","):
                    part = part.strip()
                    if "@" in part:
                        keys.append(part)
            else:
                keys.extend(_extract_phone_keys_from_raw(target_dec))

    # Messaging web URL path target (e.g. wa.me/12015550142, t.me/alice)
    for host_prefix in ("wa.me/", "t.me/"):
        h_idx = base.find(host_prefix)
        if h_idx >= 0:
            path_part = base[h_idx + len(host_prefix):].strip("/")
            if path_part:
                p_dec = _ascii_lower(unquote(path_part))
                keys.append(p_dec)
                keys.append(f"@{p_dec}")
                keys.extend(_extract_phone_keys_from_raw(p_dec))

    # Query parameters in ANY order (including leading '&' as in help?&phone=...)
    if query:
        for k, v in parse_qsl(query, keep_blank_values=True):
            kl = _ascii_lower(k.strip())
            vl = _ascii_lower(v.strip())
            if not vl:
                continue
            if kl in ("phone", "number", "tel", "to", "cc", "bcc", "domain", "user", "id"):
                keys.append(vl)
                if "@" in vl:
                    for part in vl.split(","):
                        part = part.strip()
                        if "@" in part:
                            keys.append(part)
                else:
                    keys.extend(_extract_phone_keys_from_raw(vl))

    return tuple(dict.fromkeys(keys))


def _scan_uris(proj: _ProjectedText, extra_boundaries: frozenset[int] = frozenset()) -> list[_RawSpan]:
    s = proj.confusable
    pv = proj.phone_view
    n = len(s)
    out: list[_RawSpan] = []
    pos = 0

    while pos < n:
        # Word/token boundary check before URI
        if pos > 0 and s[pos - 1] in _ID_BOUNDARY and pos not in extra_boundaries:
            pos += 1
            continue

        ch = s[pos]

        # 1. http:// or https:// followed by messaging host
        if ch == "h" and (s.startswith("https://", pos) or s.startswith("http://", pos)):
            h_start = pos + (8 if s[pos + 4] == "s" else 7)
            h_end = h_start
            while h_end < n and s[h_end] in _EMAIL_DOMAIN_CHARS:
                h_end += 1
            host = s[h_start:h_end]
            is_msg_host = (
                host in ("wa.me", "t.me", "whatsapp.com")
                or host.endswith(".whatsapp.com")
            )
            if is_msg_host and h_end < n and s[h_end] in ("/", "?"):
                url_end = _consume_url_token(s, h_end, n)
                if url_end > h_end + 1:
                    raw_uri = s[pos:url_end]
                    has_query = "?" in raw_uri
                    out.append(
                        _RawSpan(
                            norm_start=pos,
                            norm_end=url_end,
                            kind="uri",
                            canonical=raw_uri,
                            allowable=(not has_query and not proj.is_stealth(pos, url_end)),
                            extra_keys=_extract_uri_extra_keys(raw_uri),
                        )
                    )
                    pos = url_end
                    continue
            pos = max(h_end, pos + 1)
            continue

        # 2. Bare messaging hosts (wa.me/, t.me/, whatsapp.com?, api.whatsapp.com/, ...)
        bare_prefixes = _BARE_MSG_HOSTS_BY_FIRST.get(ch)
        if bare_prefixes is not None:
            matched_bare = False
            for pref in bare_prefixes:
                if s.startswith(pref, pos):
                    url_end = _consume_url_token(s, pos + len(pref), n)
                    if url_end > pos + len(pref):
                        raw_uri = s[pos:url_end]
                        has_query = "?" in raw_uri
                        out.append(
                            _RawSpan(
                                norm_start=pos,
                                norm_end=url_end,
                                kind="uri",
                                canonical=raw_uri,
                                allowable=(not has_query and not proj.is_stealth(pos, url_end)),
                                extra_keys=_extract_uri_extra_keys(raw_uri),
                            )
                        )
                        pos = url_end
                        matched_bare = True
                        break
            if matched_bare:
                continue

        # 3. Messaging & dialling URI schemes (tel:, sms:, facetime-audio:, tg://, ...)
        schemes = _COLON_SCHEMES_BY_FIRST.get(ch)
        if schemes is not None:
            matched_scheme = False
            for scheme in schemes:
                if not s.startswith(scheme, pos):
                    continue
                after = pos + len(scheme)
                if after >= n:
                    break
                if scheme.endswith("://"):
                    if s[after] in _URL_STOP_CHARS:
                        break
                    url_end = _consume_url_token(s, after, n)
                    if url_end > after:
                        raw_uri = s[pos:url_end]
                        out.append(
                            _RawSpan(
                                norm_start=pos,
                                norm_end=url_end,
                                kind="uri",
                                canonical=raw_uri,
                                allowable=False,
                                extra_keys=_extract_uri_extra_keys(raw_uri),
                            )
                        )
                        pos = url_end
                        matched_scheme = True
                    break

                # Colon scheme (e.g. tel:, sms:, mailto:, sip:, skype:, whatsapp:)
                had_space = False
                target_start = after
                if s[target_start] == " ":
                    # Allow inline space after phone/mailto schemes ONLY if a clear contact follows
                    while target_start < n and s[target_start] == " ":
                        target_start += 1
                    had_space = True
                    if target_start >= n:
                        break
                    if scheme == "mailto:":
                        cand_end = _consume_url_token(s, target_start, n)
                        cand = s[target_start:cand_end]
                        if "@" not in cand and "%40" not in cand:
                            break
                        url_end = cand_end
                    elif scheme in _PHONE_TARGET_SCHEMES:
                        if not (
                            pv[target_start] in _ASCII_DIGITS
                            or pv[target_start] in ("+", "(")
                            or s.startswith("%2b", target_start)
                        ):
                            break
                        url_end = _consume_phone_uri_body(pv, s, target_start, n)
                    else:
                        # Avoid prose false positives like "take a sip: cold water"
                        break
                else:
                    if s[target_start] in _URL_STOP_CHARS or s[target_start] in "()[]{}":
                        break
                    if scheme in _PHONE_TARGET_SCHEMES:
                        url_end = _consume_phone_uri_body(pv, s, target_start, n)
                    else:
                        url_end = _consume_url_token(s, target_start, n)

                if url_end > target_start:
                    raw_uri = s[pos:url_end]
                    has_query = "?" in raw_uri
                    out.append(
                        _RawSpan(
                            norm_start=pos,
                            norm_end=url_end,
                            kind="uri",
                            canonical=raw_uri,
                            allowable=(
                                not had_space
                                and not has_query
                                and not proj.is_stealth(pos, url_end)
                            ),
                            extra_keys=_extract_uri_extra_keys(raw_uri),
                        )
                    )
                    pos = url_end
                    matched_scheme = True
                break
            if matched_scheme:
                continue

        pos += 1

    return out


# ---------------------------------------------------------------------------
# Detector 2: Single-Pass O(N) reporter-of:<id> Scanner
# ---------------------------------------------------------------------------

def _scan_reporter_refs(
    proj: _ProjectedText,
    norm_marker: str,
    extra_boundaries: frozenset[int] = frozenset(),
) -> list[_RawSpan]:
    s = proj.confusable
    norm = proj.norm
    n = len(s)
    needle = "reporter-of:"
    nlen = len(needle)
    out: list[_RawSpan] = []
    pos = 0

    while pos < n:
        idx = s.find(needle, pos)
        if idx < 0:
            break
        if idx > 0 and s[idx - 1] in _ALNUM and idx not in extra_boundaries:
            pos = idx + nlen
            continue
        after = idx + nlen
        spaced = False
        if after < n and s[after] == " ":
            spaced = True
            after += 1
        if after >= n:
            break

        # Explicitly consume reporter-of:<REDACTION_MARKER> (cures R3 marker bypass)
        if norm_marker and norm.startswith(norm_marker, after):
            end = after + len(norm_marker)
            out.append(
                _RawSpan(
                    norm_start=idx,
                    norm_end=end,
                    kind="reporter_ref",
                    canonical=f"reporter-of:{norm_marker}",
                    allowable=False,
                )
            )
            pos = end
            continue

        end = after
        while end < n and s[end] not in _REPORTER_STOP_CHARS:
            end += 1
        while end > after and s[end - 1] in (".", ":"):
            end -= 1

        if end > after:
            rid_norm = norm[after:end]
            is_clean = (
                not spaced
                and not proj.is_stealth(idx, end)
                and rid_norm != norm_marker
                and "@" not in rid_norm
                and "%40" not in rid_norm
            )
            out.append(
                _RawSpan(
                    norm_start=idx,
                    norm_end=end,
                    kind="reporter_ref",
                    canonical=f"reporter-of:{rid_norm}",
                    allowable=is_clean,
                    extra_keys=(rid_norm,),
                )
            )
            pos = end
        else:
            pos = after

    return out


# ---------------------------------------------------------------------------
# Detector 3: Single-Pass O(N) Plain, Percent-Encoded & Glued Email Scanner
# ---------------------------------------------------------------------------

def _is_valid_dotted_domain(dom: str) -> bool:
    if "." not in dom or len(dom) < 4:
        return False
    labels = dom.split(".")
    if len(labels) < 2:
        return False
    for lbl in labels:
        if not lbl or lbl[0] == "-" or lbl[-1] == "-":
            return False
    tld = labels[-1]
    if not (2 <= len(tld) <= 24):
        return False
    return all(c in _ASCII_LETTERS for c in tld)


def _is_valid_pct_domain(dom: str) -> bool:
    if not dom or dom[0] in ".-" or dom[-1] in ".-":
        return False
    if "." in dom:
        return _is_valid_dotted_domain(dom)
    return len(dom) >= 2 and any(c in _ASCII_LETTERS for c in dom)


def _scan_plain_emails(proj: _ProjectedText) -> list[_RawSpan]:
    s = proj.norm
    n = len(s)
    out: list[_RawSpan] = []
    floor = 0
    pos = 0

    while pos < n:
        ch = s[pos]
        at_len = 0
        if ch == "@":
            at_len = 1
        elif ch == "%" and s.startswith("%40", pos):
            at_len = 3
        else:
            pos += 1
            continue

        is_pct = at_len == 3
        # Scan left bounded by floor (pairwise disjoint -> strict O(N))
        l_start = pos
        while l_start > floor and s[l_start - 1] in _EMAIL_LOCAL_CHARS:
            # Stop before an earlier %40 inside local part
            if l_start - 3 >= floor and s[l_start - 3:l_start] == "%40":
                break
            l_start -= 1
        while l_start < pos and s[l_start] == ".":
            l_start += 1

        if l_start == pos:
            floor = pos + at_len
            pos = floor
            continue

        # Scan right over domain chars
        dom_start = pos + at_len
        dom_end = dom_start
        while dom_end < n and s[dom_end] in _EMAIL_DOMAIN_CHARS:
            dom_end += 1

        # Glued email chain (e.g. "a@example.org" * K): consume entire chain in one O(N) sweep!
        if dom_end > dom_start and dom_end < n and (
            s[dom_end] == "@" or (s[dom_end] == "%" and s.startswith("%40", dom_end))
        ):
            chain_end = dom_end
            saw_valid = False
            # Walk forward over alternating @/%40 and email chars
            while chain_end < n:
                if s[chain_end] == "@":
                    chain_end += 1
                elif s[chain_end] == "%" and s.startswith("%40", chain_end):
                    chain_end += 3
                else:
                    break
                seg_start = chain_end
                while chain_end < n and (
                    s[chain_end] in _EMAIL_LOCAL_CHARS
                    and not (s[chain_end] == "%" and s.startswith("%40", chain_end))
                ):
                    chain_end += 1
                seg_trim = chain_end
                while seg_trim > seg_start and s[seg_trim - 1] in ".-":
                    seg_trim -= 1
                if "." in s[seg_start:seg_trim] or is_pct:
                    saw_valid = True
            while chain_end > l_start and s[chain_end - 1] in ".-":
                chain_end -= 1
            if saw_valid or "." in s[dom_start:dom_end]:
                out.append(
                    _RawSpan(
                        norm_start=l_start,
                        norm_end=chain_end,
                        kind="email",
                        canonical=s[l_start:chain_end],
                        allowable=False,
                    )
                )
            floor = chain_end
            pos = chain_end
            continue

        trim_end = dom_end
        while trim_end > dom_start and s[trim_end - 1] in ".-":
            trim_end -= 1
        dom = s[dom_start:trim_end]
        valid = _is_valid_pct_domain(dom) if is_pct else _is_valid_dotted_domain(dom)
        # Handle domain glued to a hyphenated suffix, phone, or trailing non-TLD label
        # (e.g. alice@example.org-555-0142, carol%40example.org.reporter-of:..., alice@example.org.0000...)
        if not valid and "." in dom:
            last_dot = dom.rfind(".")
            last_lbl = dom[last_dot + 1:]
            k = 0
            while k < len(last_lbl) and last_lbl[k] in _ASCII_LETTERS:
                k += 1
            if 2 <= k <= 24 and k < len(last_lbl):
                sep_ch = last_lbl[k]
                tld_cand = last_lbl[:k]
                if sep_ch == "-" or (sep_ch in _ASCII_DIGITS and tld_cand in _COMMON_EMAIL_TLDS):
                    cand_end = dom_start + last_dot + 1 + k
                    cand_dom = s[dom_start:cand_end]
                    if _is_valid_dotted_domain(cand_dom):
                        trim_end = cand_end
                        dom = cand_dom
                        valid = True
            if not valid:
                # Single-pass O(len(dom)) longest valid dotted prefix before trailing non-TLD labels
                labels = dom.split(".")
                offset = 0
                best_off = -1
                for idx_lbl, lbl in enumerate(labels):
                    if not lbl or lbl[0] == "-" or lbl[-1] == "-":
                        break
                    end_off = offset + len(lbl)
                    if idx_lbl >= 1 and 2 <= len(lbl) <= 24 and all(c in _ASCII_LETTERS for c in lbl):
                        best_off = end_off
                    offset = end_off + 1
                if best_off > 0:
                    trim_end = dom_start + best_off
                    dom = s[dom_start:trim_end]
                    valid = True
        if valid:
            local = s[l_start:pos]
            canon = f"{local}@{dom}"
            extra = (s[l_start:trim_end],) if is_pct else ()
            out.append(
                _RawSpan(
                    norm_start=l_start,
                    norm_end=trim_end,
                    kind="email",
                    canonical=canon,
                    allowable=(not is_pct and not proj.is_stealth(l_start, trim_end)),
                    extra_keys=extra,
                )
            )
            floor = trim_end
            pos = trim_end
        else:
            floor = max(dom_end, pos + at_len)
            pos = floor

    return out


# ---------------------------------------------------------------------------
# Detector 4: Single-Pass O(N) Token-Stream Obfuscated Email Scanner
# ---------------------------------------------------------------------------

_TK_WORD = 1
_TK_DOT = 2
_TK_OPEN = 3
_TK_CLOSE = 4
_TK_QUOTE = 5
_TK_SPACE = 6
_TK_OTHER = 7

_WORD_CHARS = _ALNUM | frozenset("_%-")
_BRACKET_MATCH = {"[": "]", "(": ")", "{": "}", "<": ">"}


def _tokenize_for_obfuscated_email(s: str) -> list[tuple[int, int, int]]:
    tokens: list[tuple[int, int, int]] = []
    n = len(s)
    i = 0
    while i < n:
        ch = s[i]
        if ch in _WORD_CHARS:
            j = i + 1
            while j < n and s[j] in _WORD_CHARS:
                j += 1
            tokens.append((_TK_WORD, i, j))
            i = j
        elif ch == ".":
            tokens.append((_TK_DOT, i, i + 1))
            i += 1
        elif ch in "([{<":
            tokens.append((_TK_OPEN, i, i + 1))
            i += 1
        elif ch in ")]}>":
            tokens.append((_TK_CLOSE, i, i + 1))
            i += 1
        elif ch in "\"'":
            tokens.append((_TK_QUOTE, i, i + 1))
            i += 1
        elif ch == " ":
            j = i + 1
            while j < n and s[j] == " ":
                j += 1
            tokens.append((_TK_SPACE, i, j))
            i = j
        else:
            tokens.append((_TK_OTHER, i, i + 1))
            i += 1
    return tokens


def _match_bracketed_word(
    s: str, tokens: list[tuple[int, int, int]], idx: int, target: str
) -> int:
    """Match [target], (target), {target}, <target> with optional inner space. Returns end idx or -1."""
    tlen = len(tokens)
    if idx >= tlen or tokens[idx][0] != _TK_OPEN:
        return -1
    open_ch = s[tokens[idx][1]]
    close_expected = _BRACKET_MATCH[open_ch]
    cur = idx + 1
    if cur < tlen and tokens[cur][0] == _TK_SPACE:
        cur += 1
    if cur >= tlen or tokens[cur][0] != _TK_WORD:
        return -1
    if s[tokens[cur][1]:tokens[cur][2]] != target:
        return -1
    cur += 1
    if cur < tlen and tokens[cur][0] == _TK_SPACE:
        cur += 1
    if cur >= tlen or tokens[cur][0] != _TK_CLOSE or s[tokens[cur][1]] != close_expected:
        return -1
    return cur + 1


def _parse_obf_domain_label(
    s: str, tokens: list[tuple[int, int, int]], idx: int
) -> tuple[str, int] | None:
    """Parse one bare or quoted domain label (never square-bracketed [REDACTED])."""
    tlen = len(tokens)
    if idx >= tlen:
        return None
    tk, a, b = tokens[idx]
    if tk == _TK_WORD:
        lbl = s[a:b]
        if lbl and lbl[0] in _ALNUM and lbl[-1] in _ALNUM:
            return lbl, idx + 1
        return None
    if tk == _TK_QUOTE:
        qch = s[a]
        if (
            idx + 2 < tlen
            and tokens[idx + 1][0] == _TK_WORD
            and tokens[idx + 2][0] == _TK_QUOTE
            and s[tokens[idx + 2][1]] == qch
        ):
            lbl = s[tokens[idx + 1][1]:tokens[idx + 1][2]]
            if lbl and lbl[0] in _ALNUM and lbl[-1] in _ALNUM:
                return lbl, idx + 3
    return None


def _parse_obf_domain(
    s: str, tokens: list[tuple[int, int, int]], start_idx: int
) -> tuple[list[str], int, bool, bool] | None:
    """Parse an obfuscated domain starting at start_idx.

    Returns (labels, end_tok_idx, has_explicit_dot, domain_wrapped) or None.
    """
    tlen = len(tokens)
    cur = start_idx
    if cur < tlen and tokens[cur][0] == _TK_SPACE:
        cur += 1
    if cur >= tlen:
        return None

    # Wrapped domain: (example.org) or "example.org"
    wrapped = False
    wrap_close_ch = ""
    wrap_close_tk = -1
    if tokens[cur][0] == _TK_OPEN and s[tokens[cur][1]] == "(":
        wrapped = True
        wrap_close_ch = ")"
        wrap_close_tk = _TK_CLOSE
        cur += 1
        if cur < tlen and tokens[cur][0] == _TK_SPACE:
            cur += 1
    elif tokens[cur][0] == _TK_QUOTE:
        # Could be quoted single label `"example" [dot] "org"` OR quoted whole domain `"example.org"`
        # Peek to distinguish!
        if (
            cur + 2 < tlen
            and tokens[cur + 1][0] == _TK_WORD
            and tokens[cur + 2][0] == _TK_DOT
        ):
            wrapped = True
            wrap_close_ch = s[tokens[cur][1]]
            wrap_close_tk = _TK_QUOTE
            cur += 1

    first = _parse_obf_domain_label(s, tokens, cur)
    if first is None:
        return None
    labels = [first[0]]
    cur = first[1]
    has_explicit_dot = False
    best_valid: tuple[int, int, bool] | None = None

    while cur < tlen and len(labels) < 12:
        saved = cur
        had_sp = False
        if tokens[cur][0] == _TK_SPACE:
            had_sp = True
            cur += 1
        if cur >= tlen:
            cur = saved
            break

        # Separator: literal DOT, bracketed [dot]/(dot), or spaced word `dot`
        sep_ok = False
        sep_explicit = False
        if tokens[cur][0] == _TK_DOT and not had_sp:
            sep_ok = True
            cur += 1
        else:
            b_end = _match_bracketed_word(s, tokens, cur, "dot")
            if b_end >= 0:
                sep_ok = True
                sep_explicit = True
                cur = b_end
            elif (
                had_sp
                and tokens[cur][0] == _TK_WORD
                and s[tokens[cur][1]:tokens[cur][2]] == "dot"
                and cur + 1 < tlen
                and tokens[cur + 1][0] == _TK_SPACE
            ):
                sep_ok = True
                sep_explicit = True
                cur += 1

        if not sep_ok:
            cur = saved
            break

        if cur < tlen and tokens[cur][0] == _TK_SPACE:
            cur += 1

        nxt = _parse_obf_domain_label(s, tokens, cur)
        if nxt is None:
            cur = saved
            break
        labels.append(nxt[0])
        if sep_explicit:
            has_explicit_dot = True
        cur = nxt[1]
        cand_tld = labels[-1]
        if 2 <= len(cand_tld) <= 24 and all(c in _ASCII_LETTERS for c in cand_tld):
            best_valid = (len(labels), cur, has_explicit_dot)

    if wrapped:
        if cur < tlen and tokens[cur][0] == _TK_SPACE:
            cur += 1
        if cur >= tlen or tokens[cur][0] != wrap_close_tk or s[tokens[cur][1]] != wrap_close_ch:
            return None
        cur += 1
        if len(labels) < 2:
            return None
        tld = labels[-1]
        if not (2 <= len(tld) <= 24) or not all(c in _ASCII_LETTERS for c in tld):
            return None
        return labels, cur, has_explicit_dot, True

    if best_valid is None:
        return None
    best_len, best_cur, best_exp_dot = best_valid
    return labels[:best_len], best_cur, best_exp_dot, False


def _parse_obf_local_left(
    s: str, tokens: list[tuple[int, int, int]], at_idx: int, floor_tok: int
) -> tuple[str, int, bool] | None:
    """Parse obfuscated email local part immediately left of at_idx (>= floor_tok).

    Returns (local_str, start_tok_idx, local_wrapped) or None.
    """
    cur = at_idx - 1
    if cur >= floor_tok and tokens[cur][0] == _TK_SPACE:
        cur -= 1
    if cur < floor_tok:
        return None

    # Wrapped local: (bob) or "bob"
    if tokens[cur][0] == _TK_CLOSE and s[tokens[cur][1]] == ")":
        j = cur - 1
        if j >= floor_tok and tokens[j][0] == _TK_SPACE:
            j -= 1
        parts: list[str] = []
        while j >= floor_tok and len(parts) < 8:
            if tokens[j][0] == _TK_WORD:
                parts.append(s[tokens[j][1]:tokens[j][2]])
                j -= 1
                if j >= floor_tok and tokens[j][0] == _TK_DOT:
                    parts.append(".")
                    j -= 1
                    continue
                break
            break
        if j >= floor_tok and tokens[j][0] == _TK_SPACE:
            j -= 1
        if parts and j >= floor_tok and tokens[j][0] == _TK_OPEN and s[tokens[j][1]] == "(":
            return "".join(reversed(parts)), j, True
        return None

    if tokens[cur][0] == _TK_QUOTE:
        qch = s[tokens[cur][1]]
        if (
            cur - 2 >= floor_tok
            and tokens[cur - 1][0] == _TK_WORD
            and tokens[cur - 2][0] == _TK_QUOTE
            and s[tokens[cur - 2][1]] == qch
        ):
            return s[tokens[cur - 1][1]:tokens[cur - 1][2]], cur - 2, True
        return None

    # Bare local: word(.word)*
    if tokens[cur][0] != _TK_WORD:
        return None
    parts = [s[tokens[cur][1]:tokens[cur][2]]]
    start_tok = cur
    j = cur - 1
    while j >= floor_tok and len(parts) < 15:
        if tokens[j][0] == _TK_DOT and j - 1 >= floor_tok and tokens[j - 1][0] == _TK_WORD:
            parts.append(".")
            parts.append(s[tokens[j - 1][1]:tokens[j - 1][2]])
            start_tok = j - 1
            j -= 2
        else:
            break
    local = "".join(reversed(parts))
    if not any(c in _ALNUM for c in local):
        return None
    return local, start_tok, False


def _scan_obfuscated_emails(proj: _ProjectedText) -> list[_RawSpan]:
    s = proj.norm
    orig = proj.orig
    tokens = _tokenize_for_obfuscated_email(s)
    tlen = len(tokens)
    out: list[_RawSpan] = []
    floor_tok = 0
    i = 0

    while i < tlen:
        at_end = -1
        is_bracketed = False
        is_upper_at = False

        if tokens[i][0] == _TK_OPEN:
            at_end = _match_bracketed_word(s, tokens, i, "at")
            if at_end >= 0:
                is_bracketed = True
        elif tokens[i][0] == _TK_WORD and s[tokens[i][1]:tokens[i][2]] == "at":
            # Bare word "at" requires whitespace or wrapper boundary around it
            prev_ok = i > 0 and tokens[i - 1][0] in (_TK_SPACE, _TK_CLOSE, _TK_QUOTE)
            next_ok = i + 1 < tlen and tokens[i + 1][0] in (_TK_SPACE, _TK_OPEN, _TK_QUOTE)
            if prev_ok and next_ok:
                at_end = i + 1
                os_, oe_ = proj.orig_span(tokens[i][1], tokens[i][2])
                is_upper_at = orig[os_:oe_] == "AT"

        if at_end < 0:
            i += 1
            continue

        loc = _parse_obf_local_left(s, tokens, i, floor_tok)
        if loc is None:
            floor_tok = at_end
            i = at_end
            continue

        local_str, loc_start_tok, local_wrapped = loc
        dom = _parse_obf_domain(s, tokens, at_end)
        if dom is None:
            floor_tok = at_end
            i = at_end
            continue

        labels, dom_end_tok, has_explicit_dot, dom_wrapped = dom
        tld = labels[-1]
        accepted = (
            is_bracketed
            or has_explicit_dot
            or local_wrapped
            or dom_wrapped
            or is_upper_at
            or (local_str not in _AT_STOPWORDS and tld in _COMMON_EMAIL_TLDS)
        )
        if not accepted:
            floor_tok = at_end
            i = at_end
            continue

        # Consume glued obfuscated-email chains (e.g. "bob[at]example.org" * K) in ONE O(N) sweep!
        end_tok = dom_end_tok
        while end_tok < tlen and tokens[end_tok][0] == _TK_OPEN:
            next_at_end = _match_bracketed_word(s, tokens, end_tok, "at")
            if next_at_end < 0:
                break
            next_dom = _parse_obf_domain(s, tokens, next_at_end)
            if next_dom is None:
                break
            end_tok = next_dom[1]

        span_start = tokens[loc_start_tok][1]
        span_end = tokens[end_tok - 1][2]
        out.append(
            _RawSpan(
                norm_start=span_start,
                norm_end=span_end,
                kind="email",
                canonical=f"{local_str}@{'.'.join(labels)}",
                allowable=False,
            )
        )
        floor_tok = end_tok
        i = end_tok

    return out


# ---------------------------------------------------------------------------
# Detector 5: Single-Pass O(N) Phone Scanner (with Date/UUID/IPv4/Decimal Guards)
# ---------------------------------------------------------------------------

def _is_uuid_at(norm: str, pos: int, n: int) -> bool:
    if pos + 36 > n:
        return False
    if pos > 0 and norm[pos - 1] in _HEX_CHARS:
        return False
    if pos + 36 < n and norm[pos + 36] in _HEX_CHARS:
        return False
    if (
        norm[pos + 8] != "-"
        or norm[pos + 13] != "-"
        or norm[pos + 18] != "-"
        or norm[pos + 23] != "-"
    ):
        return False
    for a, b in ((0, 8), (9, 13), (14, 18), (19, 23), (24, 36)):
        for k in range(pos + a, pos + b):
            if norm[k] not in _HEX_CHARS:
                return False
    return True


def _match_extension(s: str, pos: int, n: int) -> int:
    """Match an attached phone extension (e.g. ;ext=42, ext. 42, x42). Returns end or pos."""
    cur = pos
    while cur < n and s[cur] in (" ", ",", ";"):
        cur += 1
    if cur >= n:
        return pos

    if s.startswith("extension", cur):
        cur += 9
    elif s.startswith("ext", cur):
        cur += 3
    elif s.startswith("isub", cur):
        cur += 4
    elif s[cur] == "x":
        cur += 1
    else:
        return pos

    while cur < n and s[cur] in (".", ":", "=", " "):
        cur += 1
    d_start = cur
    while cur < n and s[cur] in _ASCII_DIGITS and cur - d_start < 7:
        cur += 1
    if cur == d_start or (cur < n and s[cur] in _ASCII_LETTERS):
        return pos
    return cur


def _extract_extension_digits(s: str, start: int, end: int) -> str:
    return "".join(ch for ch in s[start:end] if ch in _ASCII_DIGITS)


def _is_date_or_year_range(groups: list[str], seps: list[str]) -> bool:
    if len(groups) == 3:
        g0, g1, g2 = groups
        if len(g0) == 4 and len(g1) == 2 and len(g2) == 2:
            y, m, d = int(g0), int(g1), int(g2)
            if 1900 <= y <= 2199 and 1 <= m <= 12 and 1 <= d <= 31:
                return True
        if len(g0) == 2 and len(g1) == 2 and len(g2) == 4:
            a, b, y = int(g0), int(g1), int(g2)
            if 1900 <= y <= 2199 and (
                (1 <= a <= 12 and 1 <= b <= 31) or (1 <= b <= 12 and 1 <= a <= 31)
            ):
                return True
    if len(groups) == 2 and seps == ["-"] and len(groups[0]) == 4 and len(groups[1]) == 4:
        y1, y2 = int(groups[0]), int(groups[1])
        if 1900 <= y1 < y2 <= 2100 and (y2 - y1) <= 10:
            return True
    return False


def _is_ipv4(groups: list[str], seps: list[str]) -> bool:
    if len(groups) != 4 or any(sep != "." for sep in seps):
        return False
    return all(1 <= len(g) <= 3 and int(g) <= 255 for g in groups)


def _is_hex_continuation(norm: str, pos: int, n: int) -> bool:
    """True if norm[pos:] begins a pure hex token [0-9a-f]+ (not an English name like 'carol')."""
    if pos >= n or norm[pos] not in _HEX_LETTERS:
        return False
    cur = pos
    while cur < n and norm[cur] in _ALNUM:
        if norm[cur] not in _HEX_CHARS:
            return False
        cur += 1
    return True


def _scan_phones(proj: _ProjectedText) -> list[_RawSpan]:
    pv = proj.phone_view
    norm = proj.norm
    n = len(pv)
    out: list[_RawSpan] = []
    pos = 0

    while pos < n:
        # Skip UUIDs (both hex and all-numeric 8-4-4-4-12) in O(1)
        if norm[pos] in _HEX_CHARS and _is_uuid_at(norm, pos, n):
            pos += 36
            continue

        ch = pv[pos]
        if ch not in _ASCII_DIGITS and ch not in ("+", "("):
            pos += 1
            continue

        # Left boundary check for bare digit or '(' starts
        if ch in _ASCII_DIGITS:
            if pos > 0 and (norm[pos - 1] in _ALNUM or norm[pos - 1] == "."):
                pos += 1
                continue
        elif ch == "(":
            # Require '(' followed by 2..5 digits then ')'
            j = pos + 1
            while j < n and pv[j] in _ASCII_DIGITS and j - (pos + 1) <= 5:
                j += 1
            if not (2 <= j - (pos + 1) <= 5 and j < n and pv[j] == ")"):
                pos += 1
                continue

        # Parse phone candidate linearly
        cur = pos
        has_plus = False
        if pv[cur] == "+":
            has_plus = True
            cur += 1
            if cur < n and pv[cur] == " ":
                cur += 1
            if cur >= n or (pv[cur] not in _ASCII_DIGITS and pv[cur] != "("):
                pos += 1
                continue

        groups: list[str] = []
        seps: list[str] = []
        total_digits = 0
        has_paren = False
        has_unmatched_rparen = False
        trunk_zero_idx = -1
        last_end = cur

        while cur < n:
            opened = False
            if pv[cur] == "(":
                # Allow '(' on group 0, or on group 1 right after +CC (e.g. +44 (020), +44 (0))
                if len(groups) == 0 or (has_plus and len(groups) == 1):
                    opened = True
                    cur += 1
                else:
                    break

            d_start = cur
            while cur < n and pv[cur] in _ASCII_DIGITS:
                cur += 1
            d_len = cur - d_start
            if d_len == 0:
                break

            if opened:
                if not (1 <= d_len <= 5 and cur < n and pv[cur] == ")"):
                    break
                cur += 1
                has_paren = True
                if has_plus and len(groups) == 1 and pv[d_start] == "0":
                    trunk_zero_idx = 1
            elif len(groups) == 0 and not has_plus and 2 <= d_len <= 5 and cur < n and pv[cur] == ")":
                # Unmatched ')' national format (e.g. 020) 555-0142)
                cur += 1
                has_unmatched_rparen = True

            # Prevent exceeding 15 digits when joining a subsequent group
            if groups and total_digits + d_len > 15:
                break

            groups.append(pv[d_start:d_start + d_len])
            total_digits += d_len
            last_end = cur

            # Stop after a complete non-+ NANP 3-3-4 phone before a space
            if (
                not has_plus
                and len(groups) == 3
                and len(groups[0]) == 3
                and len(groups[1]) == 3
                and len(groups[2]) == 4
                and cur < n
                and pv[cur] == " "
            ):
                break

            # Stop after >=10 digits using punctuation separators before a space
            if (
                len(groups) >= 2
                and total_digits >= 10
                and any(sp in ("-", ".", "/") for sp in seps)
                and cur < n
                and pv[cur] == " "
            ):
                break

            # Look for next separator + digit group (never cross '+')
            if cur >= n:
                break
            sep_ch = pv[cur]
            if sep_ch in ("-", ".", "/", " "):
                nxt = cur + 1
                if sep_ch in ("-", ".", "/") and nxt < n and pv[nxt] == " ":
                    nxt += 1
                elif sep_ch == " " and nxt < n and pv[nxt] == "(":
                    pass
                if nxt < n and (
                    pv[nxt] in _ASCII_DIGITS
                    or (has_plus and len(groups) == 1 and pv[nxt] == "(")
                ):
                    seps.append(sep_ch)
                    cur = nxt
                    continue
            elif (has_paren or has_unmatched_rparen) and len(groups) == 1 and pv[cur] in _ASCII_DIGITS:
                # Immediately adjacent after closing paren: e.g. 201)555-0142 or (201)555-0142
                seps.append("")
                continue
            break

        if not groups:
            pos += 1
            continue

        # Check for attached extension BEFORE trailing hex-letter guard
        ext_end = _match_extension(norm, last_end, n)
        ext_digits = _extract_extension_digits(norm, last_end, ext_end) if ext_end > last_end else ""
        final_end = ext_end

        # Trailing hex-letter guard (skip pure hex digests/hashes glued to [0-9a-f]+;
        # E.164 '+', parenthesized, and stealth-obfuscated phones are never hex digests).
        if (
            not has_plus
            and not has_paren
            and not proj.is_stealth(pos, final_end)
            and _is_hex_continuation(norm, final_end, n)
        ):
            pos = max(final_end, pos + 1)
            continue

        # Validate digit count and false-positive guards
        valid = False
        if len(groups) == 1:
            if has_plus:
                valid = 7 <= total_digits <= 15
            else:
                valid = (10 <= total_digits <= 15) or (
                    total_digits == 7 and groups[0].startswith("55501")
                )
        else:
            if 7 <= total_digits <= 15:
                if has_plus or has_paren or has_unmatched_rparen or bool(ext_digits):
                    valid = True
                elif _is_date_or_year_range(groups, seps):
                    valid = False
                elif _is_ipv4(groups, seps):
                    valid = False
                elif len(groups) == 2 and seps == ["."]:
                    # Reject decimals like 3.14159265; allow dotted phones like 555.0142
                    valid = len(groups[0]) >= 3 and len(groups[1]) in (3, 4)
                elif len(groups) == 2 and seps == [" "]:
                    valid = (len(groups[0]), len(groups[1])) in ((3, 4), (4, 4), (3, 7)) or total_digits >= 10
                else:
                    valid = True

        if valid:
            digits = "".join(groups)
            primary, all_keys = _phone_canonical_keys(
                digits,
                has_plus=has_plus,
                trunk_zero_group_idx=trunk_zero_idx,
                groups=tuple(groups),
                ext=ext_digits,
            )
            is_clean = (
                not proj.is_stealth(pos, final_end)
                and not has_unmatched_rparen
                and not bool(ext_digits)
            )
            out.append(
                _RawSpan(
                    norm_start=pos,
                    norm_end=final_end,
                    kind="phone",
                    canonical=primary,
                    allowable=is_clean,
                    extra_keys=all_keys,
                )
            )
            pos = final_end
        else:
            pos = max(last_end, pos + 1)

    return out


# ---------------------------------------------------------------------------
# Detector 6: Single-Pass O(N) @handle Scanner
# ---------------------------------------------------------------------------

def _scan_handles(
    proj: _ProjectedText,
    email_spans: list[_RawSpan],
    extra_boundaries: frozenset[int] = frozenset(),
) -> list[_RawSpan]:
    s = proj.norm
    n = len(s)
    out: list[_RawSpan] = []
    pos = 0
    ei = 0
    elen = len(email_spans)
    prev_handle_end = -1

    while pos < n:
        idx = s.find("@", pos)
        if idx < 0:
            break

        while ei < elen and email_spans[ei].norm_end <= idx:
            ei += 1
        if ei < elen and email_spans[ei].norm_start <= idx < email_spans[ei].norm_end:
            pos = email_spans[ei].norm_end
            continue

        # Must be at handle boundary, directly glued to a previous @handle, or right after a redacted span
        if (
            idx > 0
            and s[idx - 1] in _EMAIL_LOCAL_CHARS
            and idx != prev_handle_end
            and idx not in extra_boundaries
        ):
            pos = idx + 1
            continue

        cur = idx + 1
        while cur < n:
            ch = s[cur]
            if ch in _HANDLE_BODY_CHARS:
                cur += 1
            elif ch in (".", "-") and cur + 1 < n and s[cur + 1] in _HANDLE_BODY_CHARS:
                cur += 1
            else:
                break

        body = s[idx + 1:cur]
        if len(body) >= 2 and any(c in _ASCII_LETTERS for c in body):
            out.append(
                _RawSpan(
                    norm_start=idx,
                    norm_end=cur,
                    kind="handle",
                    canonical=f"@{body}",
                    allowable=not proj.is_stealth(idx, cur),
                )
            )
            prev_handle_end = cur
            pos = cur
        else:
            pos = idx + 1

    return out


# ---------------------------------------------------------------------------
# Parameter Normalization & Span Resolution (W6-3 Priority Law)
# ---------------------------------------------------------------------------

def _validate_exact_str(val: object, name: str) -> str:
    if type(val) is not str:
        raise ValueError(f"{name} must be an exact str")
    try:
        val.encode("utf-8")
    except UnicodeEncodeError:
        raise ValueError(f"{name} contains lone surrogate code points") from None
    return val


def _validate_str_collection(items: object, name: str) -> tuple[str, ...]:
    if isinstance(items, (str, bytes, bytearray)):
        raise ValueError(f"{name} must be a collection of str, not a single str/bytes")
    try:
        it = iter(items)  # type: ignore[arg-type]
    except TypeError:
        raise ValueError(f"{name} must be a collection of str") from None
    return tuple(_validate_exact_str(item, f"{name} element") for item in it)


def _build_identity_sets(
    own_identities: tuple[str, ...],
    own_report_ids: tuple[str, ...],
    implicated_identities: tuple[str, ...],
    norm_marker: str,
) -> tuple[set[str], set[str], set[str], set[str]]:
    """Build (own_id_keys, own_phone_keys, own_report_keys, implicated_keys)."""
    own_id_keys: set[str] = set()
    own_phone_keys: set[str] = set()
    own_report_keys: set[str] = set()
    implicated_keys: set[str] = set()

    for raw in own_identities:
        stripped = raw.strip()
        if not stripped:
            continue
        low = _ascii_lower(stripped)
        if low == norm_marker:
            continue
        own_id_keys.add(low)
        # Only extract bare phone keys when the own_identity itself is a phone
        # (never promote a URI like "sms:+1..." into a bare phone allowlist!).
        if ":" not in stripped and "@" not in stripped and "/" not in stripped:
            for pk in _extract_phone_keys_from_raw(stripped):
                if pk != norm_marker:
                    own_phone_keys.add(pk)

    for raw in own_report_ids:
        stripped = raw.strip()
        if not stripped:
            continue
        low = _ascii_lower(stripped)
        if low.startswith("reporter-of:"):
            low = low[12:].strip()
        if low and low != norm_marker:
            own_report_keys.add(low)

    for raw in implicated_identities:
        stripped = raw.strip()
        if not stripped:
            continue
        proj = _ProjectedText(stripped)
        for view in (_ascii_lower(stripped), proj.norm.strip(), proj.confusable.strip()):
            if view:
                implicated_keys.add(view)
                if view.startswith("reporter-of:"):
                    implicated_keys.add(view[12:].strip())
        for pk in _extract_phone_keys_from_raw(stripped):
            implicated_keys.add(pk)
        if ":" in stripped or "whatsapp.com" in proj.confusable or "wa.me/" in proj.confusable:
            for ek in _extract_uri_extra_keys(proj.confusable.strip()):
                implicated_keys.add(ek)

    return own_id_keys, own_phone_keys, own_report_keys, implicated_keys


def _is_allowed_own(
    kind: str,
    canonical: str,
    all_keys: tuple[str, ...],
    own_id_keys: set[str],
    own_phone_keys: set[str],
    own_report_keys: set[str],
    norm_marker: str,
) -> bool:
    if not canonical or canonical == norm_marker:
        return False
    if kind == "reporter_ref":
        rid = canonical[12:] if canonical.startswith("reporter-of:") else canonical
        return bool(rid) and rid != norm_marker and rid in own_report_keys
    if kind == "email":
        return canonical in own_id_keys
    if kind == "handle":
        return canonical in own_id_keys
    if kind == "phone":
        return canonical in own_phone_keys or any(k in own_phone_keys for k in all_keys)
    if kind == "uri":
        return canonical in own_id_keys
    return False


def _scan_raw_all(proj: _ProjectedText, norm_marker: str) -> list[_RawSpan]:
    plain_emails = _scan_plain_emails(proj)
    obf_emails = _scan_obfuscated_emails(proj)
    phones = _scan_phones(proj)
    # Any offset immediately following an email or phone span is a valid left boundary
    # for glued URIs, reporter-of: refs, or @handles (prevents single-pass boundary drift).
    span_ends = frozenset(
        sp.norm_end for sp in (*plain_emails, *obf_emails, *phones)
    )
    uris = _scan_uris(proj, span_ends)
    reporters = _scan_reporter_refs(proj, norm_marker, span_ends)
    handles = _scan_handles(proj, plain_emails, span_ends)
    return uris + reporters + plain_emails + obf_emails + phones + handles


def _validate_redaction_marker(marker: object) -> str:
    m = _validate_exact_str(marker, "redaction_marker")
    if not m.strip():
        raise ValueError("redaction_marker must be non-empty")
    # Marker itself must never trigger any leak detector
    proj = _ProjectedText(m)
    if _scan_raw_all(proj, ""):
        raise ValueError("redaction_marker must not itself match a redactable identifier")
    return m


# ---------------------------------------------------------------------------
# Public API (ONE shared scanner engine for both redactor and verifier!)
# ---------------------------------------------------------------------------

def scan_text_spans(
    text: str,
    *,
    redaction_marker: str = DEFAULT_REDACTION_MARKER,
    own_identities: Collection[str] = (),
    own_report_ids: Collection[str] = (),
    implicated_identities: Collection[str] = (),
) -> list[FindingSpan]:
    """Return sorted, non-overlapping redactable leak spans in ``text``.

    This is the single canonical engine invoked by BOTH ``redact_text`` and
    ``find_residual_leaks``.
    """
    _validate_exact_str(text, "text")
    marker = _validate_redaction_marker(redaction_marker)
    own_ids = _validate_str_collection(own_identities, "own_identities")
    own_rpts = _validate_str_collection(own_report_ids, "own_report_ids")
    imp_ids = _validate_str_collection(implicated_identities, "implicated_identities")

    if not text:
        return []

    norm_marker = _ascii_lower(marker.strip())
    proj = _ProjectedText(text)
    raw_spans = _scan_raw_all(proj, norm_marker)
    if not raw_spans:
        return []

    own_id_keys, own_phone_keys, own_report_keys, implicated_keys = _build_identity_sets(
        own_ids, own_rpts, imp_ids, norm_marker
    )

    # Sort deterministically by (norm_start, -norm_end, -kind_priority)
    raw_spans.sort(key=lambda sp: (sp.norm_start, -sp.norm_end, -_KIND_PRIORITY[sp.kind]))

    # Merge overlapping spans linearly
    findings: list[FindingSpan] = []
    idx = 0
    total = len(raw_spans)
    while idx < total:
        base = raw_spans[idx]
        m_start = base.norm_start
        m_end = base.norm_end
        m_kind = base.kind
        m_canonical = base.canonical
        m_allowable = base.allowable
        keys_list: list[str] = [base.canonical]
        keys_list.extend(base.extra_keys)
        merged_any = False

        j = idx + 1
        while j < total and raw_spans[j].norm_start < m_end:
            nxt = raw_spans[j]
            merged_any = True
            keys_list.append(nxt.canonical)
            keys_list.extend(nxt.extra_keys)
            # Only a URI strictly subsuming its inner target can stay allowable
            subsumed_by_uri = (
                m_kind == "uri"
                and m_allowable
                and m_start <= nxt.norm_start
                and nxt.norm_end <= m_end
            )
            if nxt.norm_end > m_end:
                m_end = nxt.norm_end
            if _KIND_PRIORITY[nxt.kind] > _KIND_PRIORITY[m_kind]:
                m_kind = nxt.kind
                m_canonical = nxt.canonical
            if not subsumed_by_uri:
                m_allowable = False
            j += 1

        all_keys = tuple(dict.fromkeys(keys_list))

        # W6-3 Priority Law: implicated_identities ALWAYS wins!
        is_implicated = bool(implicated_keys) and any(k in implicated_keys for k in all_keys)
        is_allowed = (
            not is_implicated
            and m_allowable
            and _is_allowed_own(
                m_kind,
                m_canonical,
                all_keys,
                own_id_keys,
                own_phone_keys,
                own_report_keys,
                norm_marker,
            )
        )
        if not is_allowed:
            os_, oe_ = proj.orig_span(m_start, m_end)
            findings.append(FindingSpan(start=os_, end=oe_, kind=m_kind))

        idx = j if merged_any else idx + 1

    return findings


def redact_text(
    text: str,
    *,
    redaction_marker: str = DEFAULT_REDACTION_MARKER,
    own_identities: Collection[str] = (),
    own_report_ids: Collection[str] = (),
    implicated_identities: Collection[str] = (),
) -> str:
    """Redact all unallowlisted spans in ``text`` using ``scan_text_spans``."""
    spans = scan_text_spans(
        text,
        redaction_marker=redaction_marker,
        own_identities=own_identities,
        own_report_ids=own_report_ids,
        implicated_identities=implicated_identities,
    )
    if not spans:
        return text

    parts: list[str] = []
    cursor = 0
    for sp in spans:
        if sp.start > cursor:
            parts.append(text[cursor:sp.start])
        parts.append(redaction_marker)
        cursor = sp.end
    if cursor < len(text):
        parts.append(text[cursor:])
    out = "".join(parts)

    # Custom alphanumeric markers (e.g. "REDACTED") can synthesize a boundary token
    # when placed beside surrounding punctuation; converge in at most 2 bounded passes.
    if redaction_marker[0].isalnum() or redaction_marker[-1].isalnum():
        for _ in range(2):
            residual = scan_text_spans(
                out,
                redaction_marker=redaction_marker,
                own_identities=own_identities,
                own_report_ids=own_report_ids,
                implicated_identities=implicated_identities,
            )
            if not residual:
                break
            r_parts: list[str] = []
            r_cur = 0
            for sp in residual:
                if sp.start > r_cur:
                    r_parts.append(out[r_cur:sp.start])
                r_parts.append(redaction_marker)
                r_cur = sp.end
            if r_cur < len(out):
                r_parts.append(out[r_cur:])
            out = "".join(r_parts)

    return out


def find_residual_leaks(
    text: str,
    *,
    redaction_marker: str = DEFAULT_REDACTION_MARKER,
    own_identities: Collection[str] = (),
    own_report_ids: Collection[str] = (),
    implicated_identities: Collection[str] = (),
) -> tuple[FindingSpan, ...]:
    """Verify ``text`` has no residual unallowlisted leaks via ``scan_text_spans``."""
    return tuple(
        scan_text_spans(
            text,
            redaction_marker=redaction_marker,
            own_identities=own_identities,
            own_report_ids=own_report_ids,
            implicated_identities=implicated_identities,
        )
    )
