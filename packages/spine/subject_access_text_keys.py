"""Linear text projection, closed marker policy, and identity key algebra
(PR-504b-1, part 1 of the structurally O(N) #504b text redactor).

Pure Python stdlib only; zero imports from `subject_access_core`, zero DB,
zero walled paths. Provides: closed marker policy, single-pass linear O(N)
text projection with monotonic index mapping, bounded multi-pass percent-
decoding, asymmetric strict-vs-loose phone/email/URI/UUID/handle key
extractors, and `IdentityKeySet` with W6-3 implicated precedence.
"""
from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from functools import lru_cache
import re
import unicodedata
import urllib.parse

__all__ = [
    "DEFAULT_REDACTION_MARKER", "MAX_TEXT_BYTES", "MAX_UNQUOTE_ROUNDS",
    "IdentityKeySet", "ProjectedText",
    "extract_email_keys", "extract_handle_keys", "extract_identity_keys",
    "extract_uri_keys", "extract_uuid_keys", "fold_text",
    "has_percent_encoding", "parse_phone_keys", "project_text",
    "unquote_bounded", "validate_redaction_marker",
]

DEFAULT_REDACTION_MARKER = "[REDACTED]"
MAX_TEXT_BYTES = 1_048_576
MAX_UNQUOTE_ROUNDS = 4

_KeyPair = tuple[frozenset[tuple[str, str]], frozenset[tuple[str, str]]]
_EMPTY_KEYS: _KeyPair = (frozenset(), frozenset())

_MARKER_RE = re.compile(r"\A\[[A-Z][A-Z0-9_-]{0,31}\]\Z", re.ASCII)
_PERCENT_HEX_RE = re.compile(r"%[0-9A-Fa-f]{2}")

_EXTRA_INVISIBLE_CHARS: frozenset[str] = frozenset({
    "\u034f", "\u115f", "\u1160", "\u3164", "\uffa0", "\u17b4", "\u17b5",
    "\u180b", "\u180c", "\u180d", "\u180e", "\u180f", "\u2800",
    "\U00013441", "\U00013442", "\U00016fe4", "\U0001bc9d", "\U0001d159",
    *(chr(cp) for cp in range(0xFE00, 0xFE10)),
    *(chr(cp) for cp in range(0xE0100, 0xE01F0)),
})
_COMBINING_CATEGORIES: frozenset[str] = frozenset({"Mn", "Mc", "Me"})
_INVISIBLE_CATEGORIES: frozenset[str] = frozenset({"Cf", "Cc", "Co"})


def _is_invisible_codepoint(ch: str, cat: str) -> bool:
    cp = ord(ch)
    return (
        cat in _INVISIBLE_CATEGORIES
        or ch in _EXTRA_INVISIBLE_CHARS
        or 0xFDD0 <= cp <= 0xFDEF
        or (cp & 0xFFFE) == 0xFFFE
    )


def _char_map(pairs: tuple[tuple[str, str], ...]) -> dict[str, str]:
    out: dict[str, str] = {}
    for src, dst in pairs:
        if len(dst) == 1:
            for ch in src:
                out[ch] = dst
        else:
            for ch, target in zip(src, dst, strict=True):
                out[ch] = target
    return out


# Pre-NFKD/casefold confusables (Cyrillic/Greek upper, sigmas, ypogegrammeni, double prime).
_PRE_CONFUSABLE: dict[str, str] = _char_map((
    ("\u0410\u0412\u0421\u0415\u041d\u0406\u0408\u041a\u041c\u041e\u0420\u0405\u0422\u0425\u04ae",
     "abcehijkmopstxy"),
    ("\u0391\u0392\u0395\u0396\u0397\u0399\u039a\u039c\u039d\u039f\u03a1\u03a4\u03a5\u03a7",
     "abezhikmnoptyx"),
    ("\u03c2\u03f2\u03f9", "c"),
    ("\u0345", "i"),
    ("\u2033", '"'),
))

# Post-NFKD/casefold confusables (Cyrillic/Greek/Latin lower and punctuation).
_POST_CONFUSABLE: dict[str, str] = _char_map((
    ("\u0430\u0441\u0435\u04bb\u0456\u0458\u04cf\u043e\u0440\u0455\u0445\u0443\u0501\u051b\u051d\u0475",
     "acehijlopsxydqwv"),
    ("\u03b1\u03b5\u03b9\u03ba\u03bd\u03bf\u03c1\u03c4\u03c5\u03c7\u03f3\u0131\u0261",
     "aeikvoptuxjig"),
    ("\u3002\uff61\u00b7\u2219\u2022\u2027\u30fb\u22c5", "."),
    ("\u2010\u2011\u2012\u2013\u2014\u2015\u2212\u2043\ufe58\u058a\u1806", "-"),
    ("\u2795", "+"),
    ("\u3010\u3014\u3016\u27e6", "["), ("\u3011\u3015\u3017\u27e7", "]"),
    ("\u2768\u276a", "("), ("\u2769\u276b", ")"),
    ("\u27e8\u3008", "<"), ("\u27e9\u3009", ">"),
    ("\u201c\u201d\u201e\u201f\u00ab\u00bb\u301d\u301e", '"'),
    ("\u2018\u2019\u201a\u201b\u2032\u02bc", "'"),
    ("\u2236\ua789", ":"), ("\u2044\u2215", "/"),
))

# Structural URI delimiter confusables normalized before urlsplit (preserves %XX).
_URI_DELIM_CONFUSABLE: dict[str, str] = _char_map((
    ("\uff0f\u2044\u2215", "/"),
    ("\uff1f\ufe56", "?"),
    ("\uff03\ufe5f", "#"),
    ("\uff1a\ufe55\u2236\ua789", ":"),
    ("\uff1b\ufe54", ";"),
    ("\uff1d\ufe66", "="),
    ("\uff06\ufe60", "&"),
    ("\uff0c\ufe50", ","),
    ("\u3002\uff0e\uff61\u2024\ufe52\u00b7\u2219\u2022\u2027\u30fb\u22c5", "."),
))

