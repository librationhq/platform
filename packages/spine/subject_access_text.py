"""Single-pass O(N) shared text scanner, redactor, and residual-leak verifier (PR-504b).

Architecture
------------
Both ``redact_text`` and ``find_residual_leaks`` call the exact same canonical
span engine ``scan_text_spans``. Because redaction and verification share one
deterministic scanner, redactor<->verifier drift is structurally impossible.

Every detector runs in strict worst-case O(N) time without nested-quantifier
backtracking:
1. O(N) Unicode/invisible projection with exact original-string index mapping
   covering the full Unicode Default_Ignorable_Code_Point set.
2. O(N) URI & messaging-link scanner (tel/sms/smsto/mms/mmsto/mailto/callto/
   facetime/facetime-audio/tg/t.me/telegram.me/viber/skype/sip/sips/whatsapp/
   wa.me/whatsapp.com with arbitrary-length query strings, fragments, and ports).
3. O(N) plain, percent-encoded, glued, and token-stream obfuscated email
   scanner (including Cyrillic/Greek homoglyph detection).
4. O(N) phone scanner (international, UK/EU trunk-zero, national, unmatched
   closing paren, extensions, %2B, Unicode digits including U+3007, exotic dashes)
   with false-positive guards for dates, timestamps, UUIDs, IPv4, decimals,
   and short numbers.
5. O(N) @handle and case-insensitive ``reporter-of:<id>`` scanner.

Priority Law (W6-3)
-------------------
``implicated_identities`` ALWAYS wins over ``own_identities`` and
``own_report_ids``. Only an exact, cleanly delimited, non-stealth span matching
own allowlists (and never ``redaction_marker``) is preserved. Own E.164 phones
require strict ``+``-prefixed matching and never cross country codes.

Pure Python standard library only.
"""

from __future__ import annotations

from collections.abc import Collection, Mapping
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


def _implicated_fold(text: str) -> str:
    """Unicode §3.13 D145/D146 compatibility caseless closure (implicated matching ONLY)."""
    if text.isascii():
        return text.translate(_ASCII_LOWER_TABLE)
    s = unicodedata.normalize("NFKD", text).casefold()
    s = unicodedata.normalize("NFKD", s).casefold()
    return unicodedata.normalize("NFKC", s)


def _is_combining_mark(ch: str) -> bool:
    """True for Unicode combining marks (Mn / Mc) with O(1) ASCII fast-path."""
    return ord(ch) >= 128 and unicodedata.category(ch) in ("Mn", "Mc")


def _uuid_variants(text: str) -> tuple[str, ...]:
    """Return canonical UUID variants for compact/hyphenated/braced/urn:uuid: UUIDs or reporter-of:<uuid>."""
    core = _ascii_lower(text.strip())
    if core.startswith("reporter-of:"):
        core = core[12:].strip()
    for _ in range(4):
        if len(core) >= 2 and core[0] == "{" and core[-1] == "}":
            core = core[1:-1].strip()
            continue
        if core.startswith("urn:uuid:"):
            core = core[9:].strip()
            continue
        if core.startswith("uuid:"):
            core = core[5:].strip()
            continue
        break
    if len(core) == 32 and all(c in _HEX_CHARS for c in core):
        hyph = f"{core[0:8]}-{core[8:12]}-{core[12:16]}-{core[16:20]}-{core[20:32]}"
        comp = core
    elif len(core) == 36 and _is_uuid_at(core, 0, 36):
        hyph = core
        comp = core.replace("-", "")
    else:
        return ()
    return (
        hyph,
        comp,
        f"{{{hyph}}}",
        f"{{{comp}}}",
        f"urn:uuid:{hyph}",
        f"urn:uuid:{comp}",
        f"reporter-of:{hyph}",
        f"reporter-of:{comp}",
        f"reporter-of:{{{hyph}}}",
        f"reporter-of:{{{comp}}}",
        f"reporter-of:urn:uuid:{hyph}",
        f"reporter-of:urn:uuid:{comp}",
    )


# ---------------------------------------------------------------------------
# Unicode projection tables (full Default_Ignorable, digits, seps, homoglyphs)
# ---------------------------------------------------------------------------