_PHONE_CHARS_RE = re.compile(r"\A\+?[\d\s.\-/()]+\Z", re.ASCII)
_PAREN_ZERO_RE = re.compile(r"\(\s*0\s*\)")
_REPEAT_SEP_RE = re.compile(r"[.\-/]\s*[.\-/]|\+\s*[.\-/]")
_PLUS_TRUNK_RE = re.compile(
    r"\A\+\s*([1-9]\d{0,2})[\s.\-/]*\(\s*0\s*\)[\s.\-/]*([\d\s.\-/()]+)\Z", re.ASCII)
_IDD_TRUNK_RE = re.compile(
    r"\A00[\s.\-/]*([1-9]\d{0,2})[\s.\-/]*\(\s*0\s*\)[\s.\-/]*([\d\s.\-/()]+)\Z", re.ASCII)

_QUOTED_EMAIL_RE = re.compile(r'\A"((?:[^"\\]|\\.)+)"@([^\s@]+)\Z')
_UNESCAPE_RE = re.compile(r"\\(.)")
_PLAIN_LOCAL_RE = re.compile(r"\A[a-z0-9.!#$%&'*+/=?^_`{|}~-]+\Z", re.ASCII)
_DNS_LABEL_RE = re.compile(r"\A[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\Z", re.ASCII)
_TLD_RE = re.compile(r"\A(?:[a-z]{2,63}|xn--[a-z0-9-]{2,59})\Z", re.ASCII)
_BRACKET_AT_RE = re.compile(r"[\[\(\{<]\s*at\s*[\]\)\}>]")
_BRACKET_DOT_RE = re.compile(r"[\[\(\{<]\s*dot\s*[\]\)\}>]")
_DECORATIVE_TOKEN_RE = re.compile(r"[\[\(\{<]\s*([^\s\[\]\(\)\{\}<>]+)\s*[\]\)\}>]")
_WORD_AT_RE = re.compile(r"(?<=\s)at(?=\s)")
_WORD_DOT_RE = re.compile(r"(?<=\s)dot(?=\s)")
_SPACE_AT_RE = re.compile(r"\s*@\s*")
_SPACE_DOT_RE = re.compile(r"\s*\.\s*")
_WRAPPER_SQUOTE_RE = re.compile(r"(?<![a-z0-9])'|'(?![a-z0-9])")

_SCHEME_RE = re.compile(r"\A([a-z][a-z0-9+.-]*):(.*)\Z", re.DOTALL)
_UUID_HYPHEN_RE = re.compile(
    r"\A[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\Z", re.ASCII)
_UUID_COMPACT_RE = re.compile(r"\A[0-9a-f]{32}\Z", re.ASCII)
_HANDLE_BODY_RE = re.compile(r"\A[a-z0-9_][a-z0-9_.-]{0,63}\Z", re.ASCII)
_SKYPE_LIVE_CID_RE = re.compile(r"\Alive:\.cid\.[a-z0-9][a-z0-9._-]{0,63}\Z", re.ASCII)
_TG_RESERVED: frozenset[str] = frozenset({
    "addstickers", "c", "iv", "joinchat", "proxy", "share", "socks",
})


def _validate_positive_int(value: object, label: str) -> int:
    if type(value) is not int or value <= 0:
        raise ValueError(f"{label} must be a positive exact int")
    return value


def _validate_exact_str(text: object, *, max_bytes: int = MAX_TEXT_BYTES,
                        label: str = "text") -> str:
    limit = _validate_positive_int(max_bytes, "max_bytes")
    if type(text) is not str:
        raise ValueError(f"{label} must be exact str")
    if len(text) > limit:
        raise ValueError(f"{label} exceeds max_bytes")
    try:
        encoded = text.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise ValueError(f"{label} contains lone UTF-16 surrogate") from exc
    if len(encoded) > limit:
        raise ValueError(f"{label} exceeds max_bytes")
    return text


def validate_redaction_marker(marker: object) -> str:
    """Validate a closed ASCII uppercase bracketed tag (`[A-Z][A-Z0-9_-]{0,31}`)."""
    if type(marker) is not str:
        raise ValueError("redaction marker must be exact str")
    if not marker.isascii() or _MARKER_RE.fullmatch(marker) is None:
        raise ValueError(
            "redaction marker must be an ASCII bracketed uppercase tag of 1..32 chars"
        )
    return marker


@dataclass(frozen=True, slots=True)
class ProjectedText:
    """Normalized projection of `raw` with monotonic character span mapping."""

    raw: str
    norm: str
    orig_starts: tuple[int, ...]
    orig_ends: tuple[int, ...]


def _is_spacing_diacritic(ch: str, cat: str) -> bool:
    if cat != "Sk":
        return False
    nfkd = unicodedata.normalize("NFKD", ch)
    return bool(nfkd) and any(unicodedata.category(c) in _COMBINING_CATEGORIES for c in nfkd) and all(
        c.isspace() or unicodedata.category(c) in _COMBINING_CATEGORIES for c in nfkd
    )


@lru_cache(maxsize=4096)
def _project_non_ascii_char(ch: str) -> tuple[str, bool, bool]:
    """Project one non-ASCII char to `(folded, is_combining, is_obfuscated)`."""
    cat = unicodedata.category(ch)
    if _is_invisible_codepoint(ch, cat):
        return ("", False, True)
    pre = _PRE_CONFUSABLE.get(ch)
    if pre is not None:
        return (pre, False, True)
    if cat in _COMBINING_CATEGORIES or _is_spacing_diacritic(ch, cat):
        return ("", True, True)
    if cat == "Zs":
        return (" ", False, True)

    nfkd = unicodedata.normalize("NFKD", ch)
    pre_mapped = "".join(_PRE_CONFUSABLE.get(c, c) for c in nfkd)
    expanded = unicodedata.normalize("NFKD", pre_mapped.casefold()).casefold()
    obf = (nfkd != ch) or (pre_mapped != nfkd) or (len(expanded) != 1)
    out: list[str] = []
    for sub in expanded:
        sub_ord = ord(sub)
        if sub_ord < 0x80:
            obf = True
            if 0x20 <= sub_ord <= 0x7E or sub_ord in (9, 10, 13):
                out.append(sub)
            continue
        sub_cat = unicodedata.category(sub)
        if _is_invisible_codepoint(sub, sub_cat) or sub_cat in _COMBINING_CATEGORIES:
            obf = True
            continue
        post = _POST_CONFUSABLE.get(sub)
        if post is not None:
            out.append(post)
            obf = True
        elif sub_cat == "Zs":
            out.append(" ")
            obf = True
        elif sub_cat == "Nd":
            try:
                out.append(str(unicodedata.digit(sub)))
                obf = True
            except ValueError:
                out.append(sub)
        else:
            out.append(sub)
    return ("".join(out), False, obf)


def _has_obfuscation(text: str) -> bool:
    for ch in text:
        code = ord(ch)
        if code < 0x80:
            if not (0x20 <= code <= 0x7E or code in (9, 10, 13)):
                return True
        elif _project_non_ascii_char(ch)[2]:
            return True
    return False


def project_text(text: object, *, max_bytes: int = MAX_TEXT_BYTES) -> ProjectedText:
    """Project `text` in a single linear O(N) pass with monotonic back-mapping."""
    raw = _validate_exact_str(text, max_bytes=max_bytes, label="text")
    out_chars: list[str] = []
    starts: list[int] = []
    ends: list[int] = []
    tail_end = 0

    for idx, ch in enumerate(raw):
        code = ord(ch)
        if code < 0x80:
            if 0x41 <= code <= 0x5A:
                out_chars.append(chr(code + 32))
                starts.append(idx)
                ends.append(idx + 1)
                tail_end = idx + 1
            elif 0x20 <= code <= 0x7E or code in (9, 10, 13):
                out_chars.append(ch)
                starts.append(idx)
                ends.append(idx + 1)
                tail_end = idx + 1
            elif ends and tail_end == idx:
                tail_end = idx + 1
            continue

        folded_sub, is_comb, _ = _project_non_ascii_char(ch)
        if is_comb:
            if ends and tail_end == idx:
                ends[-1] = idx + 1
                tail_end = idx + 1
            continue
        if folded_sub:
            end_pos = idx + 1
            for sub in folded_sub:
                out_chars.append(sub)
                starts.append(idx)
                ends.append(end_pos)
            tail_end = end_pos
        elif ends and tail_end == idx:
            tail_end = idx + 1

    return ProjectedText(raw=raw, norm="".join(out_chars),
                         orig_starts=tuple(starts), orig_ends=tuple(ends))


def fold_text(text: object, *, max_bytes: int = MAX_TEXT_BYTES) -> str:
    """Return the normalized folded string from `project_text`."""
    return project_text(text, max_bytes=max_bytes).norm


def has_percent_encoding(text: object) -> bool:
    """Return True iff `text` contains a `%[0-9A-Fa-f]{2}` escape sequence."""
    raw = _validate_exact_str(text, label="text")
    return "%" in raw and _PERCENT_HEX_RE.search(raw) is not None


def unquote_bounded(text: object, *, max_rounds: int = MAX_UNQUOTE_ROUNDS) -> str:
    """Iteratively percent-decode up to `max_rounds`, stopping at fixed point."""
    raw = _validate_exact_str(text, label="text")
    rounds = _validate_positive_int(max_rounds, "max_rounds")
    cur = raw
    for _ in range(rounds):
        if "%" not in cur or _PERCENT_HEX_RE.search(cur) is None:
            break
        nxt = urllib.parse.unquote(cur, encoding="utf-8", errors="replace")
        if nxt == cur:
            break
        cur = nxt
    return cur


def _prep_folded(raw: object, label: str) -> tuple[bool, str]:
    raw_s = _validate_exact_str(raw, label=label)
    pct = has_percent_encoding(raw_s)
    obf = pct or _has_obfuscation(raw_s)
    decoded = unquote_bounded(raw_s, max_rounds=MAX_UNQUOTE_ROUNDS) if pct else raw_s
    return obf, fold_text(decoded).strip()


def _has_clean_phone_syntax(folded: str) -> bool:
    """Fail-closed syntax guard for `strict_keys`: balanced parens, clean edges, no `(0)`."""
    if not folded:
        return False
    if not (folded[0] in "+(" or "0" <= folded[0] <= "9"):
        return False
    if not (folded[-1] == ")" or "0" <= folded[-1] <= "9"):
        return False
    if _PAREN_ZERO_RE.search(folded) is not None or _REPEAT_SEP_RE.search(folded) is not None:
        return False
    depth = 0
    paren_digits = 0
    paren_groups = 0
    for ch in folded:
        if ch == "(":
            if depth != 0:
                return False
            paren_groups += 1
            if paren_groups > 1:
                return False
            depth = 1
            paren_digits = 0
        elif ch == ")":
            if depth != 1 or paren_digits == 0:
                return False
            depth = 0
        elif depth == 1 and "0" <= ch <= "9":
            paren_digits += 1
    return depth == 0