_EXTRA_INVISIBLE_CPS: frozenset[int] = frozenset(
    {
        0x00AD,  # SOFT HYPHEN
        0x034F,  # COMBINING GRAPHEME JOINER
        0x061C,  # ARABIC LETTER MARK
        0x115F,  # HANGUL CHOSEONG FILLER
        0x1160,  # HANGUL JUNGSEONG FILLER
        0x17B4,  # KHMER VOWEL INHERENT AQ
        0x17B5,  # KHMER VOWEL INHERENT AA
        0x180B,  # MONGOLIAN FREE VARIATION SELECTOR ONE
        0x180C,  # MONGOLIAN FREE VARIATION SELECTOR TWO
        0x180D,  # MONGOLIAN FREE VARIATION SELECTOR THREE
        0x180E,  # MONGOLIAN VOWEL SEPARATOR
        0x180F,  # MONGOLIAN FREE VARIATION SELECTOR FOUR
        0x3164,  # HANGUL FILLER
        0xFEFF,  # ZERO WIDTH NO-BREAK SPACE / BOM
        0xFFA0,  # HALFWIDTH HANGUL FILLER
        0x16FE4,  # KHITAN SMALL SCRIPT FILLER
        0x1BC9D,  # DUPLOYAN THICK LETTER SELECTOR
        0x1D159,  # MUSICAL SYMBOL NULL NOTEHEAD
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
    """True for Unicode Default_Ignorable_Code_Point + Cf + format/ignorable fillers."""
    return (
        cat == "Cf"
        or (0x200B <= cp <= 0x200F)
        or (0x202A <= cp <= 0x202E)
        or (0x2060 <= cp <= 0x206F)  # includes reserved U+2065
        or (0xFE00 <= cp <= 0xFE0F)
        or (0xFFF0 <= cp <= 0xFFF8)  # reserved Default_Ignorable block
        or (0x13430 <= cp <= 0x13442)
        or (0x1BCA0 <= cp <= 0x1BCA3)
        or (0x1D173 <= cp <= 0x1D17A)
        or (0xE0000 <= cp <= 0xE0FFF)  # full plane-14 Default_Ignorable block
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
            elif cp == 0x3007:  # Ideographic Number Zero
                nc = "0"
                cc = "0"
                pc = "0"
                is_stealth = True
            elif cp in _PLUS_LOOKALIKES:
                nc = "+"
                cc = "+"
                pc = "+"
                is_stealth = True
            elif cp == 0xFE6B:  # SMALL COMMERCIAL AT
                nc = "@"
                cc = "@"
                pc = "@"
                is_stealth = True
            elif cp in _COLON_LOOKALIKES:
                nc = ch
                cc = ":"
                pc = "-" if cp in _EXOTIC_PHONE_SEPS else ch
                is_stealth = True
            elif cat == "Pd" or cp == 0x2212:
                # Unicode dash punctuation folds to '-' in confusable & phone views (marked stealth)
                nc = ch
                cc = "-"
                pc = "-"
                is_stealth = True
            elif cp in _EXOTIC_PHONE_SEPS:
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
_EMAIL_LOCAL_CHARS = _ALNUM | frozenset("._%+-")
_EMAIL_DOMAIN_CHARS = _ALNUM | frozenset(".-")
_HANDLE_BODY_CHARS = _ALNUM | frozenset("_")
_URL_STOP_CHARS = frozenset(" \n\"'<>")
_URL_TRIM_RIGHT = frozenset(".,;:!?)]}>")
_REPORTER_STOP_CHARS = frozenset(" \n\"'<>()[]{},;!?")
_WRAPPER_CLOSE: dict[str, str] = {
    "(": ")",
    "[": "]",
    "{": "}",
    "<": ">",
    '"': '"',
    "'": "'",
}

_COLON_SCHEMES_BY_FIRST: dict[str, tuple[str, ...]] = {
    "c": ("callto:",),
    "f": ("facetime-audio:", "facetime:"),
    "m": ("mailto:", "mmsto:", "mms:"),
    "s": ("smsto:", "sms:", "sips:", "sip:", "skype:"),
    "t": ("tel:", "tg://", "tg:"),
    "v": ("viber://", "viber:"),
    "w": ("whatsapp:",),
}

_PHONE_TARGET_SCHEMES = frozenset(
    {"tel:", "sms:", "smsto:", "mms:", "mmsto:", "callto:", "facetime:", "facetime-audio:"}
)

_BARE_MSG_HOSTS_BY_FIRST: dict[str, tuple[str, ...]] = {
    "a": ("api.whatsapp.com",),
    "c": ("chat.whatsapp.com",),
    "m": ("m.whatsapp.com",),
    "t": ("telegram.me", "t.me"),
    "w": (
        "www.whatsapp.com",
        "web.whatsapp.com",
        "whatsapp.com",
        "www.telegram.me",
        "www.t.me",
        "www.wa.me",
        "wa.me",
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
# Phone canonicalization helpers (strict own vs loose implicated)
# ---------------------------------------------------------------------------

def _phone_canonical_keys(
    digits: str,
    *,
    has_plus: bool,
    trunk_zero_group_idx: int = -1,
    groups: tuple[str, ...] = (),
    ext: str = "",
) -> tuple[str, tuple[str, ...], tuple[str, ...]]:
    """Return (primary_key, strict_own_keys, all_implicated_keys).

    Strict own keys preserve the presence/absence of '+' and NEVER strip
    country code '1' into a bare 10-digit form (prevents foreign +CC smuggling).
    Implicated keys include loose equivalents so implicated numbers cannot evade
    redaction by dropping '+' or adding trunk-zero/extension forms.
    """
    strict: list[str] = []
    loose: list[str] = []

    primary = f"+{digits}" if has_plus else digits
    strict.append(primary)
    loose.append(primary)
    if has_plus:
        loose.append(digits)
    if ext:
        loose.append(f"{primary};ext={ext}")
        loose.append(f"{digits};ext={ext}")

    # UK/EU trunk-zero stripping: +CC (0AA) ... or +CC (0) AA ... -> +CCAA...
    stripped = ""
    if has_plus and trunk_zero_group_idx == 1 and len(groups) >= 2:
        cc = groups[0]
        g1 = groups[1]
        if g1.startswith("0"):
            rest = g1[1:] + "".join(groups[2:])
            if rest:
                stripped = f"{cc}{rest}"
    elif has_plus and len(digits) >= 10 and len(groups) >= 2 and groups[1].startswith("0"):
        stripped = groups[0] + groups[1][1:] + "".join(groups[2:])

    if stripped:
        strict.append(f"+{stripped}")
        loose.append(f"+{stripped}")
        loose.append(stripped)
        if ext:
            loose.append(f"+{stripped};ext={ext}")

    # NANP 1XXXXXXXXXX / +1XXXXXXXXXX -> XXXXXXXXXX ONLY for implicated matching (never own allowlist!)
    if len(digits) == 11 and digits.startswith("1"):
        loose.append(digits[1:])

    # IDD 00<cc> <-> +<cc> bridge ONLY for implicated matching (never own allowlist!)
    if not has_plus and digits.startswith("00") and 9 <= len(digits) <= 15 and digits[2] != "0":
        idd_rest = digits[2:]
        loose.append(f"+{idd_rest}")
        loose.append(idd_rest)
        if len(idd_rest) == 11 and idd_rest.startswith("1"):
            loose.append(idd_rest[1:])
        if ext:
            loose.append(f"+{idd_rest};ext={ext}")
        idd_trunk = ""
        if (
            len(groups) >= 2
            and groups[0].startswith("00")
            and len(groups[0]) >= 3
            and groups[1].startswith("0")
        ):
            idd_trunk = groups[0][2:] + groups[1][1:] + "".join(groups[2:])
        elif (
            len(groups) >= 3
            and groups[0] == "00"
            and 1 <= len(groups[1]) <= 3
            and groups[2].startswith("0")
        ):
            idd_trunk = groups[1] + groups[2][1:] + "".join(groups[3:])
        if idd_trunk:
            loose.append(f"+{idd_trunk}")
            loose.append(idd_trunk)
            if ext:
                loose.append(f"+{idd_trunk};ext={ext}")
    elif has_plus and len(digits) <= 13:
        loose.append(f"00{digits}")
        if stripped and len(stripped) <= 13:
            loose.append(f"00{stripped}")

    strict_t = tuple(dict.fromkeys(strict))
    loose_t = tuple(dict.fromkeys(loose))
    if ext:
        return f"{primary};ext={ext}", (), loose_t
    return primary, strict_t, loose_t


def _parse_phone_shape(raw: str) -> tuple[bool, str, tuple[str, ...], int] | None:
    proj = _ProjectedText(raw)
    pv = proj.phone_view.strip()
    if not pv:
        return None
    has_plus = False
    if pv.startswith("+"):
        has_plus = True
        pv = pv[1:].lstrip(" ")
    elif pv.startswith("%252b"):
        has_plus = True
        pv = pv[5:].lstrip(" ")
    elif pv.startswith("%2b"):
        has_plus = True
        pv = pv[3:].lstrip(" ")
    elif pv.startswith("("):
        k = 1
        while k < len(pv) and pv[k] == " ":
            k += 1
        if k < len(pv) and pv[k] == "+":
            has_plus = True
            pv = "(" + pv[k + 1:].lstrip(" ")
        elif pv.startswith("%252b", k):
            has_plus = True
            pv = "(" + pv[k + 5:].lstrip(" ")
        elif pv.startswith("%2b", k):
            has_plus = True
            pv = "(" + pv[k + 3:].lstrip(" ")
    groups: list[str] = []
    cur: list[str] = []
    trunk_idx = -1
    in_paren = False
    for ch in pv:
        if ch in _ASCII_DIGITS:
            cur.append(ch)
        elif _is_combining_mark(ch):
            continue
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
        return None
    return has_plus, digits, tuple(groups), trunk_idx


def _extract_own_phone_keys(raw: str) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """Return (strict_e164_keys, strict_local_keys) for an own_identities phone entry."""
    parsed = _parse_phone_shape(raw)
    if parsed is None:
        return (), ()
    has_plus, digits, groups, trunk_idx = parsed
    _, strict_keys, _ = _phone_canonical_keys(
        digits, has_plus=has_plus, trunk_zero_group_idx=trunk_idx, groups=groups
    )
    if has_plus:
        return strict_keys, ()
    return (), strict_keys


def _extract_implicated_phone_keys(raw: str) -> tuple[str, ...]:
    """Return loose phone keys for an implicated_identities / URI parameter entry."""
    parsed = _parse_phone_shape(raw)
    if parsed is None:
        return ()
    has_plus, digits, groups, trunk_idx = parsed
    _, _, loose_keys = _phone_canonical_keys(
        digits, has_plus=has_plus, trunk_zero_group_idx=trunk_idx, groups=groups
    )
    out = list(loose_keys)
    if not has_plus and 10 <= len(digits) <= 15:
        out.append(f"+{digits}")
        if len(digits) == 11 and digits.startswith("1"):
            out.append(digits[1:])
    return tuple(dict.fromkeys(out))


# ---------------------------------------------------------------------------
# Detector 1: Single-Pass O(N) URI & Messaging-Link Scanner
# ---------------------------------------------------------------------------

def _trim_url_end(s: str, start: int, end: int) -> int:
    """Trim trailing unbalanced sentence punctuation in strict O(len) time."""
    opens = -1
    closes = -1
    sq_opens = -1
    sq_closes = -1
    while end > start and s[end - 1] in _URL_TRIM_RIGHT:
        ch = s[end - 1]
        if ch == ")":
            if opens < 0:
                opens = s.count("(", start, end)
                closes = s.count(")", start, end)
            if opens >= closes:
                break
            closes -= 1
        elif ch == "]":
            if sq_opens < 0:
                sq_opens = s.count("[", start, end)
                sq_closes = s.count("]", start, end)
            if sq_opens >= sq_closes:
                break
            sq_closes -= 1
        end -= 1
    return end


def _consume_url_token(s: str, start: int, n: int) -> int:
    end = start
    while end < n and s[end] not in _URL_STOP_CHARS:
        end += 1
    return _trim_url_end(s, start, end)


def _consume_phone_uri_body(pv: str, s: str, start: int, n: int) -> int:
    """Consume a phone-scheme URI target (including spaced phone groups, parens, ;ext=)."""
    end = _consume_url_token(s, start, n)
    if start < end and (pv[start] in _ASCII_DIGITS or pv[start] in ("+", "(")):
        cur = end
        while cur + 1 < n and s[cur] == " ":
            nxt = cur + 1
            if (
                pv[nxt] in _ASCII_DIGITS
                or (pv[nxt] == "(" and nxt + 1 < n and (pv[nxt + 1] in _ASCII_DIGITS or pv[nxt + 1] == "+"))
            ):
                cur = _consume_url_token(s, nxt, n)
            else:
                ext_end = _match_extension(s, cur, n)
                if ext_end > cur:
                    cur = ext_end
                break
        end = cur
    return end


def _is_messaging_host(host: str) -> bool:
    return (
        host in ("wa.me", "t.me", "telegram.me", "whatsapp.com")
        or host.endswith(".whatsapp.com")
        or host.endswith(".wa.me")
        or host.endswith(".t.me")
        or host.endswith(".telegram.me")
    )


def _after_optional_port(s: str, pos: int, n: int) -> int:
    """Skip optional ':port' (1..5 digits) after a host and return offset of /, ?, or # (else -1)."""
    cur = pos
    if cur < n and s[cur] == ":":
        d_start = cur + 1
        d_end = d_start
        while d_end < n and s[d_end] in _ASCII_DIGITS and d_end - d_start < 6:
            d_end += 1
        if 1 <= d_end - d_start <= 5:
            cur = d_end
        else:
            return -1
    if cur < n and s[cur] in ("/", "?", "#"):
        return cur
    return -1


def _extract_param_keys(param_str: str, out_keys: list[str]) -> None:
    """Extract contact values from a query or fragment string (raw + percent-decoded)."""
    candidates = [param_str]
    unq = unquote(param_str)
    if unq != param_str:
        candidates.append(unq)
    for cand in candidates:
        for k, v in parse_qsl(cand, keep_blank_values=True):
            kl = _ascii_lower(k.strip())
            vl = _ascii_lower(v.strip())
            if not vl:
                continue
            if kl in ("phone", "number", "tel", "to", "cc", "bcc", "domain", "user", "id"):
                out_keys.append(vl)
                if "@" in vl:
                    for part in vl.split(","):
                        part = part.strip()
                        if "@" in part:
                            out_keys.append(part)
                else:
                    out_keys.extend(_extract_implicated_phone_keys(vl))
                    if kl in ("domain", "user"):
                        out_keys.append(f"@{vl}")


def _extract_uri_extra_keys(uri: str) -> tuple[str, ...]:
    """Extract embedded phone/email/handle keys from a URI (base, ?query, #fragment, ;params)."""
    keys: list[str] = [uri]
    decoded = _ascii_lower(unquote(uri))
    if decoded != uri:
        keys.append(decoded)

    # Split #fragment first, then ?query (O(len(uri)), NO length cap!)
    f_idx = uri.find("#")
    before_frag = uri[:f_idx] if f_idx >= 0 else uri
    fragment = uri[f_idx + 1:] if f_idx >= 0 else ""

    q_idx = before_frag.find("?")
    base = before_frag[:q_idx] if q_idx >= 0 else before_frag
    query = before_frag[q_idx + 1:] if q_idx >= 0 else ""

    # Colon scheme target (e.g. tel:+1..., mailto:alice@example.org, sip:alice@example.org;transport=tcp, skype:alice_ops)
    c_idx = base.find(":")
    if c_idx >= 0 and not base.startswith(("http://", "https://")):
        scheme = base[:c_idx]
        target = base[c_idx + 1:].lstrip("/ ")
        target_dec = _ascii_lower(unquote(target))
        if target_dec:
            keys.append(target_dec)
            # Strip URI ;parameters (e.g. sip:alice@example.org;transport=tcp)
            semi_idx = target_dec.find(";")
            target_core = target_dec[:semi_idx] if semi_idx >= 0 else target_dec
            if target_core and target_core != target_dec:
                keys.append(target_core)
                keys.append(f"{scheme}:{target_core}")
            # Unwrap optional parens e.g. skype:(alice.ops)
            if len(target_core) >= 3 and target_core[0] == "(" and target_core[-1] == ")":
                target_core = target_core[1:-1]
                keys.append(target_core)
            if "@" in target_core:
                for part in target_core.split(","):
                    part = part.strip()
                    if "@" in part:
                        keys.append(part)
            else:
                keys.extend(_extract_implicated_phone_keys(target_core))
                if scheme in ("skype", "tg", "viber") and target_core and not target_core.startswith("@"):
                    keys.append(f"@{target_core}")

    # Messaging web URL path target (wa.me/, t.me/, telegram.me/ with optional :port)
    for host_name in ("wa.me", "telegram.me", "t.me"):
        h_idx = base.find(host_name)
        if h_idx >= 0:
            after_h = h_idx + len(host_name)
            # Skip optional :port
            if after_h < len(base) and base[after_h] == ":":
                p_end = after_h + 1
                while p_end < len(base) and base[p_end] in _ASCII_DIGITS:
                    p_end += 1
                after_h = p_end
            if after_h < len(base) and base[after_h] == "/":
                path_part = base[after_h + 1:].strip("/")
                if path_part:
                    p_dec = _ascii_lower(unquote(path_part))
                    keys.append(p_dec)
                    keys.append(f"@{p_dec}")
                    keys.append(f"{host_name}/{p_dec}")
                    keys.extend(_extract_implicated_phone_keys(p_dec))

    if query:
        _extract_param_keys(query, keys)

    if fragment:
        frag_dec = _ascii_lower(unquote(fragment))
        if "=" in fragment or "=" in frag_dec:
            _extract_param_keys(fragment, keys)
        else:
            keys.append(frag_dec)
            keys.append(f"@{frag_dec}")
            keys.extend(_extract_implicated_phone_keys(frag_dec))

    return tuple(dict.fromkeys(keys))


def _scan_uris(
    proj: _ProjectedText,
    extra_boundaries: frozenset[int] = frozenset(),
    norm_marker: str = "",
) -> list[_RawSpan]:
    s = proj.confusable
    pv = proj.phone_view
    n = len(s)
    out: list[_RawSpan] = []
    pos = 0

    while pos < n:
        # Word boundary: only ASCII alnum blocks a URI start (allow '_' and '-' before URIs!)
        if pos > 0 and s[pos - 1] in _ALNUM and pos not in extra_boundaries:
            pos += 1
            continue

        ch = s[pos]

        # 1. http:// or https:// followed by messaging host (+ optional :port and / or ? or #)
        if ch == "h" and (s.startswith("https://", pos) or s.startswith("http://", pos)):
            h_start = pos + (8 if s[pos + 4] == "s" else 7)
            h_end = h_start
            while h_end < n and s[h_end] in _EMAIL_DOMAIN_CHARS:
                h_end += 1
            host = s[h_start:h_end]
            delim_pos = _after_optional_port(s, h_end, n) if _is_messaging_host(host) else -1
            if delim_pos >= 0:
                url_end = _consume_url_token(s, delim_pos, n)
                if url_end > delim_pos + 1:
                    raw_uri = s[pos:url_end]
                    has_params = ("?" in raw_uri) or ("#" in raw_uri) or (";" in raw_uri)
                    out.append(
                        _RawSpan(
                            norm_start=pos,
                            norm_end=url_end,
                            kind="uri",
                            canonical=raw_uri,
                            allowable=(not has_params and not proj.is_stealth(pos, url_end)),
                            extra_keys=_extract_uri_extra_keys(raw_uri),
                        )
                    )
                    pos = url_end
                    continue
            pos = max(h_end, pos + 1)
            continue

        # 2. Bare messaging hosts (wa.me, t.me, telegram.me, whatsapp.com + subdomains, optional :port)
        bare_hosts = _BARE_MSG_HOSTS_BY_FIRST.get(ch)
        if bare_hosts is not None:
            matched_bare = False
            for host in bare_hosts:
                if s.startswith(host, pos):
                    delim_pos = _after_optional_port(s, pos + len(host), n)
                    if delim_pos >= 0:
                        url_end = _consume_url_token(s, delim_pos, n)
                        if url_end > delim_pos + 1:
                            raw_uri = s[pos:url_end]
                            has_params = ("?" in raw_uri) or ("#" in raw_uri) or (";" in raw_uri)
                            out.append(
                                _RawSpan(
                                    norm_start=pos,
                                    norm_end=url_end,
                                    kind="uri",
                                    canonical=raw_uri,
                                    allowable=(not has_params and not proj.is_stealth(pos, url_end)),
                                    extra_keys=_extract_uri_extra_keys(raw_uri),
                                )
                            )
                            pos = url_end
                            matched_bare = True
                            break
            if matched_bare:
                continue

        # 3. Messaging & dialling URI schemes (tel:, sms:, facetime-audio:, tg://, tg:, viber:, ...)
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
                        target_slice = s[after:url_end]
                        if norm_marker and (
                            target_slice == norm_marker
                            or target_slice.strip("()") == norm_marker
                        ):
                            pos = url_end
                            matched_scheme = True
                            break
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

                # Colon scheme (e.g. tel:, sms:, mailto:, sip:, skype:, whatsapp:, tg:, viber:)
                had_space = False
                target_start = after
                if s[target_start] == " ":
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
                            or s.startswith("%252b", target_start)
                        ):
                            break
                        url_end = _consume_phone_uri_body(pv, s, target_start, n)
                    else:
                        # Avoid prose false positives like "take a sip: cold water"
                        break
                else:
                    # Allow '(' directly after scheme (e.g. tel:(+1) 201-555-0142, skype:(alice.ops))
                    if s[target_start] in _URL_STOP_CHARS or s[target_start] in ")[]{}":
                        break
                    if scheme in _PHONE_TARGET_SCHEMES:
                        url_end = _consume_phone_uri_body(pv, s, target_start, n)
                    else:
                        url_end = _consume_url_token(s, target_start, n)

                if url_end > target_start:
                    target_slice = s[target_start:url_end]
                    if norm_marker and (
                        target_slice == norm_marker
                        or target_slice.strip("()") == norm_marker
                    ):
                        pos = url_end
                        matched_scheme = True
                        break
                    raw_uri = s[pos:url_end]
                    has_params = ("?" in raw_uri) or ("#" in raw_uri) or (";" in raw_uri)
                    out.append(
                        _RawSpan(
                            norm_start=pos,
                            norm_end=url_end,
                            kind="uri",
                            canonical=raw_uri,
                            allowable=(
                                not had_space
                                and not has_params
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
# Detector 2: Single-Pass O(N) Plain, Percent-Encoded & Glued Email Scanner
# ---------------------------------------------------------------------------

def _is_valid_domain_label(lbl: str) -> bool:
    """True if lbl is a valid ASCII or Unicode/IDN domain label (including Mn/Mc marks)."""
    if not lbl or lbl[0] == "-" or lbl[-1] == "-":
        return False
    first = lbl[0]
    if not (first in _ALNUM or (ord(first) >= 128 and first.isalpha())):
        return False
    last = lbl[-1]
    if not (
        last in _ALNUM
        or (ord(last) >= 128 and (last.isalpha() or unicodedata.category(last) in ("Mn", "Mc")))
    ):
        return False
    return any(c in _ALNUM or (ord(c) >= 128 and c.isalpha()) for c in lbl)


def _is_valid_tld(tld: str) -> bool:
    """True if tld is a valid 2..24 letter ASCII/Unicode TLD or RFC 5890 Punycode TLD."""
    if not tld:
        return False
    if tld.startswith("xn--"):
        return (
            6 <= len(tld) <= 63
            and tld[-1] != "-"
            and all(c in _ALNUM or c == "-" for c in tld[4:])
            and any(c in _ALNUM for c in tld[4:])
        )
    if all(c in _ASCII_LETTERS for c in tld):
        return 2 <= len(tld) <= 24
    base_letters = 0
    for c in tld:
        if c in _ASCII_LETTERS or (ord(c) >= 128 and c.isalpha()):
            base_letters += 1
        elif _is_combining_mark(c):
            continue
        else:
            return False
    return 2 <= base_letters <= 24


def _unquote_email_local(local: str) -> str:
    """Decode single or double percent-encoding in an email local part (implicated/extra_keys only)."""
    if "%" not in local:
        return local
    return _ascii_lower(unquote(unquote(local)))


def _is_valid_dotted_domain(dom: str) -> bool:
    if "." not in dom or len(dom) < 4:
        return False
    labels = dom.split(".")
    if len(labels) < 2:
        return False
    for lbl in labels:
        if not _is_valid_domain_label(lbl):
            return False
    return _is_valid_tld(labels[-1])


def _is_valid_pct_domain(dom: str) -> bool:
    if not dom or dom[0] in ".-" or dom[-1] in ".-":
        return False
    if "." in dom:
        return _is_valid_dotted_domain(dom)
    return len(dom) >= 2 and any(c in _ASCII_LETTERS or (ord(c) >= 128 and c.isalpha()) for c in dom)


def _is_email_local_char(ch: str) -> bool:
    return ch in _EMAIL_LOCAL_CHARS or (ord(ch) >= 128 and (ch.isalpha() or unicodedata.category(ch) in ("Mn", "Mc")))


def _is_email_domain_char(ch: str) -> bool:
    return ch in _EMAIL_DOMAIN_CHARS or (ord(ch) >= 128 and (ch.isalpha() or unicodedata.category(ch) in ("Mn", "Mc")))


def _is_tld_letter_or_mark(ch: str) -> bool:
    return ch in _ASCII_LETTERS or (ord(ch) >= 128 and (ch.isalpha() or _is_combining_mark(ch)))


def _decode_pct_domain_char(s: str, pos: int, n: int) -> tuple[str, int] | None:
    """Decode single (%XX) or double (%25XX) percent-encoded ASCII email domain char."""
    if pos + 5 <= n and s[pos + 1:pos + 3] == "25" and s[pos + 3] in _HEX_CHARS and s[pos + 4] in _HEX_CHARS:
        ch = _ascii_lower(chr(int(s[pos + 3:pos + 5], 16)))
        if ch in _EMAIL_DOMAIN_CHARS:
            return ch, 5
    if pos + 3 <= n and s[pos + 1] in _HEX_CHARS and s[pos + 2] in _HEX_CHARS:
        ch = _ascii_lower(chr(int(s[pos + 1:pos + 3], 16)))
        if ch in _EMAIL_DOMAIN_CHARS:
            return ch, 3
    return None


def _parse_plain_email_domain(
    s: str, dom_start: int, n: int, is_pct: bool
) -> tuple[int, int, str, bool, bool]:
    """Scan & validate an email domain starting at dom_start (supports %XX / %25XX & IDN suffixes).

    Returns (dom_end, trim_end, decoded_dom, has_pct_dom, valid).
    """
    dom_end = dom_start
    has_pct_dom = False
    dom_chars: list[str] = []
    dom_offsets: list[int] = []
    while dom_end < n:
        dch = s[dom_end]
        if _is_email_domain_char(dch):
            dom_chars.append(dch)
            dom_offsets.append(dom_end)
            dom_end += 1
        elif dch == "%":
            dec = _decode_pct_domain_char(s, dom_end, n)
            if dec is not None:
                has_pct_dom = True
                dom_chars.append(dec[0])
                dom_offsets.append(dom_end)
                dom_end += dec[1]
            else:
                break
        else:
            break

    dec_len = len(dom_chars)
    while dec_len > 0 and dom_chars[dec_len - 1] in (".", "-"):
        dec_len -= 1
    trim_end = dom_end if dec_len == len(dom_chars) else dom_offsets[dec_len]
    dom = "".join(dom_chars[:dec_len]) if has_pct_dom else s[dom_start:trim_end]
    valid = _is_valid_pct_domain(dom) if is_pct else _is_valid_dotted_domain(dom)

    # Handle domain glued to a hyphenated suffix, phone digits, or trailing non-TLD label
    # (including non-ASCII IDN TLDs e.g. bob@пример.рф-notes, bob@пример.рф.123, bob@ex%61mple.org-notes)
    if not valid and "." in dom:
        last_dot = dom.rfind(".")
        last_lbl = dom[last_dot + 1:]
        k = 0
        while k < len(last_lbl) and _is_tld_letter_or_mark(last_lbl[k]):
            k += 1
        if k < len(last_lbl) and _is_valid_tld(last_lbl[:k]):
            sep_ch = last_lbl[k]
            tld_cand = last_lbl[:k]
            tail_len = len(last_lbl) - k
            if sep_ch == "-" or (
                sep_ch in _ASCII_DIGITS and (tld_cand in _COMMON_EMAIL_TLDS or tail_len >= 7)
            ):
                pref_len = last_dot + 1 + k
                cand_dom = dom[:pref_len]
                if _is_valid_dotted_domain(cand_dom):
                    trim_end = dom_offsets[pref_len] if has_pct_dom else (dom_start + pref_len)
                    dom = cand_dom
                    valid = True
        if not valid:
            # Single-pass O(len(dom)) longest valid dotted prefix before trailing non-TLD labels
            labels = dom.split(".")
            offset = 0
            best_off = -1
            for idx_lbl, lbl in enumerate(labels):
                if not _is_valid_domain_label(lbl):
                    break
                end_off = offset + len(lbl)
                if idx_lbl >= 1 and _is_valid_tld(lbl):
                    best_off = end_off
                offset = end_off + 1
            if best_off > 0:
                trim_end = dom_offsets[best_off] if has_pct_dom else (dom_start + best_off)
                dom = dom[:best_off]
                valid = True

    return dom_end, trim_end, dom, has_pct_dom, valid


def _scan_plain_emails(proj: _ProjectedText, norm_marker: str = "") -> list[_RawSpan]:
    s = proj.confusable
    n = len(s)
    out: list[_RawSpan] = []
    floor = 0
    last_emitted_end = 0
    pos = 0

    while pos < n:
        ch = s[pos]
        at_len = 0
        if ch == "@":
            at_len = 1
        elif ch == "%":
            if s.startswith("%40", pos):
                at_len = 3
            elif s.startswith("%2540", pos):
                at_len = 5
        if at_len == 0:
            pos += 1
            continue

        is_pct = at_len > 1
        is_quoted_local = False
        # Scan left bounded by floor (or last_emitted_end for quoted locals, O(1)-capped to 66 chars)
        l_start = pos
        if pos > last_emitted_end and s[pos - 1] in ('"', "'"):
            # Quoted local part e.g. "bob"@example.org, "alice@inner"@example.org, "alice\"bob"@example.org
            qch = s[pos - 1]
            q_idx = pos - 2
            limit = max(last_emitted_end, pos - 66)
            found_q = -1
            while q_idx >= limit:
                qc = s[q_idx]
                if qc == "\n":
                    break
                if qc == qch:
                    bs = 0
                    bp = q_idx - 1
                    while bp >= limit and s[bp] == "\\":
                        bs += 1
                        bp -= 1
                    if bs % 2 == 0:
                        found_q = q_idx
                        break
                    q_idx = bp
                    continue
                q_idx -= 1
            if found_q >= 0 and found_q + 1 < pos - 1:
                l_start = found_q
                is_quoted_local = True
        if not is_quoted_local:
            while l_start > floor and _is_email_local_char(s[l_start - 1]):
                if l_start - 3 >= floor and s[l_start - 3:l_start] == "%40":
                    break
                if l_start - 5 >= floor and s[l_start - 5:l_start] == "%2540":
                    break
                l_start -= 1
            while l_start < pos and s[l_start] == ".":
                l_start += 1

        if l_start == pos:
            floor = pos + at_len
            pos = floor
            continue

        dom_start = pos + at_len
        dom_end, trim_end, dom, has_pct_dom, valid = _parse_plain_email_domain(
            s, dom_start, n, is_pct
        )

        # Glued email chain (e.g. "a@example.org" * K): consume entire chain in one O(N) sweep!
        if dom_end > dom_start and dom_end < n and (
            s[dom_end] == "@"
            or (s[dom_end] == "%" and (s.startswith("%40", dom_end) or s.startswith("%2540", dom_end)))
        ):
            chain_end = dom_end
            saw_valid = False
            while chain_end < n:
                if s[chain_end] == "@":
                    chain_end += 1
                elif s[chain_end] == "%" and s.startswith("%40", chain_end):
                    chain_end += 3
                elif s[chain_end] == "%" and s.startswith("%2540", chain_end):
                    chain_end += 5
                else:
                    break
                seg_start = chain_end
                while chain_end < n and (
                    _is_email_local_char(s[chain_end])
                    and not (
                        s[chain_end] == "%"
                        and (s.startswith("%40", chain_end) or s.startswith("%2540", chain_end))
                    )
                ):
                    chain_end += 1
                seg_trim = chain_end
                while seg_trim > seg_start and s[seg_trim - 1] in ".-":
                    seg_trim -= 1
                if "." in s[seg_start:seg_trim] or "%2e" in s[seg_start:seg_trim] or is_pct:
                    saw_valid = True
            while chain_end > l_start and s[chain_end - 1] in ".-":
                chain_end -= 1
            if saw_valid or "." in dom or has_pct_dom:
                out.append(
                    _RawSpan(
                        norm_start=l_start,
                        norm_end=chain_end,
                        kind="email",
                        canonical=s[l_start:chain_end],
                        allowable=False,
                    )
                )
            last_emitted_end = chain_end
            floor = chain_end
            pos = chain_end
            continue

        if valid:
            # Absorb enclosing nested quoted-email shells (e.g. '"x'*N + 'a@example.org' + '"%40example.org'*N)
            # in ONE strict-O(N) sweep so convergence never peels one layer per pass!
            expanded_nested = False
            while l_start > last_emitted_end and trim_end < n:
                r_limit = min(n, trim_end + 66)
                seen_q: set[str] = set()
                expanded_step = False
                r_idx = trim_end
                while r_idx < r_limit and s[r_idx] != "\n":
                    rc = s[r_idx]
                    if rc in ('"', "'") and rc not in seen_q:
                        nxt_pos = r_idx + 1
                        nxt_at_len = 0
                        if nxt_pos < n:
                            if s[nxt_pos] == "@":
                                nxt_at_len = 1
                            elif s[nxt_pos] == "%":
                                if s.startswith("%40", nxt_pos):
                                    nxt_at_len = 3
                                elif s.startswith("%2540", nxt_pos):
                                    nxt_at_len = 5
                        if nxt_at_len > 0:
                            q_lim = max(last_emitted_end, l_start - 66)
                            ql = l_start - 1
                            found_ql = -1
                            while ql >= q_lim:
                                qc = s[ql]
                                if qc == "\n":
                                    break
                                if qc == rc:
                                    bs = 0
                                    bp = ql - 1
                                    while bp >= q_lim and s[bp] == "\\":
                                        bs += 1
                                        bp -= 1
                                    if bs % 2 == 0:
                                        found_ql = ql
                                        break
                                    ql = bp
                                    continue
                                ql -= 1
                            if found_ql >= 0:
                                _, nxt_trim, _, _, nxt_valid = _parse_plain_email_domain(
                                    s, nxt_pos + nxt_at_len, n, nxt_at_len > 1
                                )
                                if nxt_valid:
                                    l_start = found_ql
                                    trim_end = nxt_trim
                                    is_quoted_local = True
                                    expanded_nested = True
                                    expanded_step = True
                                    break
                        seen_q.add(rc)
                        if len(seen_q) == 2:
                            break
                    r_idx += 1
                if not expanded_step:
                    break

            if expanded_nested:
                canon = s[l_start:trim_end] if (trim_end - l_start) <= 256 else ""
                extra_list: list[str] = []
                allowable = False
            else:
                local = s[l_start:pos]
                canon_local = local[1:-1] if is_quoted_local else local
                canon = f"{canon_local}@{dom}"
                extra_list = []
                raw_slice = s[l_start:trim_end]
                if raw_slice != canon:
                    extra_list.append(raw_slice)
                has_pct_local = False
                if "%" in canon_local:
                    dec_local = _unquote_email_local(canon_local)
                    if dec_local != canon_local:
                        has_pct_local = True
                        extra_list.append(f"{dec_local}@{dom}")
                allowable = (
                    not is_pct
                    and not has_pct_dom
                    and not has_pct_local
                    and not is_quoted_local
                    and not proj.is_stealth(l_start, trim_end)
                )
            out.append(
                _RawSpan(
                    norm_start=l_start,
                    norm_end=trim_end,
                    kind="email",
                    canonical=canon,
                    allowable=allowable,
                    extra_keys=tuple(extra_list),
                )
            )
            last_emitted_end = trim_end
            floor = trim_end
            pos = trim_end
        else:
            floor = max(dom_end, pos + at_len)
            pos = floor

    return out


# ---------------------------------------------------------------------------
# Detector 3: Single-Pass O(N) Token-Stream Obfuscated Email Scanner
# ---------------------------------------------------------------------------

_TK_WORD = 1
_TK_DOT = 2
_TK_OPEN = 3
_TK_CLOSE = 4
_TK_QUOTE = 5
_TK_SPACE = 6
_TK_NL = 7
_TK_PLUS = 8
_TK_AT = 9
_TK_OTHER = 10

_WORD_CHARS = _ALNUM | frozenset("_%-")
_BRACKET_MATCH = {"[": "]", "(": ")", "{": "}", "<": ">"}
_WS_TOKENS = (_TK_SPACE, _TK_NL)


def _tokenize_for_obfuscated_email(s: str) -> list[tuple[int, int, int]]:
    tokens: list[tuple[int, int, int]] = []
    n = len(s)
    i = 0
    while i < n:
        ch = s[i]
        if ch == "%" and s.startswith("%2e", i):
            tokens.append((_TK_DOT, i, i + 3))
            i += 3
        elif ch == "%" and s.startswith("%252e", i):
            tokens.append((_TK_DOT, i, i + 5))
            i += 5
        elif ch == "%" and s.startswith("%40", i):
            tokens.append((_TK_AT, i, i + 3))
            i += 3
        elif ch == "%" and s.startswith("%2540", i):
            tokens.append((_TK_AT, i, i + 5))
            i += 5
        elif ch in _WORD_CHARS or (ord(ch) >= 128 and (ch.isalpha() or unicodedata.category(ch) in ("Mn", "Mc"))):
            j = i + 1
            while j < n:
                cj = s[j]
                if cj == "%" and (
                    s.startswith("%2e", j)
                    or s.startswith("%252e", j)
                    or s.startswith("%40", j)
                    or s.startswith("%2540", j)
                ):
                    break
                if cj in _WORD_CHARS or (ord(cj) >= 128 and (cj.isalpha() or unicodedata.category(cj) in ("Mn", "Mc"))):
                    j += 1
                else:
                    break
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
        elif ch == "+":
            tokens.append((_TK_PLUS, i, i + 1))
            i += 1
        elif ch == "@":
            tokens.append((_TK_AT, i, i + 1))
            i += 1
        elif ch == " ":
            j = i + 1
            while j < n and s[j] == " ":
                j += 1
            tokens.append((_TK_SPACE, i, j))
            i = j
        elif ch == "\n":
            j = i + 1
            while j < n and s[j] == "\n":
                j += 1
            tokens.append((_TK_NL, i, j))
            i = j
        else:
            tokens.append((_TK_OTHER, i, i + 1))
            i += 1
    return tokens


def _skip_ws(tokens: list[tuple[int, int, int]], idx: int, allow_nl: bool) -> int:
    tlen = len(tokens)
    while idx < tlen and (tokens[idx][0] == _TK_SPACE or (allow_nl and tokens[idx][0] == _TK_NL)):
        idx += 1
    return idx


def _skip_ws_left(tokens: list[tuple[int, int, int]], idx: int, floor_tok: int, allow_nl: bool) -> int:
    while idx >= floor_tok and (tokens[idx][0] == _TK_SPACE or (allow_nl and tokens[idx][0] == _TK_NL)):
        idx -= 1
    return idx


def _match_bracketed_at_or_dot(
    s: str, tokens: list[tuple[int, int, int]], idx: int, word: str, sym_tk: int
) -> int:
    """Match [at]/(at)/[@]/(@)/"at"/'at' or [dot]/(dot)/[.]/(.)/"dot"/'dot'. Returns end tok idx or -1."""
    tlen = len(tokens)
    if idx >= tlen:
        return -1
    tk0 = tokens[idx][0]
    if tk0 == _TK_OPEN:
        close_expected = _BRACKET_MATCH[s[tokens[idx][1]]]
        close_tk = _TK_CLOSE
    elif tk0 == _TK_QUOTE:
        close_expected = s[tokens[idx][1]]
        close_tk = _TK_QUOTE
    else:
        return -1
    cur = _skip_ws(tokens, idx + 1, allow_nl=True)
    if cur >= tlen:
        return -1
    tk, a, b = tokens[cur]
    if tk == _TK_WORD:
        if s[a:b] != word:
            return -1
    elif tk != sym_tk:
        return -1
    cur = _skip_ws(tokens, cur + 1, allow_nl=True)
    if cur >= tlen or tokens[cur][0] != close_tk or s[tokens[cur][1]] != close_expected:
        return -1
    return cur + 1


def _decode_obf_domain_label(lbl: str) -> str:
    """Decode percent-encoded ASCII letters/digits/hyphens in an obfuscated domain label."""
    if "%" not in lbl:
        return lbl
    out: list[str] = []
    i = 0
    n = len(lbl)
    while i < n:
        if lbl[i] == "%":
            dec = _decode_pct_domain_char(lbl, i, n)
            if dec is not None and dec[0] != ".":
                out.append(dec[0])
                i += dec[1]
                continue
            return lbl
        out.append(lbl[i])
        i += 1
    return "".join(out)


def _parse_obf_domain_label(
    s: str, tokens: list[tuple[int, int, int]], idx: int, norm_marker: str
) -> tuple[str, int, int] | None:
    """Parse one bare, quoted, or bracket-wrapped domain label (NEVER norm_marker).

    Returns (label_text, next_tok_idx, label_end_char) or None.
    """
    tlen = len(tokens)
    if idx >= tlen:
        return None
    tk, a, b = tokens[idx]
    if tk == _TK_WORD:
        lbl = _decode_obf_domain_label(s[a:b])
        if norm_marker and (s[a:b] == norm_marker or lbl == norm_marker):
            return None
        if _is_valid_domain_label(lbl):
            return lbl, idx + 1, b
        return None
    if tk == _TK_QUOTE:
        qch = s[a]
        if (
            idx + 2 < tlen
            and tokens[idx + 1][0] == _TK_WORD
            and tokens[idx + 2][0] == _TK_QUOTE
            and s[tokens[idx + 2][1]] == qch
        ):
            full_end = tokens[idx + 2][2]
            raw_lbl = s[tokens[idx + 1][1]:tokens[idx + 1][2]]
            lbl = _decode_obf_domain_label(raw_lbl)
            if norm_marker and (s[a:full_end] == norm_marker or raw_lbl == norm_marker or lbl == norm_marker):
                return None
            if _is_valid_domain_label(lbl):
                return lbl, idx + 3, full_end
    if tk == _TK_OPEN:
        close_expected = _BRACKET_MATCH[s[a]]
        cur = _skip_ws(tokens, idx + 1, allow_nl=False)
        if cur < tlen and tokens[cur][0] == _TK_WORD:
            raw_lbl = s[tokens[cur][1]:tokens[cur][2]]
            lbl = _decode_obf_domain_label(raw_lbl)
            nxt = _skip_ws(tokens, cur + 1, allow_nl=False)
            if nxt < tlen and tokens[nxt][0] == _TK_CLOSE and s[tokens[nxt][1]] == close_expected:
                full_end = tokens[nxt][2]
                if norm_marker and (s[a:full_end] == norm_marker or raw_lbl == norm_marker or lbl == norm_marker):
                    return None
                if _is_valid_domain_label(lbl):
                    return lbl, nxt + 1, full_end
    return None


def _parse_obf_domain(
    s: str,
    tokens: list[tuple[int, int, int]],
    start_idx: int,
    norm_marker: str,
    allow_nl: bool,
) -> tuple[list[str], int, int, bool, bool, bool] | None:
    """Parse an obfuscated domain starting at start_idx.

    Returns (labels, end_tok_idx, end_char_offset, has_explicit_dot, domain_wrapped, has_spaced_dot) or None.
    """
    tlen = len(tokens)
    cur = _skip_ws(tokens, start_idx, allow_nl=allow_nl)
    if cur >= tlen:
        return None

    # Wrapped whole domain: (example.org), <example.org>, [example.org], {example.org}, "example.org"
    wrapped = False
    label_wrapped = False
    wrap_start_char = tokens[cur][1]
    wrap_close_ch = ""
    wrap_close_tk = -1
    if tokens[cur][0] == _TK_OPEN:
        # Distinguish single wrapped label `[example] [dot] [org]` vs wrapped whole domain `(example.org)`!
        open_ch = s[tokens[cur][1]]
        peek = _skip_ws(tokens, cur + 1, allow_nl=False)
        if (
            peek + 1 < tlen
            and tokens[peek][0] == _TK_WORD
            and tokens[peek + 1][0] != _TK_CLOSE
        ):
            wrapped = True
            wrap_close_ch = _BRACKET_MATCH[open_ch]
            wrap_close_tk = _TK_CLOSE
            cur = peek
    elif tokens[cur][0] == _TK_QUOTE:
        if (
            cur + 2 < tlen
            and tokens[cur + 1][0] == _TK_WORD
            and tokens[cur + 2][0] == _TK_DOT
        ):
            wrapped = True
            wrap_close_ch = s[tokens[cur][1]]
            wrap_close_tk = _TK_QUOTE
            cur += 1

    if not wrapped and tokens[cur][0] in (_TK_OPEN, _TK_QUOTE):
        label_wrapped = True
    first = _parse_obf_domain_label(s, tokens, cur, norm_marker)
    if first is None:
        return None
    labels = [first[0]]
    cur = first[1]
    has_explicit_dot = False
    has_spaced_dot = False
    # best_valid: (label_list, end_tok_idx, end_char_offset, has_explicit_dot, has_spaced_dot)
    best_valid: tuple[list[str], int, int, bool, bool] | None = None

    while cur < tlen and len(labels) < 127:
        saved = cur
        ws_end = _skip_ws(tokens, cur, allow_nl=allow_nl)
        had_ws = ws_end > cur
        cur = ws_end
        if cur >= tlen:
            cur = saved
            break

        sep_ok = False
        sep_explicit = False
        sep_spaced_dot = False
        skip_ws_after = False
        ws_after_allow_nl = True
        if tokens[cur][0] == _TK_DOT:
            is_pct_dot = (tokens[cur][2] - tokens[cur][1]) > 1
            if is_pct_dot:
                sep_ok = True
                sep_explicit = True
                skip_ws_after = True
                cur += 1
            elif not had_ws:
                sep_ok = True
                cur += 1
            elif allow_nl:
                sep_ok = True
                sep_explicit = True
                sep_spaced_dot = True
                skip_ws_after = True
                cur += 1
            else:
                # Bare lowercase `at` or glued `@` with same-line spaced dot (`example . org`):
                # allow skipping same-line spaces without disabling the bare-`at` stopword/common-TLD guard.
                sep_ok = True
                sep_spaced_dot = True
                skip_ws_after = True
                ws_after_allow_nl = False
                cur += 1
        else:
            b_end = _match_bracketed_at_or_dot(s, tokens, cur, "dot", _TK_DOT)
            if b_end >= 0:
                sep_ok = True
                sep_explicit = True
                skip_ws_after = True
                cur = b_end
            elif (
                had_ws
                and tokens[cur][0] == _TK_WORD
                and s[tokens[cur][1]:tokens[cur][2]] == "dot"
                and cur + 1 < tlen
                and tokens[cur + 1][0] in (_TK_SPACE, _TK_NL)
            ):
                sep_ok = True
                sep_explicit = True
                skip_ws_after = True
                cur += 1

        if not sep_ok:
            cur = saved
            break

        if skip_ws_after:
            cur = _skip_ws(tokens, cur, allow_nl=ws_after_allow_nl)
        if not wrapped and cur < tlen and tokens[cur][0] in (_TK_OPEN, _TK_QUOTE):
            label_wrapped = True
        nxt = _parse_obf_domain_label(s, tokens, cur, norm_marker)
        if nxt is None:
            cur = saved
            break
        nxt_lbl, nxt_tok, nxt_end_char = nxt
        # Remember start char of nxt label in case we trim glued trailing phone digits or -suffix
        nxt_tok_start_char = tokens[cur][1]
        labels.append(nxt_lbl)
        if sep_explicit:
            has_explicit_dot = True
        if sep_spaced_dot:
            has_spaced_dot = True
        cur = nxt_tok

        if _is_valid_tld(nxt_lbl):
            if (
                best_valid is None
                or allow_nl
                or has_explicit_dot
                or nxt_lbl in _COMMON_EMAIL_TLDS
                or best_valid[0][-1] not in _COMMON_EMAIL_TLDS
            ):
                best_valid = (list(labels), cur, nxt_end_char, has_explicit_dot, has_spaced_dot)
        elif not wrapped and tokens[cur - 1][0] == _TK_WORD:
            # Handle trailing hyphenated suffix or phone digits glued to TLD
            # (e.g. bob[at]example.org-notes, bob[at]пример.рф-notes, bob[at]example.org2015550142)
            k = 0
            while k < len(nxt_lbl) and _is_tld_letter_or_mark(nxt_lbl[k]):
                k += 1
            if k < len(nxt_lbl) and _is_valid_tld(nxt_lbl[:k]):
                sep_ch = nxt_lbl[k]
                tld_cand = nxt_lbl[:k]
                if sep_ch == "-" or (
                    sep_ch in _ASCII_DIGITS and (tld_cand in _COMMON_EMAIL_TLDS or (len(nxt_lbl) - k) >= 7)
                ):
                    raw_tok_len = nxt_end_char - nxt_tok_start_char
                    trim_end = nxt_tok_start_char + k if raw_tok_len == len(nxt_lbl) else nxt_end_char
                    trimmed_labels = labels[:-1] + [tld_cand]
                    if (
                        best_valid is None
                        or allow_nl
                        or has_explicit_dot
                        or tld_cand in _COMMON_EMAIL_TLDS
                        or best_valid[0][-1] not in _COMMON_EMAIL_TLDS
                    ):
                        best_valid = (trimmed_labels, cur, trim_end, has_explicit_dot, has_spaced_dot)
                    if sep_ch in _ASCII_DIGITS:
                        break

    if wrapped:
        cur = _skip_ws(tokens, cur, allow_nl=False)
        if cur >= tlen or tokens[cur][0] != wrap_close_tk or s[tokens[cur][1]] != wrap_close_ch:
            return None
        end_char = tokens[cur][2]
        if norm_marker and s[wrap_start_char:end_char] == norm_marker:
            return None
        cur += 1
        if len(labels) < 2:
            return None
        tld = labels[-1]
        if not _is_valid_tld(tld):
            return None
        return labels, cur, end_char, has_explicit_dot, True, has_spaced_dot

    if best_valid is None:
        return None
    b_labels, b_tok, b_end_char, b_exp, b_sp = best_valid
    return b_labels, b_tok, b_end_char, b_exp, label_wrapped, b_sp


def _match_bracketed_dot_left(
    s: str, tokens: list[tuple[int, int, int]], close_idx: int, floor_tok: int
) -> int:
    """Match [dot]/(dot)/[.]/(.)/"dot"/'dot' ending at close_idx (moving left). Returns start tok idx or -1."""
    if close_idx < floor_tok or tokens[close_idx][0] not in (_TK_CLOSE, _TK_QUOTE):
        return -1
    close_tk = tokens[close_idx][0]
    close_ch = s[tokens[close_idx][1]]
    j = _skip_ws_left(tokens, close_idx - 1, floor_tok, allow_nl=True)
    if j < floor_tok:
        return -1
    tk, a, b = tokens[j]
    if tk == _TK_WORD:
        if s[a:b] != "dot":
            return -1
    elif tk != _TK_DOT:
        return -1
    j = _skip_ws_left(tokens, j - 1, floor_tok, allow_nl=True)
    if j < floor_tok:
        return -1
    if close_tk == _TK_QUOTE:
        return j if (tokens[j][0] == _TK_QUOTE and s[tokens[j][1]] == close_ch) else -1
    if tokens[j][0] != _TK_OPEN or _BRACKET_MATCH[s[tokens[j][1]]] != close_ch:
        return -1
    return j


def _parse_obf_local_left(
    s: str,
    tokens: list[tuple[int, int, int]],
    at_idx: int,
    floor_tok: int,
    norm_marker: str,
    allow_nl: bool,
    *,
    last_emitted_tok: int = 0,
    allow_quoted_arbitrary: bool = False,
    is_bare_at: bool = False,
) -> tuple[str, int, bool] | None:
    """Parse obfuscated email local part immediately left of at_idx (>= floor_tok).

    Supports bare locals (`bob`, `bob.smith`, `bob+tag`, `bob [dot] smith`),
    quoted locals (`"bob"`, `"bob.smith"`, `"alice[REDACTED]"`, `"alice@inner"`),
    and bracket-wrapped locals (`(bob)`, `[bob]`, `<bob>`, `{bob}`), excluding `norm_marker`.
    """
    cur = _skip_ws_left(tokens, at_idx - 1, floor_tok, allow_nl=allow_nl)
    if cur < floor_tok:
        return None

    # Wrapped local: (bob), [bob], <bob>, {bob}, "bob.smith", 'bob.smith'
    if tokens[cur][0] in (_TK_CLOSE, _TK_QUOTE):
        close_tk = tokens[cur][0]
        close_ch = s[tokens[cur][1]]
        close_pos = tokens[cur][1]
        close_end_char = tokens[cur][2]

        if close_tk == _TK_QUOTE and allow_quoted_arbitrary:
            j = cur - 1
            char_limit = max(tokens[last_emitted_tok][1], close_pos - 65)
            open_tok = -1
            while j >= last_emitted_tok and tokens[j][1] >= char_limit:
                tk_j = tokens[j][0]
                if tk_j == _TK_NL:
                    break
                if tk_j == _TK_QUOTE and s[tokens[j][1]] == close_ch:
                    bs = 0
                    bp = tokens[j][1] - 1
                    while bp >= char_limit and s[bp] == "\\":
                        bs += 1
                        bp -= 1
                    if bs % 2 == 0:
                        open_tok = j
                        break
                j -= 1
            if open_tok < 0 or open_tok + 1 >= cur:
                return None
            if is_bare_at and open_tok > 0 and tokens[open_tok - 1][0] == _TK_AT:
                return None
            inner = s[tokens[open_tok][2]:close_pos]
            if not any(c in _ALNUM or (ord(c) >= 128 and c.isalpha()) for c in inner):
                return None
            if norm_marker and (
                s[tokens[open_tok][1]:close_end_char] == norm_marker
                or inner == norm_marker
            ):
                return None
            return inner, open_tok, True

        j = _skip_ws_left(tokens, cur - 1, floor_tok, allow_nl=False)
        parts: list[str] = []
        while j >= floor_tok and len(parts) < 16:
            if tokens[j][0] == _TK_WORD:
                parts.append(s[tokens[j][1]:tokens[j][2]])
                j -= 1
                if j >= floor_tok and tokens[j][0] in (_TK_DOT, _TK_PLUS):
                    parts.append("." if tokens[j][0] == _TK_DOT else "+")
                    j -= 1
                    continue
                break
            break
        j = _skip_ws_left(tokens, j, floor_tok, allow_nl=False)
        if not parts or j < floor_tok:
            return None
        matched_open = (
            (close_tk == _TK_QUOTE and tokens[j][0] == _TK_QUOTE and s[tokens[j][1]] == close_ch)
            or (
                close_tk == _TK_CLOSE
                and tokens[j][0] == _TK_OPEN
                and _BRACKET_MATCH[s[tokens[j][1]]] == close_ch
            )
        )
        if not matched_open:
            return None
        if is_bare_at and j > 0 and tokens[j - 1][0] == _TK_AT:
            return None
        local_val = "".join(reversed(parts))
        if norm_marker and (
            s[tokens[j][1]:close_end_char] == norm_marker
            or local_val == norm_marker
            or any(p == norm_marker for p in parts)
        ):
            return None
        return local_val, j, True

    # Bare local: word ( (. | + | [dot] | [.]) word )*
    if tokens[cur][0] != _TK_WORD:
        return None
    parts = [s[tokens[cur][1]:tokens[cur][2]]]
    start_tok = cur
    local_has_obf_dot = False
    j = cur - 1
    while j >= floor_tok and len(parts) < 15:
        if tokens[j][0] in (_TK_DOT, _TK_PLUS) and j - 1 >= floor_tok and tokens[j - 1][0] == _TK_WORD:
            parts.append("." if tokens[j][0] == _TK_DOT else "+")
            parts.append(s[tokens[j - 1][1]:tokens[j - 1][2]])
            start_tok = j - 1
            j -= 2
            continue
        # Check for `[dot]` / `[.]` between local parts (e.g. `bob [dot] smith [at] ...`)
        k = _skip_ws_left(tokens, j, floor_tok, allow_nl=False)
        dot_start = _match_bracketed_dot_left(s, tokens, k, floor_tok)
        if dot_start >= 0:
            prev_word = _skip_ws_left(tokens, dot_start - 1, floor_tok, allow_nl=False)
            if prev_word >= floor_tok and tokens[prev_word][0] == _TK_WORD:
                parts.append(".")
                parts.append(s[tokens[prev_word][1]:tokens[prev_word][2]])
                start_tok = prev_word
                local_has_obf_dot = True
                j = prev_word - 1
                continue
        break
    if is_bare_at and start_tok > 0 and tokens[start_tok - 1][0] == _TK_AT:
        return None
    local = "".join(reversed(parts))
    if norm_marker and (local == norm_marker or any(p == norm_marker for p in parts)):
        return None
    if not any(c in _ALNUM or (ord(c) >= 128 and c.isalpha()) for c in local):
        return None
    return local, start_tok, local_has_obf_dot


def _scan_obfuscated_emails(proj: _ProjectedText, norm_marker: str) -> list[_RawSpan]:
    s = proj.confusable
    orig = proj.orig
    tokens = _tokenize_for_obfuscated_email(s)
    tlen = len(tokens)
    out: list[_RawSpan] = []
    floor_tok = 0
    last_emitted_tok = 0
    ws_nl_cache: dict[int, tuple[int, bool]] = {}

    def _skip_ws_nl_cached(start_t: int) -> tuple[int, bool]:
        cached = ws_nl_cache.get(start_t)
        if cached is not None:
            return cached
        k = start_t
        saw_nl = False
        while k < tlen and tokens[k][0] in (_TK_SPACE, _TK_NL):
            if tokens[k][0] == _TK_NL:
                saw_nl = True
            k += 1
        res = (k, saw_nl)
        ws_nl_cache[start_t] = res
        return res

    i = 0

    while i < tlen:
        at_end = -1
        is_explicit_at = False
        is_glued_literal_at = False
        is_bare_at = False
        is_upper_at = False

        if tokens[i][0] in (_TK_OPEN, _TK_QUOTE):
            at_end = _match_bracketed_at_or_dot(s, tokens, i, "at", _TK_AT)
            if at_end >= 0:
                is_explicit_at = True
        elif tokens[i][0] == _TK_AT:
            # Spaced `@` (`bob @ example.org`), `%40`/`%2540`, or glued literal `@` with obfuscated domain
            # (`bob@example [dot] org`), never `word @handle.foo` which is a normal handle mention!
            is_pct_at = (tokens[i][2] - tokens[i][1]) > 1
            next_ws = i + 1 < tlen and tokens[i + 1][0] in (_TK_SPACE, _TK_NL)
            if next_ws or is_pct_at:
                at_end = i + 1
                is_explicit_at = True
            elif i > 0 and tokens[i - 1][0] not in (_TK_SPACE, _TK_NL):
                at_end = i + 1
                is_glued_literal_at = True
        elif tokens[i][0] == _TK_WORD and s[tokens[i][1]:tokens[i][2]] == "at":
            prev_ok = i > 0 and tokens[i - 1][0] in (_TK_SPACE, _TK_CLOSE, _TK_QUOTE)
            next_ok = i + 1 < tlen and tokens[i + 1][0] in (_TK_SPACE, _TK_OPEN, _TK_QUOTE)
            if prev_ok and next_ok:
                at_end = i + 1
                is_bare_at = True
                os_, oe_ = proj.orig_span(tokens[i][1], tokens[i][2])
                is_upper_at = orig[os_:oe_] == "AT"

        if at_end < 0:
            i += 1
            continue

        loc = _parse_obf_local_left(
            s,
            tokens,
            i,
            floor_tok,
            norm_marker,
            allow_nl=is_explicit_at,
            last_emitted_tok=last_emitted_tok,
            allow_quoted_arbitrary=(is_explicit_at or is_glued_literal_at),
            is_bare_at=is_bare_at,
        )
        if loc is None:
            floor_tok = at_end
            i = at_end
            continue

        local_str, loc_start_tok, local_wrapped = loc
        dom = _parse_obf_domain(s, tokens, at_end, norm_marker, allow_nl=is_explicit_at)
        if dom is None:
            floor_tok = at_end
            i = at_end
            continue

        labels, dom_end_tok, dom_end_char, has_explicit_dot, dom_wrapped, has_spaced_dot = dom
        tld = labels[-1]
        if is_glued_literal_at:
            accepted = has_explicit_dot or has_spaced_dot or dom_wrapped or local_wrapped
        else:
            accepted = (
                is_explicit_at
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
        span_end = dom_end_char
        if span_end == tokens[end_tok - 1][2]:
            while end_tok < tlen and tokens[end_tok][0] == _TK_OPEN:
                next_at_end = _match_bracketed_at_or_dot(s, tokens, end_tok, "at", _TK_AT)
                if next_at_end < 0:
                    break
                next_dom = _parse_obf_domain(s, tokens, next_at_end, norm_marker, allow_nl=True)
                if next_dom is None:
                    break
                end_tok = next_dom[1]
                span_end = next_dom[2]
                if span_end != tokens[end_tok - 1][2]:
                    break

        # Absorb enclosing nested quoted-email shells (e.g. '"x'*N + 'a@example.org' + '" [at] example.org'*N)
        # in ONE strict-O(N) sweep so convergence never peels one layer per pass!
        expanded_nested = False
        while loc_start_tok > last_emitted_tok and end_tok < tlen:
            r_char_limit = span_end + 66
            seen_q: set[str] = set()
            expanded_step = False
            r_tok = end_tok
            while r_tok < tlen and tokens[r_tok][1] < r_char_limit:
                tk_r = tokens[r_tok][0]
                if tk_r == _TK_NL:
                    break
                if tk_r == _TK_QUOTE:
                    r_pos = tokens[r_tok][1]
                    r_bs = 0
                    r_bp = r_pos - 1
                    while r_bp >= span_end and s[r_bp] == "\\":
                        r_bs += 1
                        r_bp -= 1
                    if r_bs % 2 == 1:
                        r_tok += 1
                        continue
                    rc = s[r_pos]
                    if rc not in seen_q:
                        at_tok, had_nl_after_q = _skip_ws_nl_cached(r_tok + 1)
                        nxt_at_end = -1
                        nxt_allow_nl = False
                        if at_tok < tlen:
                            tk_at = tokens[at_tok][0]
                            if tk_at in (_TK_OPEN, _TK_QUOTE):
                                nxt_at_end = _match_bracketed_at_or_dot(s, tokens, at_tok, "at", _TK_AT)
                                if nxt_at_end >= 0:
                                    nxt_allow_nl = True
                            elif tk_at == _TK_AT:
                                nxt_is_pct = (tokens[at_tok][2] - tokens[at_tok][1]) > 1
                                nxt_ws = at_tok + 1 < tlen and tokens[at_tok + 1][0] in (_TK_SPACE, _TK_NL)
                                if nxt_ws or nxt_is_pct or at_tok == r_tok + 1:
                                    nxt_at_end = at_tok + 1
                                    nxt_allow_nl = nxt_ws or nxt_is_pct
                            elif (
                                not had_nl_after_q
                                and tk_at == _TK_WORD
                                and s[tokens[at_tok][1]:tokens[at_tok][2]] == "at"
                            ):
                                if (
                                    at_tok + 1 < tlen
                                    and tokens[at_tok + 1][0] in (_TK_SPACE, _TK_OPEN, _TK_QUOTE)
                                ):
                                    nxt_at_end = at_tok + 1
                                    nxt_allow_nl = False

                        if nxt_at_end >= 0:
                            l_start_char = tokens[loc_start_tok][1]
                            l_char_limit = max(tokens[last_emitted_tok][1], l_start_char - 66)
                            ql = loc_start_tok - 1
                            found_ql = -1
                            while ql >= last_emitted_tok and tokens[ql][1] >= l_char_limit:
                                tk_l = tokens[ql][0]
                                if tk_l == _TK_NL:
                                    break
                                if tk_l == _TK_QUOTE and s[tokens[ql][1]] == rc:
                                    bs = 0
                                    bp = tokens[ql][1] - 1
                                    while bp >= l_char_limit and s[bp] == "\\":
                                        bs += 1
                                        bp -= 1
                                    if bs % 2 == 0:
                                        found_ql = ql
                                        break
                                ql -= 1
                            if found_ql >= 0:
                                nxt_dom = _parse_obf_domain(
                                    s, tokens, nxt_at_end, norm_marker, allow_nl=nxt_allow_nl
                                )
                                if nxt_dom is not None:
                                    loc_start_tok = found_ql
                                    end_tok = nxt_dom[1]
                                    span_end = nxt_dom[2]
                                    expanded_nested = True
                                    expanded_step = True
                                    break
                        seen_q.add(rc)
                        if len(seen_q) == 2:
                            break
                r_tok += 1
            if not expanded_step:
                break

        span_start = tokens[loc_start_tok][1]
        if expanded_nested:
            obf_canon = s[span_start:span_end] if (span_end - span_start) <= 256 else ""
            obf_extra: list[str] = []
        else:
            obf_dom = ".".join(labels)
            obf_canon = f"{local_str}@{obf_dom}"
            obf_extra = []
            if "%" in local_str:
                dec_local = _unquote_email_local(local_str)
                if dec_local != local_str:
                    obf_extra.append(f"{dec_local}@{obf_dom}")
        out.append(
            _RawSpan(
                norm_start=span_start,
                norm_end=span_end,
                kind="email",
                canonical=obf_canon,
                allowable=False,
                extra_keys=tuple(obf_extra),
            )
        )
        last_emitted_tok = end_tok
        floor_tok = end_tok
        i = end_tok

    return out


# ---------------------------------------------------------------------------
# Detector 4: Single-Pass O(N) Phone Scanner (with Date/UUID/IPv4/Decimal Guards)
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
    """Match an attached phone extension (e.g. ;ext=42, ext. 42, x42) on confusable view."""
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


def _is_hex_continuation(norm: str, start_pos: int, end_pos: int, n: int) -> bool:
    """True if norm[start_pos:] is a genuine >=16-char pure hex digest [0-9a-f]+."""
    if end_pos >= n or norm[end_pos] not in _HEX_LETTERS:
        return False
    cur = end_pos
    while cur < n and norm[cur] in _ALNUM:
        if norm[cur] not in _HEX_CHARS:
            return False
        cur += 1
    return (cur - start_pos) >= 16


def _can_open_paren_group(has_plus: bool, groups: list[str]) -> bool:
    """True if '(' may open the next phone group (area code, (+CC), or trunk-zero after +CC / 00 CC)."""
    if len(groups) == 0:
        return True
    if len(groups) == 1:
        return has_plus or (groups[0].startswith("00") and 3 <= len(groups[0]) <= 5)
    if len(groups) == 2:
        return not has_plus and groups[0] == "00" and 1 <= len(groups[1]) <= 3
    return False


def _scan_phones(proj: _ProjectedText, extra_boundaries: frozenset[int] = frozenset()) -> list[_RawSpan]:
    pv = proj.phone_view
    norm = proj.norm
    conf = proj.confusable
    n = len(pv)
    out: list[_RawSpan] = []
    pos = 0
    prev_phone_end = -1

    while pos < n:
        # Skip UUIDs (both hex and all-numeric 8-4-4-4-12) in O(1)
        if norm[pos] in _HEX_CHARS and _is_uuid_at(norm, pos, n):
            pos += 36
            continue

        ch = pv[pos]
        pct_plus_len = 0
        if ch == "%":
            if norm.startswith("%2b", pos):
                pct_plus_len = 3
            elif norm.startswith("%252b", pos):
                pct_plus_len = 5
        is_pct_plus = pct_plus_len > 0
        if not is_pct_plus and ch not in _ASCII_DIGITS and ch not in ("+", "("):
            pos += 1
            continue

        # Left boundary check for bare digit starts: only <digit>. (not immediately after
        # a previously matched phone!) is a decimal fraction — never <alpha>.!
        if ch in _ASCII_DIGITS:
            after_prev_phone_dot = (
                prev_phone_end > 0 and pos == prev_phone_end + 1 and norm[pos - 1] == "."
            )
            is_decimal_dot = (
                not after_prev_phone_dot
                and pos >= 2
                and norm[pos - 1] == "."
                and norm[pos - 2] in _ASCII_DIGITS
            )
            if (
                pos > 0
                and (norm[pos - 1] in _ALNUM or is_decimal_dot)
                and pos not in extra_boundaries
            ):
                pos += 1
                continue

        # Parse phone candidate linearly
        cur = pos
        has_plus = False
        if is_pct_plus:
            has_plus = True
            cur += pct_plus_len
            while cur < n and pv[cur] == " ":
                cur += 1
            if cur >= n or (pv[cur] not in _ASCII_DIGITS and pv[cur] != "("):
                pos += 1
                continue
        elif pv[cur] == "+":
            has_plus = True
            cur += 1
            while cur < n and pv[cur] == " ":
                cur += 1
            if cur >= n or (pv[cur] not in _ASCII_DIGITS and pv[cur] != "("):
                pos += 1
                continue

        groups: list[str] = []
        seps: list[str] = []
        total_digits = 0
        has_paren = False
        has_unmatched_rparen = False
        has_combining_digit = False
        trunk_zero_idx = -1
        last_end = cur

        while cur < n:
            opened = False
            paren_plus = False
            if pv[cur] == "(":
                if _can_open_paren_group(has_plus, groups):
                    opened = True
                    cur += 1
                    while cur < n and pv[cur] == " ":
                        cur += 1
                    if len(groups) == 0 and not has_plus and cur < n:
                        if pv[cur] == "+":
                            has_plus = True
                            paren_plus = True
                            cur += 1
                            while cur < n and pv[cur] == " ":
                                cur += 1
                        elif pv[cur] == "%":
                            if norm.startswith("%2b", cur):
                                has_plus = True
                                paren_plus = True
                                is_pct_plus = True
                                cur += 3
                                while cur < n and pv[cur] == " ":
                                    cur += 1
                            elif norm.startswith("%252b", cur):
                                has_plus = True
                                paren_plus = True
                                is_pct_plus = True
                                cur += 5
                                while cur < n and pv[cur] == " ":
                                    cur += 1
                else:
                    break

            d_chars: list[str] = []
            while cur < n:
                if pv[cur] in _ASCII_DIGITS:
                    d_chars.append(pv[cur])
                    cur += 1
                elif d_chars and _is_combining_mark(pv[cur]):
                    has_combining_digit = True
                    cur += 1
                else:
                    break
            d_len = len(d_chars)
            if d_len == 0:
                break
            d_str = "".join(d_chars)

            just_closed_paren = False
            if opened:
                while cur < n and pv[cur] == " ":
                    cur += 1
                # Allow strictly O(1) bounded 2-group leading paren: (+CC AA), (+CC-AA), (00 CC)
                if (
                    len(groups) == 0
                    and (paren_plus or d_str == "00")
                    and 1 <= d_len <= 4
                    and cur < n
                    and pv[cur] != ")"
                ):
                    p_sep = ""
                    p_cur = cur
                    if pv[p_cur] in ("-", " "):
                        p_sep = pv[p_cur]
                        p_cur += 1
                        while p_cur < n and pv[p_cur] == " ":
                            p_cur += 1
                    elif cur > 0 and pv[cur - 1] == " ":
                        p_sep = " "
                    if p_sep and p_cur < n and pv[p_cur] in _ASCII_DIGITS:
                        d2_chars: list[str] = []
                        while p_cur < n and len(d2_chars) <= 4:
                            if pv[p_cur] in _ASCII_DIGITS:
                                d2_chars.append(pv[p_cur])
                                p_cur += 1
                            elif d2_chars and _is_combining_mark(pv[p_cur]):
                                has_combining_digit = True
                                p_cur += 1
                            else:
                                break
                        d2_len = len(d2_chars)
                        if 1 <= d2_len <= 4 and (d_len + d2_len) <= 6:
                            while p_cur < n and pv[p_cur] == " ":
                                p_cur += 1
                            if p_cur < n and pv[p_cur] == ")":
                                groups.append(d_str)
                                seps.append(p_sep)
                                total_digits += d_len
                                d_str = "".join(d2_chars)
                                d_len = d2_len
                                cur = p_cur
                min_paren_digits = 2 if (len(groups) == 0 and not paren_plus and not has_plus) else 1
                if not (min_paren_digits <= d_len <= 5 and cur < n and pv[cur] == ")"):
                    break
                cur += 1
                has_paren = True
                just_closed_paren = True
                if has_plus and len(groups) == 1 and d_str[0] == "0":
                    trunk_zero_idx = 1
            elif len(groups) == 0 and not has_plus and 2 <= d_len <= 5 and cur < n:
                rp = cur
                while rp < n and pv[rp] == " ":
                    rp += 1
                if rp < n and pv[rp] == ")":
                    if rp == cur:
                        cur += 1
                        has_unmatched_rparen = True
                        just_closed_paren = True
                    else:
                        # Spaced unmatched ')': only consume when followed by another digit group
                        after_rp = rp + 1
                        while after_rp < n and pv[after_rp] == " ":
                            after_rp += 1
                        if after_rp < n and pv[after_rp] in _ASCII_DIGITS:
                            cur = rp + 1
                            has_unmatched_rparen = True
                            just_closed_paren = True

            if groups and total_digits + d_len > 15:
                break

            groups.append(d_str)
            total_digits += d_len
            last_end = cur

            # Real phone numbers have at most 6 digit groups (prevents 1.1.1.1.1.1.1 version floods)
            if len(groups) >= 6:
                break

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

            # Stop after a complete date/year-range before space, or IPv4 before space or '/'
            # so timestamps ("2024-05-01 10:30"), CIDR ("10.0.0.1/24"), and IPv4+port ("192.168.1.1 8080")
            # are never merged into phone candidates, while trailing real phones are scanned next!
            if not has_plus and not has_paren and not has_unmatched_rparen and cur < n:
                if pv[cur] == " " and _is_date_or_year_range(groups, seps):
                    break
                if pv[cur] in (" ", "/") and _is_ipv4(groups, seps):
                    break

            # Stop after >=10 digits using punctuation separators before a space (unless space-hyphen)
            if (
                len(groups) >= 2
                and total_digits >= 10
                and any(sp in ("-", ".", "/") for sp in seps)
                and cur < n
                and pv[cur] == " "
            ):
                # Peek past spaces: if it's NOT a spaced hyphen continuation, stop
                peek_sp = cur
                while peek_sp < n and pv[peek_sp] == " ":
                    peek_sp += 1
                if peek_sp >= n or pv[peek_sp] not in ("-", ".", "/"):
                    break

            if cur >= n:
                break
            sep_ch = pv[cur]
            if sep_ch in ("-", ".", "/", " "):
                nxt = cur + 1
                eff_sep = sep_ch
                if sep_ch == " ":
                    while nxt < n and pv[nxt] == " ":
                        nxt += 1
                    if nxt < n and pv[nxt] in ("-", ".", "/"):
                        eff_sep = pv[nxt]
                        nxt += 1
                        while nxt < n and pv[nxt] == " ":
                            nxt += 1
                else:
                    while nxt < n and pv[nxt] == " ":
                        nxt += 1
                if nxt < n and (
                    pv[nxt] in _ASCII_DIGITS
                    or (_can_open_paren_group(has_plus, groups) and pv[nxt] == "(")
                ):
                    seps.append(eff_sep)
                    cur = nxt
                    continue
            elif _can_open_paren_group(has_plus, groups) and pv[cur] == "(":
                # Compact international paren: +CC(AAA)NNN-NNNN, +CC(0AA)NNN-NNNN, +CC(0)AA, 00CC(0)AA
                seps.append("")
                continue
            elif just_closed_paren and pv[cur] in _ASCII_DIGITS:
                # Immediately adjacent after closing paren: AAA)NNN-NNNN, +CC(0AA)NNN-NNNN, +CC(0)AA
                seps.append("")
                continue
            break

        if not groups:
            pos += 1
            continue

        # Check for attached extension on confusable view (catches Cyrillic ext/x)
        ext_end = _match_extension(conf, last_end, n)
        ext_digits = _extract_extension_digits(conf, last_end, ext_end) if ext_end > last_end else ""
        final_end = ext_end

        # Restrict hex-continuation guard strictly to >=16-char unformatted pure hex digests
        if (
            len(groups) == 1
            and not has_plus
            and not has_paren
            and not has_combining_digit
            and not proj.is_stealth(pos, final_end)
            and _is_hex_continuation(norm, pos, final_end, n)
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
            if 7 <= total_digits <= 15 and len(groups) <= 6:
                if has_plus or has_paren or has_unmatched_rparen or bool(ext_digits):
                    valid = True
                elif _is_date_or_year_range(groups, seps):
                    valid = False
                elif _is_ipv4(groups, seps):
                    valid = False
                elif all(sp == "." for sp in seps) and len(groups) > 4:
                    valid = False
                elif len(groups) == 2 and seps == ["."]:
                    # Allow 3.4 / 4.4 / 3.7 dotted phones (e.g. 555.0142, 201.5550142); reject decimals like 3.14159265
                    valid = (
                        (len(groups[0]) >= 3 and len(groups[1]) in (3, 4))
                        or (len(groups[0]) == 3 and len(groups[1]) == 7)
                    )
                elif len(groups) == 2 and seps == [" "]:
                    valid = (
                        (len(groups[0]), len(groups[1])) in ((3, 4), (4, 4), (3, 7))
                        or total_digits >= 10
                    )
                else:
                    valid = True

        if valid:
            digits = "".join(groups)
            primary, strict_keys, loose_keys = _phone_canonical_keys(
                digits,
                has_plus=has_plus,
                trunk_zero_group_idx=trunk_zero_idx,
                groups=tuple(groups),
                ext=ext_digits,
            )
            is_clean = (
                not is_pct_plus
                and not has_combining_digit
                and not proj.is_stealth(pos, final_end)
                and not has_unmatched_rparen
                and not bool(ext_digits)
            )
            # Store strict_keys first only via primary + loose_keys; own-check validates '+' strictly!
            all_keys = tuple(dict.fromkeys((*strict_keys, *loose_keys)))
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
            prev_phone_end = final_end
            pos = final_end
        else:
            pos = max(last_end, pos + 1)

    return out


# ---------------------------------------------------------------------------
# Detector 5: Single-Pass O(N) @handle Scanner
# ---------------------------------------------------------------------------

def _is_handle_body_char(ch: str) -> bool:
    return (
        ch in _HANDLE_BODY_CHARS
        or (ord(ch) >= 128 and (ch.isalpha() or unicodedata.category(ch) in ("Mn", "Mc")))
    )


def _scan_handles(
    proj: _ProjectedText,
    email_spans: list[_RawSpan],
    extra_boundaries: frozenset[int] = frozenset(),
    norm_marker: str = "",
) -> list[_RawSpan]:
    s = proj.confusable
    n = len(s)
    out: list[_RawSpan] = []
    pos = 0
    ei = 0
    elen = len(email_spans)
    prev_handle_end = -1
    marker_head = ""
    if norm_marker:
        mlen = len(norm_marker)
        mh = 0
        while mh < mlen:
            mch = norm_marker[mh]
            if _is_handle_body_char(mch):
                mh += 1
            elif mch in (".", "-") and mh + 1 < mlen and _is_handle_body_char(norm_marker[mh + 1]):
                mh += 1
            else:
                break
        marker_head = norm_marker[:mh]

    while pos < n:
        idx = s.find("@", pos)
        if idx < 0:
            break

        while ei < elen and email_spans[ei].norm_end <= idx:
            ei += 1
        if ei < elen and email_spans[ei].norm_start <= idx < email_spans[ei].norm_end:
            pos = email_spans[ei].norm_end
            continue

        # Only alnum/Unicode letter/mark directly before '@' blocks a handle (allow '.', '_', '-', etc.!)
        if (
            idx > 0
            and (
                s[idx - 1] in _ALNUM
                or (ord(s[idx - 1]) >= 128 and (s[idx - 1].isalpha() or unicodedata.category(s[idx - 1]) in ("Mn", "Mc")))
            )
            and idx != prev_handle_end
            and idx not in extra_boundaries
        ):
            pos = idx + 1
            continue

        cur = idx + 1
        while cur < n:
            ch = s[cur]
            if _is_handle_body_char(ch):
                cur += 1
            elif ch in (".", "-") and cur + 1 < n and _is_handle_body_char(s[cur + 1]):
                cur += 1
            else:
                break

        body = s[idx + 1:cur]
        if marker_head and body == marker_head and s.startswith(norm_marker, idx + 1):
            pos = max(cur, idx + 1 + len(norm_marker))
            continue
        effective_body = body
        if (
            marker_head
            and effective_body.endswith(marker_head)
            and s.startswith(norm_marker, idx + 1 + len(effective_body) - len(marker_head))
        ):
            effective_body = effective_body[:-len(marker_head)]
            if effective_body and effective_body[-1] in ("-", ".", "_"):
                effective_body = effective_body[:-1]
        base_len = sum(1 for c in effective_body if not _is_combining_mark(c))
        has_letter = any(c in _ASCII_LETTERS or (ord(c) >= 128 and c.isalpha()) for c in effective_body)
        if base_len >= 2 and has_letter:
            out.append(
                _RawSpan(
                    norm_start=idx,
                    norm_end=cur,
                    kind="handle",
                    canonical=f"@{body}",
                    allowable=(effective_body == body) and not proj.is_stealth(idx, cur),
                )
            )
            prev_handle_end = cur
            pos = cur
        else:
            pos = idx + 1

    return out


# ---------------------------------------------------------------------------
# Detector 6: Single-Pass O(N) reporter-of:<id> Scanner (Right-to-Left Nesting)
# ---------------------------------------------------------------------------

def _scan_reporter_refs(
    proj: _ProjectedText,
    norm_marker: str,
    span_end_by_start: dict[int, int],
) -> list[_RawSpan]:
    s = proj.confusable
    norm = proj.norm
    n = len(s)
    needle = "reporter-of:"
    nlen = len(needle)

    # Collect all 'reporter-of:' occurrences unconditionally in one O(N) pass
    starts: list[int] = []
    pos = 0
    while pos < n:
        idx = s.find(needle, pos)
        if idx < 0:
            break
        starts.append(idx)
        pos = idx + nlen

    if not starts:
        return []

    # Resolve right-to-left with next_idx cap so glued/nested reporter-of: runs
    # (e.g. "reporter-of:x"*K, "reporter-of:(x"*K, nested wrappers) stay strict O(N)!
    resolved_ends = dict(span_end_by_start)
    ws_skip_cache: dict[int, int] = {}
    out: list[_RawSpan] = []
    next_idx = n

    def _skip_ws_cached(start_pos: int) -> int:
        cached = ws_skip_cache.get(start_pos)
        if cached is not None:
            return cached
        p = start_pos
        while p < n and s[p] in (" ", "\n"):
            p += 1
        ws_skip_cache[start_pos] = p
        return p

    for idx in reversed(starts):
        limit = next_idx
        next_idx = idx

        after = idx + nlen
        spaced = False
        while after < limit and s[after] in (" ", "\n"):
            spaced = True
            after += 1
        if after >= n:
            continue

        # 1. Direct redaction_marker after reporter-of: (cures R3 marker bypass)
        if norm_marker and norm.startswith(norm_marker, after):
            end = after + len(norm_marker)
            resolved_ends[idx] = max(resolved_ends.get(idx, 0), end)
            out.append(
                _RawSpan(
                    norm_start=idx,
                    norm_end=end,
                    kind="reporter_ref",
                    canonical=f"reporter-of:{norm_marker}",
                    allowable=False,
                )
            )
            continue

        # 2. Existing contact or inner reporter-of: span starting right at after
        if after in resolved_ends:
            end = resolved_ends[after]
            resolved_ends[idx] = max(resolved_ends.get(idx, 0), end)
            out.append(
                _RawSpan(
                    norm_start=idx,
                    norm_end=end,
                    kind="reporter_ref",
                    canonical="reporter-of:",
                    allowable=False,
                )
            )
            continue

        # 3. Paired wrapper around ID, marker, or inner span: (...), "...", '...', <...>, [...], {...}
        if s[after] in _WRAPPER_CLOSE:
            close_ch = _WRAPPER_CLOSE[s[after]]
            inner_start = after + 1
            while inner_start < limit and s[inner_start] in (" ", "\n"):
                inner_start += 1
            end = -1
            subsumed_inner = False
            if inner_start < n and norm_marker and norm.startswith(norm_marker, inner_start):
                cand = inner_start + len(norm_marker)
                tail = _skip_ws_cached(cand)
                end = tail + 1 if (tail < n and s[tail] == close_ch) else cand
                subsumed_inner = True
            elif inner_start in resolved_ends:
                cand = resolved_ends[inner_start]
                tail = _skip_ws_cached(cand)
                end = tail + 1 if (tail < n and s[tail] == close_ch) else cand
                subsumed_inner = True
            else:
                # Single non-whitespace wrapped ID token, capped at limit (strict O(N)!)
                cur = inner_start
                while cur < limit and s[cur] not in (" ", "\n", close_ch):
                    cur += 1
                if cur == limit and limit in resolved_ends:
                    cand = resolved_ends[limit]
                    tail = _skip_ws_cached(cand)
                    end = tail + 1 if (tail < n and s[tail] == close_ch) else cand
                    subsumed_inner = True
                elif cur > inner_start:
                    tail = cur
                    while tail < limit and s[tail] in (" ", "\n"):
                        tail += 1
                    end = tail + 1 if (tail < limit and s[tail] == close_ch) else cur
            if end > after:
                resolved_ends[idx] = max(resolved_ends.get(idx, 0), end)
                if subsumed_inner or (end - inner_start) > 128:
                    canon = "reporter-of:"
                    extra_k: tuple[str, ...] = ()
                else:
                    raw_inner = norm[inner_start:end - (1 if s[end - 1] == close_ch else 0)].strip()
                    canon = f"reporter-of:{raw_inner}"
                    extra_k = (raw_inner, *_uuid_variants(raw_inner)) if raw_inner else ()
                out.append(
                    _RawSpan(
                        norm_start=idx,
                        norm_end=end,
                        kind="reporter_ref",
                        canonical=canon,
                        allowable=False,
                        extra_keys=extra_k,
                    )
                )
                continue

        # 4. Standard unquoted ID token, capped at limit (strict O(N)!)
        end = after
        jumped = False
        while end < limit and s[end] not in _REPORTER_STOP_CHARS:
            end += 1
        if end == limit and limit in resolved_ends:
            end = resolved_ends[limit]
            jumped = True
        else:
            while end > after and s[end - 1] in (".", ":"):
                end -= 1

        if end > after:
            resolved_ends[idx] = max(resolved_ends.get(idx, 0), end)
            if jumped or (end - after) > 128:
                out.append(
                    _RawSpan(
                        norm_start=idx,
                        norm_end=end,
                        kind="reporter_ref",
                        canonical="reporter-of:",
                        allowable=False,
                    )
                )
            else:
                rid_norm = norm[after:end]
                is_clean = (
                    not spaced
                    and not proj.is_stealth(idx, end)
                    and rid_norm != norm_marker
                    and "@" not in rid_norm
                    and "%40" not in rid_norm
                )
                extra_r = (rid_norm, *_uuid_variants(rid_norm))
                out.append(
                    _RawSpan(
                        norm_start=idx,
                        norm_end=end,
                        kind="reporter_ref",
                        canonical=f"reporter-of:{rid_norm}",
                        allowable=is_clean,
                        extra_keys=extra_r,
                    )
                )

    out.reverse()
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
    if isinstance(items, (str, bytes, bytearray, Mapping)):
        raise ValueError(f"{name} must be a collection of str, not a str/bytes/Mapping")
    try:
        it = iter(items)  # type: ignore[arg-type]
    except TypeError:
        raise ValueError(f"{name} must be a collection of str") from None
    return tuple(_validate_exact_str(item, f"{name} element") for item in it)


def _scan_raw_all(
    proj: _ProjectedText, norm_marker: str, conf_marker: str | None = None
) -> list[_RawSpan]:
    cm = norm_marker if conf_marker is None else conf_marker
    plain_emails = _scan_plain_emails(proj, cm)
    obf_emails = _scan_obfuscated_emails(proj, cm)
    email_ends = frozenset(sp.norm_end for sp in (*plain_emails, *obf_emails))

    phones = _scan_phones(proj, email_ends)
    mid_ends = email_ends | frozenset(sp.norm_end for sp in phones)

    uris = _scan_uris(proj, mid_ends, cm)
    handle_ends = mid_ends | frozenset(sp.norm_end for sp in uris)
    handles = _scan_handles(proj, plain_emails, handle_ends, cm)

    span_end_by_start: dict[int, int] = {}
    for sp in (*plain_emails, *obf_emails, *phones, *uris, *handles):
        prev = span_end_by_start.get(sp.norm_start, 0)
        if sp.norm_end > prev:
            span_end_by_start[sp.norm_start] = sp.norm_end

    reporters = _scan_reporter_refs(proj, norm_marker, span_end_by_start)
    return uris + reporters + plain_emails + obf_emails + phones + handles


def _build_identity_sets(
    own_identities: tuple[str, ...],
    own_report_ids: tuple[str, ...],
    implicated_identities: tuple[str, ...],
    norm_marker: str,
) -> tuple[set[str], set[str], set[str], set[str], set[str]]:
    """Build (own_id_keys, own_e164_keys, own_local_phone_keys, own_report_keys, implicated_keys)."""
    own_id_keys: set[str] = set()
    own_e164_keys: set[str] = set()
    own_local_phone_keys: set[str] = set()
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
        # Only extract phone keys when the own_identity itself is a phone (never a URI/email)
        if (
            ":" not in stripped
            and "@" not in stripped
            and "/" not in stripped
            and "#" not in stripped
            and "?" not in stripped
        ):
            e164_ks, local_ks = _extract_own_phone_keys(stripped)
            for pk in e164_ks:
                if pk != norm_marker:
                    own_e164_keys.add(pk)
            for pk in local_ks:
                if pk != norm_marker:
                    own_local_phone_keys.add(pk)

    for raw in own_report_ids:
        stripped = raw.strip()
        if not stripped:
            continue
        low = _ascii_lower(stripped)
        if low.startswith("reporter-of:"):
            low = low[12:].strip()
        if low and low != norm_marker:
            own_report_keys.add(low)

    def _add_imp_key(val: str) -> None:
        if not val:
            return
        implicated_keys.add(val)
        folded = _implicated_fold(val)
        if folded:
            implicated_keys.add(folded)
        for uv in _uuid_variants(val):
            implicated_keys.add(uv)

    for raw in implicated_identities:
        stripped = raw.strip()
        if not stripped:
            continue
        proj = _ProjectedText(stripped)
        for view in (_ascii_lower(stripped), proj.norm.strip(), proj.confusable.strip()):
            if view:
                _add_imp_key(view)
                if view.startswith("reporter-of:"):
                    _add_imp_key(view[12:].strip())
        for pk in _extract_implicated_phone_keys(stripped):
            _add_imp_key(pk)
        # Run the canonical scanner on implicated entries so obfuscated emails,
        # percent-encoded emails, URIs, fragments, and handles resolve identically!
        for sp in _scan_raw_all(proj, ""):
            _add_imp_key(sp.canonical)
            for ek in sp.extra_keys:
                _add_imp_key(ek)
        if (
            ":" in proj.confusable
            or "whatsapp.com" in proj.confusable
            or "wa.me" in proj.confusable
            or "t.me" in proj.confusable
            or "telegram.me" in proj.confusable
        ):
            for ek in _extract_uri_extra_keys(proj.confusable.strip()):
                _add_imp_key(ek)

    return own_id_keys, own_e164_keys, own_local_phone_keys, own_report_keys, implicated_keys


def _is_allowed_own(
    kind: str,
    canonical: str,
    all_keys: tuple[str, ...],
    own_id_keys: set[str],
    own_e164_keys: set[str],
    own_local_phone_keys: set[str],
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
        # Strict E.164 vs local phone separation prevents foreign country-code smuggling!
        if canonical.startswith("+"):
            return canonical in own_e164_keys or any(
                k.startswith("+") and k in own_e164_keys for k in all_keys
            )
        return canonical in own_local_phone_keys
    if kind == "uri":
        return canonical in own_id_keys
    return False


_FORBIDDEN_MARKER_WORDS: frozenset[str] = frozenset(
    {
        "at", "dot", "ext", "extension", "isub", "x",
        "tel", "sms", "smsto", "mms", "mmsto", "mailto", "callto",
        "facetime", "facetime-audio", "skype", "sip", "sips",
        "whatsapp", "tg", "viber", "http", "https", "reporter-of",
    }
)
_FORBIDDEN_MARKER_CHARS = frozenset("@:/.?#+;%")
_MARKER_TOKEN_SPLIT = str.maketrans({ch: " " for ch in "()[]{}<>\"'_- \t\n"})


def _validate_redaction_marker(marker: object) -> str:
    m = _validate_exact_str(marker, "redaction_marker")
    proj = _ProjectedText(m)
    stripped = proj.confusable.strip()
    if not stripped:
        raise ValueError("redaction_marker must contain visible non-whitespace characters")
    if len(proj.norm) != len(m):
        raise ValueError("redaction_marker must not contain invisible or ignorable characters")
    if any(ch in _FORBIDDEN_MARKER_CHARS for ch in stripped):
        raise ValueError("redaction_marker must not contain identifier/URI delimiter characters")
    if stripped[0] in _ASCII_DIGITS or stripped[-1] in _ASCII_DIGITS:
        raise ValueError("redaction_marker must not start or end with a digit")
    unwrapped = stripped.strip("()[]{}<>\"'_- ")
    tokens = stripped.translate(_MARKER_TOKEN_SPLIT).split()
    if (
        stripped in _FORBIDDEN_MARKER_WORDS
        or unwrapped in _FORBIDDEN_MARKER_WORDS
        or any(tok in _FORBIDDEN_MARKER_WORDS for tok in tokens)
    ):
        raise ValueError("redaction_marker must not contain an identifier or obfuscation keyword")
    if _scan_raw_all(proj, ""):
        raise ValueError("redaction_marker must not itself match a redactable identifier")
    return m


def _apply_spans(text: str, spans: list[FindingSpan], redaction_marker: str) -> str:
    parts: list[str] = []
    cursor = 0
    for sp in spans:
        if sp.start > cursor:
            parts.append(text[cursor:sp.start])
        parts.append(redaction_marker)
        cursor = sp.end
    if cursor < len(text):
        parts.append(text[cursor:])
    return "".join(parts)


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

    marker_proj = _ProjectedText(marker)
    norm_marker = marker_proj.norm.strip()
    conf_marker = marker_proj.confusable.strip()
    proj = _ProjectedText(text)
    raw_spans = _scan_raw_all(proj, norm_marker, conf_marker)
    if not raw_spans:
        return []

    (
        own_id_keys,
        own_e164_keys,
        own_local_phone_keys,
        own_report_keys,
        implicated_keys,
    ) = _build_identity_sets(own_ids, own_rpts, imp_ids, norm_marker)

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

        # W6-3 Priority Law: implicated_identities ALWAYS wins (with Unicode §3.13 closure & UUID parity)!
        is_implicated = False
        if implicated_keys:
            for k in all_keys:
                if k in implicated_keys:
                    is_implicated = True
                    break
                if not k.isascii() and _implicated_fold(k) in implicated_keys:
                    is_implicated = True
                    break
                if 32 <= len(k) <= 72:
                    if any(uv in implicated_keys for uv in _uuid_variants(k)):
                        is_implicated = True
                        break
        is_allowed = (
            not is_implicated
            and m_allowable
            and _is_allowed_own(
                m_kind,
                m_canonical,
                all_keys,
                own_id_keys,
                own_e164_keys,
                own_local_phone_keys,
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

    out = _apply_spans(text, spans, redaction_marker)

    # Converge unconditionally until zero residual leaks remain (handles arbitrary
    # valid custom markers such as _REDACTED_ / ---REDACTED--- and deep nesting).
    seen_outputs: set[str] = {out}
    while True:
        residual = scan_text_spans(
            out,
            redaction_marker=redaction_marker,
            own_identities=own_identities,
            own_report_ids=own_report_ids,
            implicated_identities=implicated_identities,
        )
        if not residual:
            break
        nxt = _apply_spans(out, residual, redaction_marker)
        if nxt in seen_outputs:
            raise ValueError("redaction failed to converge without residual leaks")
        seen_outputs.add(nxt)
        out = nxt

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