def _strip_explicit_trunk(folded: str, pattern: re.Pattern[str]) -> str | None:
    m = pattern.fullmatch(folded)
    if m is None:
        return None
    rest = "".join(c for c in m.group(2) if "0" <= c <= "9")
    if not rest or rest.startswith("0"):
        return None
    e164 = m.group(1) + rest
    return e164 if 7 <= len(e164) <= 15 else None


def _add_nanp_loose_equivalents(loose: set[tuple[str, str]]) -> None:
    for kind, val in tuple(loose):
        if kind == "phone_nat" and len(val) == 10 and "2" <= val[0] <= "9":
            loose.update((("phone_nat", "1" + val), ("phone_e164", "1" + val)))
        elif (kind in ("phone_nat", "phone_e164")
              and len(val) == 11 and val[0] == "1" and "2" <= val[1] <= "9"):
            loose.update((("phone_nat", val[1:]), ("phone_nat", val), ("phone_e164", val)))


def parse_phone_keys(raw: object) -> _KeyPair:
    """Parse asymmetric `(strict_keys, loose_keys)` for a phone string (<=18 raw digits)."""
    obf, folded = _prep_folded(raw, "phone")
    if not folded or len(folded) > 128 or _PHONE_CHARS_RE.fullmatch(folded) is None:
        return _EMPTY_KEYS
    digits = "".join(c for c in folded if "0" <= c <= "9")
    if not (7 <= len(digits) <= 18):
        return _EMPTY_KEYS

    strict_ok = (not obf) and _has_clean_phone_syntax(folded)
    strict: set[tuple[str, str]] = set()
    loose: set[tuple[str, str]] = set()
    if folded.startswith("+"):
        if 7 <= len(digits) <= 15 and not digits.startswith("0"):
            loose.add(("phone_e164", digits))
            if strict_ok:
                strict.add(("phone_e164", digits))
        if (trunk := _strip_explicit_trunk(folded, _PLUS_TRUNK_RE)) is not None:
            loose.add(("phone_e164", trunk))
            strict.clear()
    elif folded.startswith("00"):
        idd = digits[2:]
        if not idd or idd.startswith("0"):
            return _EMPTY_KEYS
        if 7 <= len(idd) <= 15:
            loose.add(("phone_e164", idd))
            if strict_ok:
                strict.add(("phone_e164", idd))
        if (trunk := _strip_explicit_trunk(folded, _IDD_TRUNK_RE)) is not None:
            loose.add(("phone_e164", trunk))
            strict.clear()
    elif 7 <= len(digits) <= 15:
        loose.add(("phone_nat", digits))
        if strict_ok:
            strict.add(("phone_nat", digits))

    _add_nanp_loose_equivalents(loose)
    return (frozenset(strict), frozenset(loose))


def _fold_idn_text(text: str) -> tuple[bool, str]:
    """Fold confusables/invisibles while normalizing NFC/NFD identically for IDN."""
    obf = False
    pre_chars: list[str] = []
    for ch in text:
        code = ord(ch)
        if code < 0x80:
            if 0x20 <= code <= 0x7E or code in (9, 10, 13):
                pre_chars.append(ch)
            else:
                obf = True
            continue
        cat = unicodedata.category(ch)
        if _is_invisible_codepoint(ch, cat) or _is_spacing_diacritic(ch, cat):
            obf = True
            continue
        pre_chars.append(ch)

    stripped = "".join(pre_chars)
    nfc = unicodedata.normalize("NFC", stripped)
    if nfc != stripped:
        obf = True

    out: list[str] = []
    for ch in nfc:
        code = ord(ch)
        if code < 0x80:
            out.append(chr(code + 32) if 0x41 <= code <= 0x5A else ch)
            continue
        cat = unicodedata.category(ch)
        pre = _PRE_CONFUSABLE.get(ch)
        if pre is not None:
            out.append(pre)
            obf = True
            continue
        if cat in _COMBINING_CATEGORIES:
            out.append(ch)
            obf = True
            continue
        if cat == "Zs":
            out.append(" ")
            obf = True
            continue
        if cat == "Nd":
            try:
                out.append(str(unicodedata.digit(ch)))
                obf = True
                continue
            except ValueError:
                pass
        post = _POST_CONFUSABLE.get(ch)
        if post is not None:
            out.append(post)
            obf = True
            continue
        nfkc = unicodedata.normalize("NFKC", ch)
        if nfkc != ch:
            out.append(_project_non_ascii_char(ch)[0])
            obf = True
            continue
        cf = ch.casefold()
        post_cf = _POST_CONFUSABLE.get(cf)
        if post_cf is not None:
            out.append(post_cf)
            obf = True
        elif len(cf) != 1 or ord(cf) < 0x80:
            out.append(_project_non_ascii_char(ch)[0])
            obf = True
        else:
            out.append(cf)
    composed = unicodedata.normalize("NFC", "".join(out))
    cleaned = "".join(c for c in composed if unicodedata.category(c) not in _COMBINING_CATEGORIES)
    return obf, cleaned


def _canonicalize_domain(domain: str) -> str | None:
    dom = domain.strip().rstrip(".")
    if not dom or len(dom) > 253 or "." not in dom:
        return None
    canon_labels: list[str] = []
    for label in dom.split("."):
        if not label or len(label) > 63 or label.startswith("-") or label.endswith("-"):
            return None
        try:
            lbl = label.lower() if label.isascii() else label.encode("idna").decode("ascii").lower()
        except UnicodeError:
            lbl = label.lower()
        if not _DNS_LABEL_RE.fullmatch(lbl):
            return None
        canon_labels.append(lbl)
    if len(canon_labels) < 2 or not _TLD_RE.fullmatch(canon_labels[-1]):
        return None
    joined = ".".join(canon_labels)
    return joined if len(joined) <= 253 else None


def _validate_local_part(local: str, *, allow_quoted_spaces: bool = False) -> str | None:
    if not local or len(local) > 64:
        return None
    if allow_quoted_spaces:
        return None if any(ord(c) < 0x20 or ord(c) == 0x7F for c in local) else local
    if local.startswith(".") or local.endswith(".") or ".." in local:
        return None
    return local if _PLAIN_LOCAL_RE.fullmatch(local) is not None else None


def extract_email_keys(raw: object) -> _KeyPair:
    """Extract canonical `("email", "local@domain")` strict and loose keys."""
    raw_s = _validate_exact_str(raw, label="email")
    pct = has_percent_encoding(raw_s)
    decoded = unquote_bounded(raw_s, max_rounds=MAX_UNQUOTE_ROUNDS) if pct else raw_s
    idn_obf, idn_folded = _fold_idn_text(decoded)
    idn_folded = idn_folded.strip()
    if not idn_folded or len(idn_folded) > 512:
        return _EMPTY_KEYS

    if (len(idn_folded) >= 5 and idn_folded.startswith("<") and idn_folded.endswith(">")
            and "@" in idn_folded and "<" not in idn_folded[1:-1]
            and ">" not in idn_folded[1:-1]):
        inner = idn_folded[1:-1]
        if inner != inner.strip():
            idn_obf = True
        idn_folded = inner.strip()

    qm = _QUOTED_EMAIL_RE.fullmatch(idn_folded)
    if qm is not None:
        has_escape = "\\" in qm.group(1)
        raw_local, dom_part = _UNESCAPE_RE.sub(r"\1", qm.group(1)), qm.group(2)
        local_obf = has_escape or _has_obfuscation(raw_local) or dom_part.endswith(".")
        folded_local = fold_text(raw_local)
        dom = _canonicalize_domain(dom_part)
        local = (_validate_local_part(folded_local)
                 or _validate_local_part(folded_local, allow_quoted_spaces=True))
        if dom is not None and local is not None:
            key = frozenset({("email", f"{local}@{dom}")})
            return (frozenset() if (pct or idn_obf or local_obf) else key, key)
        return _EMPTY_KEYS

    if "@" in idn_folded and not any(ch.isspace() for ch in idn_folded):
        parts = idn_folded.split("@")
        if len(parts) == 2:
            local_obf = _has_obfuscation(parts[0]) or parts[1].endswith(".")
            local = _validate_local_part(fold_text(parts[0]))
            dom = _canonicalize_domain(parts[1])
            if local is not None and dom is not None:
                key = frozenset({("email", f"{local}@{dom}")})
                return (frozenset() if (pct or idn_obf or local_obf) else key, key)
        return _EMPTY_KEYS

    # Obfuscated loose-only fallback (quotes, angle brackets, bracket/word/spaced at & dot).
    cand = _BRACKET_DOT_RE.sub(" . ", _BRACKET_AT_RE.sub(" @ ", idn_folded)).strip()
    if (len(cand) >= 5 and cand.startswith("<") and cand.endswith(">")
            and "<" not in cand[1:-1] and ">" not in cand[1:-1]):
        cand = cand[1:-1].strip()
    cand = _WRAPPER_SQUOTE_RE.sub(" ", cand.replace('"', " "))
    cand = _DECORATIVE_TOKEN_RE.sub(r" \1 ", cand)
    if "@" not in cand:
        cand = _WORD_AT_RE.sub("@", cand)
    cand = _SPACE_DOT_RE.sub(".", _SPACE_AT_RE.sub("@", _WORD_DOT_RE.sub(".", cand))).strip()
    if "@" not in cand or any(ch.isspace() for ch in cand):
        return _EMPTY_KEYS
    parts = cand.split("@")
    if len(parts) != 2:
        return _EMPTY_KEYS
    local, dom = _validate_local_part(fold_text(parts[0])), _canonicalize_domain(parts[1])
    if local is None or dom is None:
        return _EMPTY_KEYS
    return (frozenset(), frozenset({("email", f"{local}@{dom}")}))


def _safe_urlsplit(url: str) -> urllib.parse.SplitResult | None:
    try:
        return urllib.parse.urlsplit(url)
    except ValueError:
        return None


def _has_authority_obfuscation(parsed: urllib.parse.SplitResult) -> bool:
    """Return True if URI authority carries userinfo, invalid/out-of-range port, or empty port."""
    if parsed.username is not None or parsed.password is not None or "@" in parsed.netloc:
        return True
    try:
        _ = parsed.port
    except ValueError:
        return True
    hostport = parsed.netloc.rsplit("@", 1)[-1]
    if ":" in hostport and not hostport.endswith("]") and hostport.rsplit(":", 1)[-1] == "":
        return True
    return False


def _normalize_uri_delimiters(text: str) -> str:
    out: list[str] = []
    for ch in text:
        code = ord(ch)
        if code < 0x80:
            if 0x20 <= code <= 0x7E or code in (9, 10, 13):
                out.append(ch)
            continue
        cat = unicodedata.category(ch)
        if _is_invisible_codepoint(ch, cat) or _is_spacing_diacritic(ch, cat):
            continue
        out.append(_URI_DELIM_CONFUSABLE.get(ch, ch))
    return "".join(out)


def _parse_query_params(query: str) -> list[tuple[str, str]]:
    """Split a URI query string without converting `+` to space."""
    params: list[tuple[str, str]] = []
    for pair in query.split("&"):
        if not pair:
            continue
        k, v = pair.split("=", 1) if "=" in pair else (pair, "")
        params.append((fold_text(unquote_bounded(k)).strip(), unquote_bounded(v)))
    return params


def _valid_handle_body(token: str) -> str | None:
    body = token.strip().removeprefix("@").strip()
    if (not body or ".." in body or body.endswith(".")
            or _HANDLE_BODY_RE.fullmatch(body) is None
            or not any("a" <= c <= "z" or "0" <= c <= "9" for c in body)):
        return None
    return body


def _add_phone_uri(strict: set[tuple[str, str]], loose: set[tuple[str, str]],
                   target: str, e164_prefix: str, *, nat_prefix: str | None = None,
                   assume_e164: bool = False, obf: bool = False) -> None:
    decoded = unquote_bounded(target, max_rounds=MAX_UNQUOTE_ROUNDS)
    p_s, p_l = parse_phone_keys(decoded)
    merged_l = set(p_l)
    if assume_e164:
        stripped = fold_text(decoded).strip()
        if stripped and not stripped.startswith("+") and not stripped.startswith("0"):
            merged_l |= parse_phone_keys("+" + stripped)[1]
    if not merged_l:
        return

    loose |= merged_l
    pfx = nat_prefix if nat_prefix is not None else e164_prefix
    e164_vals = sorted(v for k, v in merged_l if k == "phone_e164")
    if e164_vals:
        loose.update(("uri", f"{e164_prefix}{v}") for v in e164_vals)
    elif (nat_vals := sorted(v for k, v in merged_l if k == "phone_nat")):
        loose.add(("uri", f"{pfx}{nat_vals[0]}"))

    if not obf and p_s:
        strict |= p_s
        if (s_e164 := sorted(v for k, v in p_s if k == "phone_e164")):
            strict.add(("uri", f"{e164_prefix}{s_e164[0]}"))
        elif (s_nat := sorted(v for k, v in p_s if k == "phone_nat")):
            strict.add(("uri", f"{pfx}{s_nat[0]}"))


def _add_handle_uri(strict: set[tuple[str, str]], loose: set[tuple[str, str]],
                    raw_handle: str, uri_prefix: str, *, obf: bool = False,
                    uri_override: str | None = None) -> None:
    folded = fold_text(raw_handle).strip()
    multi_at = folded.startswith("@@")
    candidate = folded.lstrip("@") if multi_at else folded
    handle = _valid_handle_body(candidate)
    if handle is None:
        return
    keys = {("uri", uri_override or f"{uri_prefix}{handle}"), ("handle", handle)}
    loose |= keys
    if not obf and not multi_at:
        strict |= keys


def _add_signal_fragment(strict: set[tuple[str, str]], loose: set[tuple[str, str]],
                         frag: str, *, obf: bool) -> bool:
    folded_frag = fold_text(frag).strip()
    if folded_frag.startswith("p/"):
        raw_exact = frag.startswith("p/")
        target = frag[2:] if raw_exact else folded_frag[2:]
        _add_phone_uri(strict, loose, target, "https://signal.me/#p/+",
                       assume_e164=True, obf=(obf or not raw_exact))
        return True
    if folded_frag.startswith("u/"):
        raw_exact = frag.startswith("u/")
        target = frag[2:] if raw_exact else folded_frag[2:]
        _add_handle_uri(strict, loose, target, "https://signal.me/#u/",
                        obf=(obf or not raw_exact))
        return True
    return False


def _strip_uri_target(raw_rest: str, *, strip_semi: bool = False) -> str:
    target = raw_rest.split("?", 1)[0].split("#", 1)[0]
    if strip_semi:
        target = target.split(";", 1)[0]
    return target.removeprefix("//")


def _extract_tel_sms_recipients(
    strict: set[tuple[str, str]],
    loose: set[tuple[str, str]],
    scheme: str,
    norm_rest: str,
    *,
    obf: bool,
) -> None:
    body = norm_rest.split("?", 1)[0].split("#", 1)[0].removeprefix("//")
    recipients = (
        [p.strip() for p in body.split(",") if p.strip()]
        if scheme == "sms" else ([body.strip()] if body.strip() else [])
    )
    multi = len(recipients) > 1
    for rcpt in recipients:
        has_semi = ";" in rcpt
        num_part, param_str = rcpt.split(";", 1) if has_semi else (rcpt, "")
        rcpt_obf = obf or multi or has_semi
        _add_phone_uri(strict, loose, num_part, f"{scheme}:+",
                       nat_prefix=f"{scheme}:", obf=rcpt_obf)
        if param_str:
            for item in param_str.split(";"):
                if "=" not in item:
                    continue
                pk, pv = item.split("=", 1)
                if fold_text(unquote_bounded(pk)).strip() == "phone-context":
                    ctx = fold_text(unquote_bounded(pv)).strip()
                    if ctx.startswith("+") and not fold_text(num_part).strip().startswith("+"):
                        _add_phone_uri(strict, loose, f"{ctx} {num_part}", f"{scheme}:+",
                                       nat_prefix=f"{scheme}:", obf=True)


def _extract_uri_keys_once(stripped: str, *, obf: bool) -> _KeyPair:
    proj = project_text(stripped)
    if (sm := _SCHEME_RE.fullmatch(proj.norm)) is None:
        return _EMPTY_KEYS
    scheme = sm.group(1)
    raw_rest = stripped[proj.orig_ends[len(scheme)]:]
    norm_rest = _normalize_uri_delimiters(raw_rest)

    strict: set[tuple[str, str]] = set()
    loose: set[tuple[str, str]] = set()

    if scheme == "mailto":
        path_target = unquote_bounded(_strip_uri_target(norm_rest))
        path_rcpts = [p.strip() for p in path_target.split(",") if p.strip()]
        query_rcpts: list[str] = []
        if (parsed := _safe_urlsplit(f"mailto:{norm_rest}")) is not None and parsed.query:
            for k, v in _parse_query_params(parsed.query):
                if k in ("to", "cc", "bcc"):
                    query_rcpts.extend(p.strip() for p in v.split(",") if p.strip())
        for addr in path_rcpts:
            e_s, e_l = extract_email_keys(addr)
            for _, email in e_l:
                loose.update((("email", email), ("uri", f"mailto:{email}")))
            if not obf and len(path_rcpts) == 1 and not query_rcpts:
                for _, email in e_s:
                    strict.update((("email", email), ("uri", f"mailto:{email}")))
        for addr in query_rcpts:
            _, e_l = extract_email_keys(addr)
            for _, email in e_l:
                loose.update((("email", email), ("uri", f"mailto:{email}")))
    elif scheme in ("tel", "sms"):
        _extract_tel_sms_recipients(strict, loose, scheme, norm_rest, obf=obf)
    elif scheme == "skype":
        decoded = fold_text(unquote_bounded(_strip_uri_target(norm_rest))).strip()
        if decoded.startswith("+"):
            _add_phone_uri(strict, loose, decoded, "skype:+", obf=obf)
        elif _SKYPE_LIVE_CID_RE.fullmatch(decoded) is not None:
            keys = {("uri", f"skype:{decoded}"), ("handle", decoded)}
            loose |= keys
            if not obf:
                strict |= keys
        else:
            is_live = decoded.startswith("live:")
            _add_handle_uri(strict, loose, decoded.removeprefix("live:"), "skype:",
                            obf=obf, uri_override=f"skype:{decoded}" if is_live else None)
    elif scheme == "tg":
        if (parsed := _safe_urlsplit(f"tg:{norm_rest}")) is not None:
            id_params = [
                (k, v) for k, v in _parse_query_params(parsed.query)
                if k in ("domain", "phone", "id", "user_id")
            ]
            tg_obf = obf or _has_authority_obfuscation(parsed) or len(id_params) > 1
            for k, v in id_params:
                if k == "domain":
                    _add_handle_uri(strict, loose, v, "https://t.me/", obf=tg_obf)
                elif k == "phone":
                    _add_phone_uri(strict, loose, v, "https://t.me/+", assume_e164=True, obf=tg_obf)
                elif k in ("id", "user_id"):
                    uid = fold_text(v).strip()
                    if uid and all("0" <= c <= "9" for c in uid):
                        loose.add(("uri", f"tg:id:{uid}"))
                        if not tg_obf and all("0" <= c <= "9" for c in v.strip()):
                            strict.add(("uri", f"tg:id:{uid}"))
    elif scheme == "viber":
        if (parsed := _safe_urlsplit(f"viber:{norm_rest}")) is not None:
            id_params = [
                (k, v) for k, v in _parse_query_params(parsed.query)
                if k in ("number", "chaturi")
            ]
            viber_obf = obf or _has_authority_obfuscation(parsed) or len(id_params) > 1
            for k, v in id_params:
                if k == "number":
                    _add_phone_uri(strict, loose, v, "viber:+", assume_e164=True, obf=viber_obf)
                elif k == "chaturi":
                    _add_handle_uri(strict, loose, v, "viber:", obf=viber_obf)
    elif scheme == "signal":
        if (parsed := _safe_urlsplit(f"signal:{norm_rest}")) is not None:
            sig_obf = obf or _has_authority_obfuscation(parsed)
            frag = unquote_bounded(parsed.fragment)
            if not _add_signal_fragment(strict, loose, frag, obf=sig_obf):
                _add_phone_uri(strict, loose, _strip_uri_target(norm_rest),
                               "signal:+", assume_e164=True, obf=sig_obf)
    elif scheme == "whatsapp":
        if (parsed := _safe_urlsplit(f"whatsapp:{norm_rest}")) is not None:
            params = _parse_query_params(parsed.query)
            targets = [v for k, v in params if k == "phone"] or [_strip_uri_target(norm_rest)]
            wa_obf = obf or _has_authority_obfuscation(parsed) or len(targets) > 1
            for target in targets:
                _add_phone_uri(strict, loose, target, "https://wa.me/",
                               assume_e164=True, obf=wa_obf)
    elif scheme in ("http", "https"):
        if (parsed := _safe_urlsplit(f"{scheme}:{norm_rest}")) is not None:
            raw_host = (parsed.hostname or "").strip()
            host_obf = obf or _has_authority_obfuscation(parsed) or raw_host.endswith(".")
            host = fold_text(unquote_bounded(raw_host)).strip().rstrip(".")
            host = host.removeprefix("www.")
            segs = [seg for seg in parsed.path.split("/") if seg]
            if host in ("t.me", "telegram.me") and segs:
                seg0 = fold_text(unquote_bounded(segs[0])).strip()
                seg = segs[1] if (seg0 == "s" and len(segs) >= 2) else segs[0]
                decoded_seg = fold_text(unquote_bounded(seg)).strip()
                if decoded_seg.startswith("+"):
                    _add_phone_uri(strict, loose, decoded_seg, "https://t.me/+", obf=host_obf)
                elif decoded_seg not in _TG_RESERVED:
                    _add_handle_uri(strict, loose, decoded_seg, "https://t.me/", obf=host_obf)
            elif host == "wa.me" and segs:
                _add_phone_uri(strict, loose, segs[0], "https://wa.me/",
                               assume_e164=True, obf=host_obf)
            elif host == "api.whatsapp.com":
                phones = [v for k, v in _parse_query_params(parsed.query) if k == "phone"]
                wa_obf = host_obf or len(phones) > 1
                for v in phones:
                    _add_phone_uri(strict, loose, v, "https://wa.me/",
                                   assume_e164=True, obf=wa_obf)
            elif host == "signal.me":
                frag = unquote_bounded(parsed.fragment)
                if not frag and parsed.path and "#" in (dec_path := unquote_bounded(parsed.path)):
                    frag = dec_path.split("#", 1)[1]
                _add_signal_fragment(strict, loose, frag, obf=host_obf)

    if obf:
        strict.clear()
    return (frozenset(strict), frozenset(loose))


def extract_uri_keys(raw: object) -> _KeyPair:
    """Extract canonical URI keys plus underlying email/phone/handle keys."""
    raw_s = _validate_exact_str(raw, label="uri")
    pct = has_percent_encoding(raw_s)
    stripped = raw_s.strip()
    if not stripped:
        return _EMPTY_KEYS
    obf = pct or _has_obfuscation(raw_s) or any(c.isspace() for c in stripped)

    strict, loose = _extract_uri_keys_once(stripped, obf=obf)
    if pct:
        strict = frozenset()
        unquoted = unquote_bounded(stripped, max_rounds=MAX_UNQUOTE_ROUNDS).strip()
        if unquoted and unquoted != stripped:
            _, unq_loose = _extract_uri_keys_once(unquoted, obf=True)
            loose |= unq_loose
    return (strict, loose)


def extract_uuid_keys(raw: object) -> _KeyPair:
    """Extract canonical lowercase hyphenated `("uuid", ...)` keys.

    Enforces strict RFC-4122 structural shape: optional single `reporter-of:`
    prefix, then exact 8-4-4-4-12, exact 32-hex, single balanced `{...}`, or
    single leading `urn:uuid:`. Rejects nested `reporter-of:reporter-of:`,
    mid-string `urn:`/`uuid:`, unbalanced braces, and 8-segment non-UUIDs.
    """
    obf, s = _prep_folded(raw, "uuid")
    if not s or len(s) > 72:
        return _EMPTY_KEYS
    if s.startswith("reporter-of:"):
        s = s[12:].strip()
        if not s or s.startswith("reporter-of:"):
            return _EMPTY_KEYS
    if s.startswith("urn:uuid:"):
        s = s[9:]
    elif s.startswith("{") and s.endswith("}"):
        s = s[1:-1]
    if _UUID_HYPHEN_RE.fullmatch(s) is not None:
        canon = s
    elif _UUID_COMPACT_RE.fullmatch(s) is not None:
        canon = f"{s[0:8]}-{s[8:12]}-{s[12:16]}-{s[16:20]}-{s[20:32]}"
    else:
        return _EMPTY_KEYS
    keys = frozenset({("uuid", canon)})
    return (frozenset() if obf else keys, keys)


def extract_handle_keys(raw: object) -> _KeyPair:
    """Extract canonical casefolded `("handle", ...)` keys from `@handle`."""
    obf, s = _prep_folded(raw, "handle")
    if not s.startswith("@") or len(s) > 65 or "@" in s[1:]:
        return _EMPTY_KEYS
    body = _valid_handle_body(s[1:])
    if body is None:
        return _EMPTY_KEYS
    keys = frozenset({("handle", body)})
    return (frozenset() if obf else keys, keys)


def extract_identity_keys(raw: object) -> _KeyPair:
    """Extract combined `(strict_keys, loose_keys)` across all identity kinds."""
    raw_s = _validate_exact_str(raw, label="identity")
    strict: set[tuple[str, str]] = set()
    loose: set[tuple[str, str]] = set()
    for extractor in (extract_uri_keys, extract_email_keys, extract_uuid_keys,
                      extract_handle_keys, parse_phone_keys):
        e_s, e_l = extractor(raw_s)
        strict |= e_s
        loose |= e_l
    return (frozenset(strict), frozenset(loose))


def _validate_identity_iterable(items: object, label: str) -> list[str]:
    if isinstance(items, (str, bytes, bytearray, memoryview)):
        raise TypeError(f"{label} must be an iterable of exact str, not bare str/bytes")
    if not isinstance(items, Iterable):
        raise TypeError(f"{label} must be an iterable of exact str")
    out: list[str] = []
    for item in items:
        if type(item) is not str:
            raise TypeError(f"{label} entry must be exact str")
        out.append(_validate_exact_str(item, label=label))
    return out


@dataclass(frozen=True, slots=True)
class IdentityKeySet:
    """Asymmetric allowlist (`own_strict`) vs implicated (`implicated_loose`) keys."""

    own_strict: frozenset[tuple[str, str]]
    implicated_loose: frozenset[tuple[str, str]]

    def __post_init__(self) -> None:
        if type(self.own_strict) is not frozenset or type(self.implicated_loose) is not frozenset:
            raise TypeError("IdentityKeySet fields must be exact frozenset")

    @classmethod
    def from_identities(cls, own_identities: Iterable[str] = (),
                        implicated_identities: Iterable[str] = ()) -> IdentityKeySet:
        """Build an `IdentityKeySet` from exact-`str` identity iterables."""
        own_strict: set[tuple[str, str]] = set()
        for item in _validate_identity_iterable(own_identities, "own_identities"):
            own_strict |= extract_identity_keys(item)[0]
        implicated_loose: set[tuple[str, str]] = set()
        for item in _validate_identity_iterable(implicated_identities, "implicated_identities"):
            item_s, item_l = extract_identity_keys(item)
            implicated_loose |= item_s | item_l
        return cls(own_strict=frozenset(own_strict),
                   implicated_loose=frozenset(implicated_loose))

    def is_allowed_own(self, cand_strict: frozenset[tuple[str, str]],
                       cand_loose: frozenset[tuple[str, str]], *,
                       allowable: bool = True) -> bool:
        """Return True iff candidate is allowable, not implicated, and strictly own."""
        if type(allowable) is not bool:
            raise TypeError("allowable must be exact bool")
        if type(cand_strict) is not frozenset or type(cand_loose) is not frozenset:
            raise TypeError("candidate key sets must be exact frozenset")
        if not allowable:
            return False
        if (cand_loose & self.implicated_loose) or (cand_strict & self.implicated_loose):
            return False
        return bool(cand_strict & self.own_strict)
