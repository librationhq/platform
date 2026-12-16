"""Linear text projection, closed marker policy, bounded percent-decoding,
identity key container, and asymmetric identity key extractors (PR-504b-1a + 1b).

Zero imports from `subject_access_core`, zero third-party packages,
zero database access, zero walled paths. Provides:
  1. Closed redaction marker validation (`validate_redaction_marker`).
  2. Single-pass linear O(N) visual-homoglyph text projection with monotonic
     source-span mapping and idempotent Unicode folding (`ProjectedText`,
     `project_text`, `fold_text`).
  3. Bounded RFC 3986 `%XX` percent-encoding detection and decoding
     (`has_percent_encoding`, `unquote_bounded`).
  4. Frozen `IdentityKeySet` container enforcing `strict_keys <= loose_keys`
     with exact-type `(kind, value)` validation.
  5. Asymmetric strict-vs-loose phone, email, URI, UUID, handle, and combined
     identity key extractors (`parse_phone_keys`, `extract_email_keys`,
     `extract_uri_keys`, `extract_uuid_keys`, `extract_handle_keys`,
     `extract_identity_keys`) with unified per-round percent/confusable
     normalization, confusable `#` preservation, confusable-free IDNA2008
     domain algebra, and strict canonical URI/email grammar.
"""
from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from functools import lru_cache
import re
import unicodedata
import urllib.parse

from packages.spine.reasons import has_visible_character

__all__ = [
    "DEFAULT_REDACTION_MARKER",
    "MAX_TEXT_BYTES",
    "MAX_UNQUOTE_ROUNDS",
    "IdentityKeySet",
    "ProjectedText",
    "extract_email_keys",
    "extract_handle_keys",
    "extract_identity_keys",
    "extract_uri_keys",
    "extract_uuid_keys",
    "fold_text",
    "has_percent_encoding",
    "parse_phone_keys",
    "project_text",
    "unquote_bounded",
    "validate_redaction_marker",
]

DEFAULT_REDACTION_MARKER = "[REDACTED]"
MAX_TEXT_BYTES = 1_048_576
MAX_UNQUOTE_ROUNDS = 4

_KeyPair = tuple[frozenset[tuple[str, str]], frozenset[tuple[str, str]]]
_EMPTY_KEYS: _KeyPair = (frozenset(), frozenset())

_MARKER_RE = re.compile(r"\A\[[A-Z][A-Z0-9_-]{0,31}\]\Z", re.ASCII)
_KEY_KIND_RE = re.compile(r"\A[a-z][a-z0-9_]{0,31}\Z", re.ASCII)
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
_SPACE_SEP_CATEGORIES: frozenset[str] = frozenset({"Zs", "Zl", "Zp"})


def _is_default_ignorable_reserved(cp: int) -> bool:
    """Match reserved Default_Ignorable_Code_Point ranges in subject_access_core & pii."""
    return (
        cp == 0x2065
        or 0xFFF0 <= cp <= 0xFFF8
        or cp == 0xE0000
        or 0xE0002 <= cp <= 0xE001F
        or 0xE0080 <= cp <= 0xE00FF
        or 0xE01F0 <= cp <= 0xE0FFF
    )


def _is_invisible_codepoint(ch: str, cat: str) -> bool:
    cp = ord(ch)
    return (
        cat in _INVISIBLE_CATEGORIES
        or ch in _EXTRA_INVISIBLE_CHARS
        or _is_default_ignorable_reserved(cp)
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


# Pre-NFKD/casefold visual homoglyphs used ONLY by `project_text` / `fold_text`
# (text-scanning visual folding, never IDNA U-label canonicalization).
# Contains strictly code points whose NFKD or casefold would lose the visual
# homoglyph mapping:
#   - Uppercase Cyrillic/Greek letters whose lowercase is not a Latin lookalike
#     (or maps differently, e.g. Greek `Ν`->`n` vs `ν`->`v`, `Υ`->`y` vs `υ`->`u`).
#   - Greek final/lunate sigmas (`ς`, `ϲ`, `Ϲ` -> `c`) whose NFKD/casefold is `σ`.
#   - Combining Greek ypogegrammeni (`\u0345` -> `i`, Unicode §3.13 D145/D146).
#   - Double prime (`\u2033` -> `"`) whose NFKD splits into two single primes.
_PRE_CONFUSABLE: dict[str, str] = _char_map((
    ("\u0412\u041d\u041a\u041c\u0422\u04ae", "bhkmty"),
    ("\u0392\u0396\u0397\u039c\u039d\u03a5", "bzhmny"),
    ("\u03c2\u03f2\u03f9", "c"),
    ("\u0345", "i"),
    ("\u2033", '"'),
))

# Post-NFKD/casefold visual homoglyphs (case-invariant Cyrillic/Greek/Latin
# lowercase lookalikes and punctuation). Disjoint from `_PRE_CONFUSABLE`.
_POST_CONFUSABLE: dict[str, str] = _char_map((
    ("\u0430\u0441\u0435\u04bb\u0456\u0458\u04cf\u043e\u0440\u0455\u0445\u0443\u0501\u051b\u051d\u0475\u04af",
     "acehijlopsxydqwvy"),
    ("\u03b1\u03b5\u03b9\u03ba\u03bd\u03bf\u03c1\u03c4\u03c5\u03c7\u03f3\u0131\u0261",
     "aeikvoptuxjig"),
    (
        "\u1d00\u0299\u1d04\u1d05\u1d07\ua730\u0262\u029c\u026a\u1d0a\u1d0b\u029f\u1d0d"
        "\u0274\u1d0f\u1d18\ua7af\u0280\ua731\u1d1b\u1d1c\u1d20\u1d21\u028f\u1d22\u0251\u0237",
        "abcdefghijklmnopqrstuvwyzaj",
    ),
    ("\u01c0\u01c3", "l!"),
    (
        "\ua4ee\ua4d0\ua4da\ua4d3\ua4f0\ua4dd\ua4d6\ua4e7\ua4f2\ua4d9\ua4d7\ua4e1\ua4df"
        "\ua4e0\ua4f3\ua4d1\ua4e3\ua4e2\ua4d4\ua4f4\ua4e6\ua4ea\ua4eb\ua4ec\ua4dc",
        "abcdefghijklmnoprstuvwxyz",
    ),
    ("\u0570\u0578\u0585\u057d\u0581", "hnoug"),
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
_ALL_CONFUSABLE: frozenset[str] = frozenset(_PRE_CONFUSABLE) | frozenset(_POST_CONFUSABLE)


def _validate_bounded_positive_int(value: object, ceiling: int, label: str) -> int:
    if type(value) is not int or value <= 0 or value > ceiling:
        raise ValueError(f"{label} must be an exact int in 1..{ceiling}")
    return value


def _validate_exact_str(
    text: object,
    *,
    max_bytes: int = MAX_TEXT_BYTES,
    label: str = "text",
) -> str:
    limit = _validate_bounded_positive_int(max_bytes, MAX_TEXT_BYTES, "max_bytes")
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
    if not (3 <= len(marker) <= 34) or not marker.isascii() or _MARKER_RE.fullmatch(marker) is None:
        raise ValueError(
            "redaction marker must be an ASCII bracketed uppercase tag of 1..32 chars"
        )
    return marker


@dataclass(frozen=True, slots=True)
class ProjectedText:
    """Normalized projection of `text` with monotonic source-span mapping.

    For every index `i` in `range(len(folded))`:
    - `0 <= raw_indices[i] < raw_ends[i] <= len(text)`
    - `raw_indices` and `raw_ends` are both monotonically non-decreasing.
    - `raw_slice(start, end)` reconstructs the exact source slice in `text`
      covering `folded[start:end]`, including any absorbed combining marks.
    """

    text: str
    folded: str
    raw_indices: tuple[int, ...]
    raw_ends: tuple[int, ...]

    def __post_init__(self) -> None:
        _validate_exact_str(self.text, max_bytes=MAX_TEXT_BYTES, label="text")
        if type(self.folded) is not str:
            raise ValueError("folded must be exact str")
        try:
            self.folded.encode("utf-8")
        except UnicodeEncodeError as exc:
            raise ValueError("folded contains lone UTF-16 surrogate") from exc
        if type(self.raw_indices) is not tuple or type(self.raw_ends) is not tuple:
            raise ValueError("raw_indices and raw_ends must be exact tuple")
        n = len(self.folded)
        if len(self.raw_indices) != n or len(self.raw_ends) != n:
            raise ValueError("raw_indices and raw_ends must match len(folded)")
        text_len = len(self.text)
        prev_start = -1
        prev_end = 0
        for start, end in zip(self.raw_indices, self.raw_ends, strict=True):
            if type(start) is not int or type(end) is not int:
                raise ValueError("ProjectedText indices must be exact int")
            if start < 0 or start >= end or end > text_len:
                raise ValueError("ProjectedText index span out of bounds")
            if prev_start >= 0:
                same_source = (start == prev_start and end == prev_end)
                if not same_source and start < prev_end:
                    raise ValueError(
                        "ProjectedText index spans must be monotonic and non-overlapping"
                    )
            prev_start = start
            prev_end = end

    def raw_span(self, start: int, end: int) -> tuple[int, int]:
        """Map a folded-text slice `[start, end)` to `(raw_start, raw_end)` in `text`."""
        if type(start) is not int or type(end) is not int:
            raise ValueError("span bounds must be exact int")
        n = len(self.folded)
        if start < 0 or start > end or end > n:
            raise ValueError("span bounds out of range")
        if start == end:
            if start < n:
                pos = self.raw_indices[start]
                return (pos, pos)
            if self.raw_ends:
                pos = self.raw_ends[-1]
                return (pos, pos)
            return (0, 0)
        return (self.raw_indices[start], self.raw_ends[end - 1])

    def raw_slice(self, start: int, end: int) -> str:
        """Return the exact substring of `text` corresponding to `folded[start:end]`."""
        raw_start, raw_end = self.raw_span(start, end)
        return self.text[raw_start:raw_end]


def _is_spacing_diacritic(ch: str, cat: str) -> bool:
    if cat != "Sk":
        return False
    nfkd = unicodedata.normalize("NFKD", ch)
    return (
        bool(nfkd)
        and any(unicodedata.category(c) in _COMBINING_CATEGORIES for c in nfkd)
        and all(c.isspace() or unicodedata.category(c) in _COMBINING_CATEGORIES for c in nfkd)
    )


@lru_cache(maxsize=4096)
def _project_non_ascii_char(ch: str) -> tuple[str, bool]:
    """Project one non-ASCII char to `(folded, is_combining)`."""
    cat = unicodedata.category(ch)
    if _is_invisible_codepoint(ch, cat):
        return ("", False)
    pre = _PRE_CONFUSABLE.get(ch)
    if pre is not None:
        return (pre, False)
    if cat in _COMBINING_CATEGORIES or _is_spacing_diacritic(ch, cat):
        return ("", True)
    if cat in _SPACE_SEP_CATEGORIES:
        return (" ", False)

    nfkd = unicodedata.normalize("NFKD", ch)
    pre_mapped = "".join(_PRE_CONFUSABLE.get(c, c) for c in nfkd)
    expanded = unicodedata.normalize("NFKD", pre_mapped.casefold()).casefold()
    out: list[str] = []
    for sub in expanded:
        sub_ord = ord(sub)
        if sub_ord < 0x80:
            if 0x20 <= sub_ord <= 0x7E or sub_ord in (9, 10, 13):
                out.append(sub)
            continue
        sub_cat = unicodedata.category(sub)
        if _is_invisible_codepoint(sub, sub_cat) or sub_cat in _COMBINING_CATEGORIES:
            continue
        post = _POST_CONFUSABLE.get(sub)
        if post is not None:
            out.append(post)
        elif sub_cat in _SPACE_SEP_CATEGORIES:
            out.append(" ")
        elif sub_cat == "Nd":
            try:
                out.append(str(unicodedata.digit(sub)))
            except ValueError:
                out.append(sub)
        else:
            out.append(sub)
    if not out and nfkd and all(unicodedata.category(c) in _COMBINING_CATEGORIES for c in nfkd):
        return ("", True)
    return ("".join(out), False)


def project_text(text: object, *, max_bytes: int = MAX_TEXT_BYTES) -> ProjectedText:
    """Project `text` in a single linear O(N) pass with monotonic source spans."""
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

        folded_sub, is_comb = _project_non_ascii_char(ch)
        if is_comb:
            if ends and tail_end == idx:
                last_start = starts[-1]
                new_end = idx + 1
                j = len(ends) - 1
                while j >= 0 and starts[j] == last_start:
                    ends[j] = new_end
                    j -= 1
                tail_end = new_end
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

    return ProjectedText(
        text=raw,
        folded="".join(out_chars),
        raw_indices=tuple(starts),
        raw_ends=tuple(ends),
    )


def fold_text(text: object, *, max_bytes: int = MAX_TEXT_BYTES) -> str:
    """Return the normalized idempotent folded string from `project_text`."""
    return project_text(text, max_bytes=max_bytes).folded


def has_percent_encoding(text: object, *, max_bytes: int = MAX_TEXT_BYTES) -> bool:
    """Return True iff `text` contains an RFC 3986 `%[0-9A-Fa-f]{2}` escape."""
    raw = _validate_exact_str(text, max_bytes=max_bytes, label="text")
    return "%" in raw and _PERCENT_HEX_RE.search(raw) is not None


def unquote_bounded(
    text: object,
    *,
    max_rounds: int = MAX_UNQUOTE_ROUNDS,
    max_bytes: int = MAX_TEXT_BYTES,
) -> str:
    """Iteratively percent-decode RFC 3986 `%XX` escapes up to `max_rounds`.

    Stops early at fixed point; decodes UTF-8 with `errors="replace"` so
    invalid byte sequences become U+FFFD without crashing or introducing lone
    surrogates. Does not translate `+` to space.
    """
    raw = _validate_exact_str(text, max_bytes=max_bytes, label="text")
    rounds = _validate_bounded_positive_int(max_rounds, MAX_UNQUOTE_ROUNDS, "max_rounds")
    cur = raw
    for _ in range(rounds):
        if "%" not in cur or _PERCENT_HEX_RE.search(cur) is None:
            break
        nxt = urllib.parse.unquote(cur, encoding="utf-8", errors="replace")
        if nxt == cur:
            break
        cur = nxt
    return cur


def _validate_key_entry(entry: object) -> tuple[str, str]:
    if type(entry) is not tuple or len(entry) != 2:
        raise ValueError("identity key entry must be an exact 2-tuple of str")
    kind, value = entry
    if (
        type(kind) is not str
        or not (1 <= len(kind) <= 32)
        or not kind.isascii()
        or _KEY_KIND_RE.fullmatch(kind) is None
    ):
        raise ValueError("identity key kind must be an ASCII lowercase identifier of 1..32 chars")
    val = _validate_exact_str(value, max_bytes=MAX_TEXT_BYTES, label="identity key value")
    if not val or val[0].isspace() or val[-1].isspace():
        raise ValueError("identity key value must be non-empty stripped text")
    for ch in val:
        code = ord(ch)
        if code < 0x20 or code == 0x7F:
            raise ValueError("identity key value must not contain control or invisible chars")
        if code >= 0x80:
            cat = unicodedata.category(ch)
            if cat in ("Zl", "Zp") or _is_invisible_codepoint(ch, cat):
                raise ValueError("identity key value must not contain control or invisible chars")
    return (kind, val)


def _validate_key_frozenset(keys: object, label: str) -> frozenset[tuple[str, str]]:
    if type(keys) is not frozenset:
        raise ValueError(f"{label} must be exact frozenset")
    for entry in keys:
        _validate_key_entry(entry)
    return keys


@dataclass(frozen=True, slots=True)
class IdentityKeySet:
    """Frozen identity key container enforcing `strict_keys <= loose_keys`."""

    strict_keys: frozenset[tuple[str, str]]
    loose_keys: frozenset[tuple[str, str]]

    def __post_init__(self) -> None:
        # Validate every element before evaluating `<=` so hostile `__eq__`
        # implementations on subclasses can never spoof subset membership.
        _validate_key_frozenset(self.strict_keys, "strict_keys")
        _validate_key_frozenset(self.loose_keys, "loose_keys")
        if not (self.strict_keys <= self.loose_keys):
            raise ValueError("IdentityKeySet requires strict_keys <= loose_keys")

    @classmethod
    def empty(cls) -> IdentityKeySet:
        """Return an empty `IdentityKeySet`."""
        if cls is IdentityKeySet:
            return _EMPTY_KEY_SET
        return cls(strict_keys=frozenset(), loose_keys=frozenset())

    @property
    def is_empty(self) -> bool:
        """Return True iff the key set carries no keys."""
        return not self.loose_keys

    @classmethod
    def from_key_pairs(cls, pairs: Iterable[_KeyPair]) -> IdentityKeySet:
        """Aggregate an iterable of `(strict_keys, loose_keys)` pairs."""
        if isinstance(pairs, (str, bytes, bytearray, memoryview, Mapping)):
            raise ValueError("pairs must be an iterable of (strict_keys, loose_keys) tuples")
        if not isinstance(pairs, Iterable):
            raise ValueError("pairs must be an iterable of (strict_keys, loose_keys) tuples")
        strict_acc: set[tuple[str, str]] = set()
        loose_acc: set[tuple[str, str]] = set()
        for pair in pairs:
            if type(pair) is not tuple or len(pair) != 2:
                raise ValueError("each key pair must be an exact 2-tuple of frozenset")
            strict_part = _validate_key_frozenset(pair[0], "strict_keys")
            loose_part = _validate_key_frozenset(pair[1], "loose_keys")
            if not (strict_part <= loose_part):
                raise ValueError("each key pair must satisfy strict_keys <= loose_keys")
            strict_acc |= strict_part
            loose_acc |= loose_part
        if not loose_acc and cls is IdentityKeySet:
            return _EMPTY_KEY_SET
        return cls(strict_keys=frozenset(strict_acc), loose_keys=frozenset(loose_acc))

    def matches_strict(self, other: IdentityKeySet) -> bool:
        """Return True iff `self` and `other` share at least one strict key."""
        if type(other) is not IdentityKeySet:
            raise ValueError("other must be exact IdentityKeySet")
        return bool(self.strict_keys & other.strict_keys)

    def matches_loose(self, other: IdentityKeySet) -> bool:
        """Return True iff `self` and `other` share at least one loose key."""
        if type(other) is not IdentityKeySet:
            raise ValueError("other must be exact IdentityKeySet")
        return bool(self.loose_keys & other.loose_keys)

    def union(self, other: IdentityKeySet) -> IdentityKeySet:
        """Return a new `IdentityKeySet` combining keys from `self` and `other`."""
        if type(other) is not IdentityKeySet:
            raise ValueError("other must be exact IdentityKeySet")
        if other.is_empty:
            return self
        if self.is_empty:
            return other
        return IdentityKeySet(
            strict_keys=self.strict_keys | other.strict_keys,
            loose_keys=self.loose_keys | other.loose_keys,
        )


_EMPTY_KEY_SET = IdentityKeySet(strict_keys=frozenset(), loose_keys=frozenset())


# ---------------------------------------------------------------------------
# PR-504b-1b: Unified per-round percent/confusable normalizer & extractors
# ---------------------------------------------------------------------------

_PERCENT_SIGN_CHARS: frozenset[str] = frozenset({"%", "\uff05", "\ufe6a", "\u066a", "\u2052"})
_HASH_CONFUSABLE: frozenset[str] = frozenset({"\uff03", "\ufe5f", "\u266f"})
_PCT_HASH_RE = re.compile(r"%23", re.IGNORECASE)

_DOT_CONFUSABLE: dict[str, str] = _char_map((
    ("\u3002\uff0e\uff61\u2024\ufe52\u00b7\u2219\u2022\u2027\u30fb\u22c5", "."),
))

# Structural URI delimiter confusables normalized before urlsplit (preserves %XX).
_URI_DELIM_CONFUSABLE: dict[str, str] = _char_map((
    ("\uff0f\u2044\u2215", "/"),
    ("\uff3c\ufe68", "\\"),
    ("\uff1f\ufe56", "?"),
    ("\uff03\ufe5f\u266f", "#"),
    ("\uff1a\ufe55\u2236\ua789", ":"),
    ("\uff1b\ufe54", ";"),
    ("\uff1d\ufe66", "="),
    ("\uff06\ufe60", "&"),
    ("\uff0c\ufe50", ","),
    ("\u3002\uff0e\uff61\u2024\ufe52\u00b7\u2219\u2022\u2027\u30fb\u22c5", "."),
))

# Structural email punctuation confusables (strictly NO letter homoglyphs).
_EMAIL_STRUCT_CONFUSABLE: dict[str, str] = _char_map((
    ("\uff20\ufe6b", "@"),
    ("\u3002\uff0e\uff61\u2024\ufe52\u00b7\u2219\u2022\u2027\u30fb\u22c5", "."),
    ("\u3010\u3014\u3016\u27e6\uff3b\ufe5d", "["),
    ("\u3011\u3015\u3017\u27e7\uff3d\ufe5e", "]"),
    ("\u2768\u276a\uff08\ufe59", "("),
    ("\u2769\u276b\uff09\ufe5a", ")"),
    ("\uff5b\ufe5b", "{"),
    ("\uff5d\ufe5c", "}"),
    ("\u27e8\u3008\uff1c\ufe64", "<"),
    ("\u27e9\u3009\uff1e\ufe65", ">"),
    ("\u201c\u201d\u201e\u201f\u00ab\u00bb\u301d\u301e\u2033\uff02", '"'),
    ("\u2018\u2019\u201a\u201b\u2032\u02bc\uff07", "'"),
))

_PHONE_CHARS_RE = re.compile(r"\A(?:\+|\(\s*\+\s*[1-9]\d{0,2}\s*\))?[\d\s.\-/()]+\Z", re.ASCII)
_PAREN_PLUS_PREFIX_RE = re.compile(
    r"\A\((\s*)\+(\s*)([1-9]\d{0,2})(\s*)\)([\s.\-/]*[\d\s.\-/()]+)\Z",
    re.ASCII,
)
_PAREN_ZERO_RE = re.compile(r"\(\s*0\s*\)")
_REPEAT_SEP_RE = re.compile(r"[.\-/]\s*[.\-/]|\+(?:\s|[.\-/(])")
_PLUS_TRUNK_RE = re.compile(
    r"\A\+\s*([1-9]\d{0,2})[\s.\-/]*\(\s*0\s*\)[\s.\-/]*([\d\s.\-/()]+)\Z",
    re.ASCII,
)
_IDD_TRUNK_RE = re.compile(
    r"\A\(?\s*0[\s.\-/]*0\s*\)?[\s.\-/]*([1-9]\d{0,2})[\s.\-/]*\(\s*0\s*\)[\s.\-/]*([\d\s.\-/()]+)\Z",
    re.ASCII,
)
_NANP_IDD_TRUNK_RE = re.compile(
    r"\A\(?\s*0[\s.\-/]*1[\s.\-/]*1\s*\)?[\s.\-/]*([1-9]\d{0,2})[\s.\-/]*\(\s*0\s*\)[\s.\-/]*([\d\s.\-/()]+)\Z",
    re.ASCII,
)
_ISO_DATE_RE = re.compile(
    r"\A(?:19|20)\d{2}([-/.])(?:0[1-9]|1[0-2])\1(?:0[1-9]|[12]\d|3[01])\Z",
    re.ASCII,
)

_QUOTED_EMAIL_RE = re.compile(r'\A"((?:[^"\\]|\\.)+)"@([^\s@]+)\Z')
_UNESCAPE_RE = re.compile(r"\\(.)")
_PLAIN_LOCAL_RE = re.compile(r"\A[a-z0-9.!#$%&'*+/=?^_`{|}~-]+\Z", re.ASCII)
_DNS_LABEL_RE = re.compile(r"\A[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\Z", re.ASCII)
_TLD_RE = re.compile(r"\A(?:[a-z]{2,63}|xn--[a-z0-9-]{2,59})\Z", re.ASCII)
_BRACKET_AT_RE = re.compile(r"[\[\(\{<]\s*at\s*[\]\)\}>]", re.IGNORECASE)
_BRACKET_DOT_RE = re.compile(r"[\[\(\{<]\s*dot\s*[\]\)\}>]", re.IGNORECASE)
_DECORATIVE_TOKEN_RE = re.compile(r"[\[\(\{<]\s*([^\s\[\]\(\)\{\}<>]+)\s*[\]\)\}>]")
_WORD_AT_RE = re.compile(r"(?<=\s)at(?=\s)", re.IGNORECASE)
_WORD_DOT_RE = re.compile(r"(?<=\s)dot(?=\s)", re.IGNORECASE)
_SPACE_AT_RE = re.compile(r"\s*@\s*")
_SPACE_DOT_RE = re.compile(r"\s*\.\s*")
_WRAPPER_SQUOTE_RE = re.compile(r"(?<![A-Za-z0-9])'|'(?![A-Za-z0-9])")

_UUID_HYPHEN_RE = re.compile(
    r"\A[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\Z",
    re.ASCII,
)
_UUID_COMPACT_RE = re.compile(r"\A[0-9a-f]{32}\Z", re.ASCII)
_HANDLE_BODY_RE = re.compile(r"\A[a-z0-9_][a-z0-9_.-]{0,63}\Z", re.ASCII)
_SKYPE_LIVE_CID_STRICT_RE = re.compile(r"\Alive:\.cid\.[0-9a-f]{8,32}\Z", re.ASCII)
_SKYPE_LIVE_CID_LOOSE_RE = re.compile(r"\Alive:\.cid\.[a-z0-9][a-z0-9._-]{0,63}\Z", re.ASCII)
_SKYPE_ACTIONS: frozenset[str] = frozenset({
    "add", "call", "chat", "sendfile", "topic", "userinfo", "voicemail",
})
_TG_RESERVED: frozenset[str] = frozenset({
    "addemoji", "addlist", "addstickers", "addtheme", "bg", "boost",
    "c", "contact", "iv", "joinchat", "login", "nft", "proxy",
    "s", "setlanguage", "share", "socks",
})


@lru_cache(maxsize=4096)
def _is_non_ascii_obfuscated(ch: str) -> bool:
    """Return True if a non-ASCII char carries invisibles, combinings, or visual folding."""
    cat = unicodedata.category(ch)
    if _is_invisible_codepoint(ch, cat):
        return True
    if ch in _PRE_CONFUSABLE:
        return True
    if cat in _COMBINING_CATEGORIES or _is_spacing_diacritic(ch, cat):
        return True
    if cat in _SPACE_SEP_CATEGORIES:
        return True
    nfkd = unicodedata.normalize("NFKD", ch)
    pre_mapped = "".join(_PRE_CONFUSABLE.get(c, c) for c in nfkd)
    expanded = unicodedata.normalize("NFKD", pre_mapped.casefold()).casefold()
    if nfkd != ch or pre_mapped != nfkd or len(expanded) != 1:
        return True
    for sub in expanded:
        sub_ord = ord(sub)
        if sub_ord < 0x80:
            return True
        sub_cat = unicodedata.category(sub)
        if (
            _is_invisible_codepoint(sub, sub_cat)
            or sub_cat in _COMBINING_CATEGORIES
            or sub in _POST_CONFUSABLE
            or sub_cat in _SPACE_SEP_CATEGORIES
            or sub_cat == "Nd"
        ):
            return True
    return False


def _has_obfuscation(text: str) -> bool:
    """Return True if `text` has controls/newlines/tabs, invisibles, combinings, or confusables."""
    if text.isascii():
        return not text.isprintable()
    for ch in text:
        code = ord(ch)
        if code < 0x80:
            if not (0x20 <= code <= 0x7E):
                return True
        elif _is_non_ascii_obfuscated(ch):
            return True
    return False


_STRIP_ASCII_CTRL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]+")
_WS_RE = re.compile(r"\s")
_URI_DELIM_CONFUSABLE_RE = re.compile(
    "[" + "".join(re.escape(ch) for ch in _URI_DELIM_CONFUSABLE) + "]"
)


def _fold_str(text: str) -> str:
    """Span-free equivalent of `fold_text` for internal extractor calls (linear O(N))."""
    if not text:
        return ""
    if text.isascii():
        return text.lower() if text.isprintable() else _STRIP_ASCII_CTRL_RE.sub("", text).lower()
    if len(text) >= 64:
        trans: dict[int, str] = {}
        for ch in set(text):
            code = ord(ch)
            if code < 0x80:
                if 0x41 <= code <= 0x5A:
                    trans[code] = chr(code + 32)
                elif not (0x20 <= code <= 0x7E or code in (9, 10, 13)):
                    trans[code] = ""
            else:
                folded_sub, is_comb = _project_non_ascii_char(ch)
                trans[code] = "" if (is_comb or not folded_sub) else folded_sub
        return text.translate(trans) if trans else text
    out: list[str] = []
    for ch in text:
        code = ord(ch)
        if code < 0x80:
            if 0x41 <= code <= 0x5A:
                out.append(chr(code + 32))
            elif 0x20 <= code <= 0x7E or code in (9, 10, 13):
                out.append(ch)
            continue
        folded_sub, is_comb = _project_non_ascii_char(ch)
        if not is_comb and folded_sub:
            out.append(folded_sub)
    return "".join(out)


@lru_cache(maxsize=2048)
def _is_percent_sep(ch: str) -> bool:
    """Return True if `ch` is an invisible, combining mark, `Sk` modifier,
    halfwidth combining mark (`\\uff9e`/`\\uff9f`), or ASCII control/NUL.
    """
    code = ord(ch)
    if code < 0x80:
        return (code < 0x20 and code not in (9, 10, 13)) or code == 0x7F
    cat = unicodedata.category(ch)
    if _is_invisible_codepoint(ch, cat) or cat in _COMBINING_CATEGORIES or cat == "Sk":
        return True
    return _project_non_ascii_char(ch) == ("", True)


@lru_cache(maxsize=2048)
def _percent_hex_digit(ch: str) -> str | None:
    """Map ASCII hex or any non-ASCII char whose `fold_text` projection is a single ASCII hex digit."""
    code = ord(ch)
    if 0x30 <= code <= 0x39 or 0x41 <= code <= 0x46 or 0x61 <= code <= 0x66:
        return ch
    if code < 0x80:
        return None
    folded_sub, is_comb = _project_non_ascii_char(ch)
    if not is_comb and len(folded_sub) == 1:
        c = folded_sub
        if "0" <= c <= "9" or "a" <= c <= "f":
            return c
    return None


def _normalize_percent_round(text: str) -> tuple[bool, str]:
    """Single-pass linear O(N) per-round percent-escape & confusable normalizer.

    Maps `%` confusables (`%`, `\\uff05`, `\\ufe6a`, `\\u066a`) -> `%` and
    collapses `% <sep>* <hex1> <sep>* <hex2>` (where `<sep>` is any Unicode
    invisible, combining mark `Mn`/`Mc`/`Me`, modifier symbol `Sk`, or ASCII
    control/NUL, and `<hex>` is ASCII hex, fullwidth hex, or Unicode `Nd`
    digit) into canonical ASCII `%HH`.
    """
    if not any(p in text for p in _PERCENT_SIGN_CHARS):
        return (False, text)
    changed = False
    out: list[str] = []
    n = len(text)
    i = 0
    while i < n:
        ch = text[i]
        if ch not in _PERCENT_SIGN_CHARS:
            out.append(ch)
            i += 1
            continue
        is_confusable_pct = ch != "%"
        j = i + 1
        saw_sep = False
        while j < n and _is_percent_sep(text[j]):
            saw_sep = True
            j += 1
        h1 = _percent_hex_digit(text[j]) if j < n else None
        if h1 is not None:
            non_ascii_hex = ord(text[j]) >= 0x80
            k = j + 1
            while k < n and _is_percent_sep(text[k]):
                saw_sep = True
                k += 1
            h2 = _percent_hex_digit(text[k]) if k < n else None
            if h2 is not None:
                non_ascii_hex = non_ascii_hex or ord(text[k]) >= 0x80
                out.append("%")
                out.append(h1)
                out.append(h2)
                if is_confusable_pct or saw_sep or non_ascii_hex:
                    changed = True
                i = k + 1
                continue
        if is_confusable_pct:
            out.append("%")
            changed = True
        else:
            out.append(ch)
        i += 1
    return (changed, "".join(out))


def _protect_hash_confusables(text: str) -> str:
    if not any(h in text for h in _HASH_CONFUSABLE):
        return text
    return "".join("%23" if ch in _HASH_CONFUSABLE else ch for ch in text)


def _unquote_normalized_bounded(
    text: str,
    *,
    max_rounds: int = MAX_UNQUOTE_ROUNDS,
    preserve_hash: bool = False,
) -> tuple[bool, str]:
    """Iteratively normalize & percent-decode up to `max_rounds` in linear O(N) time.

    Calls `_normalize_percent_round` inside EVERY round so inter-round `%`-confusables,
    invisibles, NULs, combining marks, and non-ASCII hex digits converge automatically.
    When `preserve_hash=True`, protects `%23` and all `#`-confusables (`\\uff03`,
    `\\ufe5f`, `\\u266f`) across every round so they never truncate URI queries/paths.
    """
    had_any = False
    cur = text
    if preserve_hash:
        prot = _protect_hash_confusables(cur)
        if prot != cur:
            had_any = True
            cur = prot
    for _ in range(max_rounds):
        norm_changed, norm = _normalize_percent_round(cur)
        if norm_changed:
            had_any = True
        if "%" not in norm or _PERCENT_HEX_RE.search(norm) is None:
            cur = norm
            break
        if preserve_hash:
            nxt = "%23".join(
                urllib.parse.unquote(part, encoding="utf-8", errors="replace")
                for part in _PCT_HASH_RE.split(norm)
            )
            nxt = _protect_hash_confusables(nxt)
        else:
            nxt = urllib.parse.unquote(norm, encoding="utf-8", errors="replace")
        if nxt != norm:
            had_any = True
        if len(nxt) > MAX_TEXT_BYTES:
            break
        if nxt == cur:
            break
        cur = nxt
    return (had_any, cur)


def _prep_folded(raw: object, label: str) -> tuple[bool, str]:
    raw_s = _validate_exact_str(raw, label=label)
    pct_obf, decoded = _unquote_normalized_bounded(raw_s, max_rounds=MAX_UNQUOTE_ROUNDS)
    obf = pct_obf or _has_obfuscation(raw_s)
    return obf, _fold_str(decoded).strip()


# ---------------------------------------------------------------------------
# Phone key algebra
# ---------------------------------------------------------------------------

def _has_clean_phone_syntax(folded: str) -> bool:
    """Fail-closed syntax guard for `strict_keys`: balanced digit-only parens, clean edges, no `(0)`."""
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
        elif depth == 1:
            if "0" <= ch <= "9":
                paren_digits += 1
            else:
                return False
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
        elif (
            kind in ("phone_nat", "phone_e164")
            and len(val) == 11
            and val[0] == "1"
            and "2" <= val[1] <= "9"
        ):
            loose.update((("phone_nat", val[1:]), ("phone_nat", val), ("phone_e164", val)))


def _is_ipv4_dotted_quad(folded: str) -> bool:
    """Return True for canonical or zero-padded dotted-quad IPv4 addresses or subnet masks."""
    parts = folded.split(".")
    if len(parts) != 4:
        return False
    for part in parts:
        if not part or len(part) > 3 or not part.isascii() or not part.isdigit():
            return False
        if int(part) > 255:
            return False
    return True


def parse_phone_keys(raw: object) -> _KeyPair:
    """Parse asymmetric `(strict_keys, loose_keys)` for a phone string (<=18 raw digits)."""
    obf, folded = _prep_folded(raw, "phone")
    if not folded or len(folded) > 128 or _PHONE_CHARS_RE.fullmatch(folded) is None:
        return _EMPTY_KEYS
    paren_plus = _PAREN_PLUS_PREFIX_RE.fullmatch(folded)
    if paren_plus is not None:
        if paren_plus.group(1) or paren_plus.group(2) or paren_plus.group(4):
            obf = True
        folded = f"+{paren_plus.group(3)}{paren_plus.group(5)}"
    digits = "".join(c for c in folded if "0" <= c <= "9")
    if not (7 <= len(digits) <= 18):
        return _EMPTY_KEYS

    is_iso_date = _ISO_DATE_RE.fullmatch(folded) is not None
    is_ipv4_quad = _is_ipv4_dotted_quad(folded)
    strict_ok = (
        (not obf)
        and (not is_iso_date)
        and (not is_ipv4_quad)
        and _has_clean_phone_syntax(folded)
    )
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
    elif digits.startswith("00"):
        # Punctuated/separated `00` IDD prefix (loose-only E.164).
        idd = digits[2:]
        if not idd or idd.startswith("0"):
            return _EMPTY_KEYS
        if 7 <= len(idd) <= 15:
            loose.add(("phone_e164", idd))
        if (trunk := _strip_explicit_trunk(folded, _IDD_TRUNK_RE)) is not None:
            loose.add(("phone_e164", trunk))
    else:
        if digits.startswith("011"):
            # NANP `011` IDD prefix (loose-only E.164; also preserves UK 011x national numbers below).
            idd_011 = digits[3:]
            if 7 <= len(idd_011) <= 15 and not idd_011.startswith("0"):
                loose.add(("phone_e164", idd_011))
            if (trunk := _strip_explicit_trunk(folded, _NANP_IDD_TRUNK_RE)) is not None:
                loose.add(("phone_e164", trunk))
        if 7 <= len(digits) <= 15:
            loose.add(("phone_nat", digits))
            if strict_ok:
                strict.add(("phone_nat", digits))

    _add_nanp_loose_equivalents(loose)
    loose |= strict
    return (frozenset(strict), frozenset(loose))


# ---------------------------------------------------------------------------
# Confusable-free IDNA2008 domain algebra & email key extraction
# ---------------------------------------------------------------------------

def _decode_idna_label(label: str) -> str | None:
    if not label.isascii() or len(label) <= 4 or not label.lower().startswith("xn--"):
        return None
    try:
        return label[4:].encode("ascii").decode("punycode")
    except UnicodeError:
        return None


def _letter_script(ch: str) -> str:
    """Return Unicode script family token for a letter (`LATIN` for ASCII a-z & Latin)."""
    if ord(ch) < 0x80:
        return "LATIN"
    name = unicodedata.name(ch, "")
    if not name:
        return "UNKNOWN"
    return name.split(" ", 1)[0]


def _is_valid_strict_ulabel(u: str) -> bool:
    """Single symmetric RFC 5891 strict-label gate for lowered U-labels and decoded A-labels.

    Enforces:
      - non-empty, non-ASCII, length <= 63, no leading/trailing '-', no '.'
      - no R-LDH hyphens in positions 3-4 (`u[2:4] == '--'`, RFC 5891 §4.2.3.1)
      - already NFC and lowercase
      - no leading combining mark (`cat(u[0]) in _COMBINING_CATEGORIES`, RFC 5891 §4.2.3.2)
      - only ASCII lowercase LDH, Unicode letters (`Ll`/`Lo`/`Lm`), and non-leading
        NFC-stable script combining marks (`Mn`/`Mc`) attached to a non-ASCII base
        (rejects emoji/symbols `So`, `i\\u0307`, non-ASCII `Nd`, controls/invisibles)
      - rejects mixed ASCII-Latin + non-Latin script spoofing and whole-label confusables
    """
    if not u or u.isascii() or len(u) > 63:
        return False
    if u.startswith("-") or u.endswith("-") or "." in u:
        return False
    if len(u) >= 4 and u[2:4] == "--":
        return False
    if unicodedata.normalize("NFC", u) != u or u.lower() != u:
        return False
    if unicodedata.category(u[0]) in _COMBINING_CATEGORIES:
        return False

    prev_script = ""
    letter_scripts: set[str] = set()
    non_ascii_letters: list[str] = []

    for ch in u:
        code = ord(ch)
        if code < 0x80:
            if 0x61 <= code <= 0x7A:
                letter_scripts.add("LATIN")
            elif not (0x30 <= code <= 0x39 or ch == "-"):
                return False
            prev_script = ""
            continue
        if (
            ch in ("\u00df", "\u1e9e", "\u0237", "\u2c7b", "\u01c0", "\u01c3")
            or 0x0250 <= code <= 0x02AF
            or 0x1D00 <= code <= 0x1DBF
            or 0xA4D0 <= code <= 0xA4F7
            or 0xA720 <= code <= 0xA7FF
            or 0xAB30 <= code <= 0xAB6F
            or 0x10780 <= code <= 0x107BF
            or 0x1DF00 <= code <= 0x1DFFF
        ):
            return False
        cat = unicodedata.category(ch)
        if (
            _is_invisible_codepoint(ch, cat)
            or _is_spacing_diacritic(ch, cat)
            or cat in _SPACE_SEP_CATEGORIES
        ):
            return False
        if unicodedata.normalize("NFKC", ch) != ch:
            return False
        if cat in ("Ll", "Lo", "Lm"):
            # Reject IDNA2008-disallowed casefold-divergent scalars (e.g. ᲂ/ᲃ, ſ, ǰ)
            # while allowing Greek final sigma `ς` (U+03C2, PVALID in RFC 5892) inside real Greek words.
            if ch != "\u03c2" and unicodedata.normalize("NFC", ch.casefold()) != ch:
                return False
            ch_name = unicodedata.name(ch, "")
            if "SMALL CAPITAL" in ch_name or "EPIGRAPHIC" in ch_name:
                return False
            script = _letter_script(ch)
            non_ascii_letters.append(ch)
            letter_scripts.add(script)
            prev_script = script
        elif cat in ("Mn", "Mc"):
            # Allow NFC-stable non-leading same-script combining marks (e.g. Indic/Devanagari/Thai)
            # on a non-ASCII base; reject ASCII-base, confusable, casefold-divergent (RFC 5892
            # DISALLOWED U+0345), and cross-script marks (e.g. Hebrew U+0591 on Latin ü).
            mark_script = _letter_script(ch)
            if (
                not prev_script
                or prev_script == "UNKNOWN"
                or ch == "\u0307"
                or ch in _ALL_CONFUSABLE
                or ch.casefold() != ch
                or mark_script != prev_script
            ):
                return False
        else:
            return False

    if not non_ascii_letters:
        return False
    if len(letter_scripts) >= 2:
        return False
    if all((c in _ALL_CONFUSABLE or c.casefold() in _ALL_CONFUSABLE) for c in non_ascii_letters):
        return False
    return True


def _is_valid_strict_alabel(lbl_lower: str) -> bool:
    """RFC 5891 A-label validation using the symmetric `_is_valid_strict_ulabel` gate."""
    if not lbl_lower.startswith("xn--") or len(lbl_lower) <= 4 or len(lbl_lower) > 63:
        return False
    if _DNS_LABEL_RE.fullmatch(lbl_lower) is None:
        return False
    u = _decode_idna_label(lbl_lower)
    if u is None or not _is_valid_strict_ulabel(u):
        return False
    try:
        reenc = "xn--" + u.encode("punycode").decode("ascii").lower()
    except UnicodeError:
        return False
    return reenc == lbl_lower


def _check_non_ascii_ulabel_strict_ok(lbl: str) -> bool:
    """Validate raw non-ASCII U-label symmetrically through `_is_valid_strict_ulabel`."""
    if unicodedata.normalize("NFC", lbl) != lbl:
        return False
    if "\u0130" in lbl:
        return False
    raw_non_ascii_letters: list[str] = []
    for ch in lbl:
        code = ord(ch)
        if code >= 0x80:
            cat = unicodedata.category(ch)
            if unicodedata.normalize("NFKC", ch) != ch or cat == "Nd":
                return False
            if cat in ("Lu", "Ll", "Lt", "Lo", "Lm"):
                raw_non_ascii_letters.append(ch)
    if raw_non_ascii_letters and all(ch in _ALL_CONFUSABLE for ch in raw_non_ascii_letters):
        return False
    lower_u = unicodedata.normalize("NFC", lbl.lower())
    return _is_valid_strict_ulabel(lower_u)


def _encode_ulabel_punycode(u_lbl: str) -> str | None:
    """Encode an already-NFC lowercase/casefolded U-label to an ASCII DNS label."""
    if not u_lbl or len(u_lbl) > 63 or u_lbl.startswith("-") or u_lbl.endswith("-") or "." in u_lbl:
        return None
    if any(ord(c) < 0x20 or ord(c) == 0x7F or c.isspace() for c in u_lbl):
        return None
    if u_lbl.isascii():
        lbl = u_lbl.lower()
        return lbl if _DNS_LABEL_RE.fullmatch(lbl) is not None else None
    try:
        lbl = "xn--" + u_lbl.encode("punycode").decode("ascii").lower()
    except UnicodeError:
        return None
    return lbl if _DNS_LABEL_RE.fullmatch(lbl) is not None else None


def _encode_ulabel_idna_cf(u_lbl: str) -> str | None:
    """Encode a casefolded U-label via IDNA/punycode (handles NFKC fullwidth & casefold forms)."""
    if not u_lbl or len(u_lbl) > 63 or u_lbl.startswith("-") or u_lbl.endswith("-") or "." in u_lbl:
        return None
    cf = unicodedata.normalize("NFC", u_lbl.casefold())
    if not cf or cf.startswith("-") or cf.endswith("-") or "." in cf:
        return None
    if cf.isascii():
        return cf if _DNS_LABEL_RE.fullmatch(cf) is not None else None
    try:
        lbl = cf.encode("idna").decode("ascii").lower()
    except UnicodeError:
        lbl = _encode_ulabel_punycode(cf) or ""
    return lbl if _DNS_LABEL_RE.fullmatch(lbl) is not None else None


def _validate_dns_labels(labels: list[str]) -> str | None:
    if len(labels) < 2 or not _TLD_RE.fullmatch(labels[-1]):
        return None
    for lbl in labels:
        if _DNS_LABEL_RE.fullmatch(lbl) is None:
            return None
    joined = ".".join(labels)
    return joined if len(joined) <= 253 else None


def _strip_domain_invisibles_only(raw_dom: str) -> tuple[bool, str]:
    """Strip invisibles/spacing-diacritics and normalize dot confusables; NEVER fold letters."""
    obf = False
    chars: list[str] = []
    for ch in raw_dom:
        code = ord(ch)
        if code < 0x80:
            if 0x20 <= code <= 0x7E:
                chars.append(ch)
            else:
                obf = True
            continue
        cat = unicodedata.category(ch)
        if _is_invisible_codepoint(ch, cat) or _is_spacing_diacritic(ch, cat):
            obf = True
            continue
        dot = _DOT_CONFUSABLE.get(ch)
        if dot is not None:
            chars.append(dot)
            obf = True
            continue
        chars.append(ch)
    return (obf, "".join(chars))


def _fold_idn_once(text: str) -> tuple[bool, str]:
    """Visual-confusable folder used ONLY for loose homoglyph matching (never strict IDNA)."""
    obf = False
    pre_chars: list[str] = []
    for ch in text:
        code = ord(ch)
        if code < 0x80:
            if 0x20 <= code <= 0x7E:
                pre_chars.append(ch)
            elif code in (9, 10, 13):
                pre_chars.append(" ")
                obf = True
            else:
                obf = True
            continue
        cat = unicodedata.category(ch)
        if _is_invisible_codepoint(ch, cat) or _is_spacing_diacritic(ch, cat):
            obf = True
            continue
        if cat in ("Zl", "Zp"):
            pre_chars.append(" ")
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
        if cat in _SPACE_SEP_CATEGORIES:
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


def _fold_idn_text(text: str) -> tuple[bool, str]:
    """Fixed-point idempotent visual-confusable folder (for loose homoglyph matching only)."""
    obf_any = False
    cur = text
    for _ in range(4):
        obf, nxt = _fold_idn_once(cur)
        obf_any = obf_any or obf
        if nxt == cur:
            break
        cur = nxt
    return obf_any, cur


def _domain_variants(raw_dom: str) -> tuple[str | None, set[str]]:
    """Confusable-free IDNA2008 domain algebra returning `(strict_domain, loose_domains)`.

    Computes three separate tracks from the confusable-free `raw_dom`:
      1. Pure IDNA2008 `lower()` A-label track (primary canonical strict key when valid).
      2. Pure IDNA `casefold()` A-label track (unifies final/medial sigma, sharp s,
         uppercase/lowercase Greek & Cyrillic, and explicit `xn--` A-labels in loose).
      3. Pure-ASCII visual-confusable homoglyph track (loose ONLY; catches Cyrillic/Greek
         lookalikes of ASCII domains without polluting canonical IDN keys).
    """
    dom_obf, cleaned_raw = _strip_domain_invisibles_only(raw_dom)
    cleaned_raw = cleaned_raw.strip()
    if cleaned_raw.endswith("."):
        dom_obf = True
    cleaned_raw = cleaned_raw.rstrip(".")
    if not cleaned_raw or len(cleaned_raw) > 253 or "." not in cleaned_raw:
        return (None, set())
    if any(ch.isspace() for ch in cleaned_raw):
        return (None, set())

    raw_labels = cleaned_raw.split(".")
    if len(raw_labels) < 2:
        return (None, set())
    for lbl in raw_labels:
        if not lbl or len(lbl) > 63 or lbl.startswith("-") or lbl.endswith("-"):
            return (None, set())

    strict_ok = not dom_obf
    strict_labels: list[str] = []
    strict_track_valid = True
    cf_labels: list[str] = []
    cf_track_valid = True
    visual_labels: list[str] = []
    visual_track_valid = True

    for lbl in raw_labels:
        if lbl.isascii():
            lbl_l = lbl.lower()
            if _DNS_LABEL_RE.fullmatch(lbl_l) is None:
                return (None, set())
            strict_labels.append(lbl_l)
            if lbl_l.startswith("xn--"):
                if not _is_valid_strict_alabel(lbl_l):
                    strict_ok = False
                u = _decode_idna_label(lbl_l)
                if u is not None:
                    cf_lbl = _encode_ulabel_idna_cf(u)
                    if cf_lbl is not None:
                        cf_labels.append(cf_lbl)
                    else:
                        cf_track_valid = False
                    vis_lbl = _fold_idn_text(u)[1]
                    if vis_lbl and vis_lbl.isascii() and _DNS_LABEL_RE.fullmatch(vis_lbl) is not None:
                        visual_labels.append(vis_lbl)
                    else:
                        visual_track_valid = False
                else:
                    cf_labels.append(lbl_l)
                    visual_track_valid = False
            else:
                cf_labels.append(lbl_l)
                visual_labels.append(lbl_l)
        else:
            if not _check_non_ascii_ulabel_strict_ok(lbl):
                strict_ok = False
            nfc_lbl = unicodedata.normalize("NFC", lbl)
            lower_u = unicodedata.normalize("NFC", nfc_lbl.lower())
            if lower_u.isascii():
                strict_ok = False
            a_lower = _encode_ulabel_punycode(lower_u)
            if a_lower is not None:
                strict_labels.append(a_lower)
            else:
                strict_track_valid = False

            a_cf = _encode_ulabel_idna_cf(nfc_lbl)
            if a_cf is not None:
                cf_labels.append(a_cf)
            else:
                cf_track_valid = False

            vis_lbl = _fold_idn_text(lbl)[1]
            if vis_lbl and vis_lbl.isascii() and _DNS_LABEL_RE.fullmatch(vis_lbl) is not None:
                visual_labels.append(vis_lbl)
            else:
                visual_track_valid = False

    loose_doms: set[str] = set()
    strict_dom: str | None = None

    if strict_track_valid and (d_primary := _validate_dns_labels(strict_labels)) is not None:
        loose_doms.add(d_primary)
        if strict_ok:
            strict_dom = d_primary

    if cf_track_valid and (d_cf := _validate_dns_labels(cf_labels)) is not None:
        loose_doms.add(d_cf)

    if visual_track_valid and (d_vis := _validate_dns_labels(visual_labels)) is not None:
        loose_doms.add(d_vis)

    return (strict_dom, loose_doms)


def _strip_email_structure(text: str) -> tuple[bool, str]:
    """Normalize email structural punctuation & invisibles WITHOUT folding letters."""
    if text.isascii() and text.isprintable():
        return (False, text)
    obf = False
    out: list[str] = []
    for ch in text:
        code = ord(ch)
        if code < 0x80:
            if 0x20 <= code <= 0x7E:
                out.append(ch)
            elif code in (9, 10, 13):
                out.append(" ")
                obf = True
            else:
                obf = True
            continue
        cat = unicodedata.category(ch)
        if _is_invisible_codepoint(ch, cat) or _is_spacing_diacritic(ch, cat):
            obf = True
            continue
        if cat in _SPACE_SEP_CATEGORIES:
            out.append(" ")
            obf = True
            continue
        mapped = _EMAIL_STRUCT_CONFUSABLE.get(ch)
        if mapped is not None:
            out.append(mapped)
            obf = True
            continue
        out.append(ch)
    return (obf, "".join(out))


def _has_edge_whitespace(text: str) -> bool:
    """Return True iff `text` starts or ends with whitespace (O(1))."""
    return bool(text) and (text[0].isspace() or text[-1].isspace())


def _validate_local_part(local: str, *, allow_quoted_spaces: bool = False) -> str | None:
    if not local or len(local) > 64:
        return None
    if allow_quoted_spaces:
        if not has_visible_character(local) or _has_edge_whitespace(local):
            return None
        return None if any(ord(c) < 0x20 or ord(c) == 0x7F for c in local) else local
    if local.startswith(".") or local.endswith(".") or ".." in local:
        return None
    return local if _PLAIN_LOCAL_RE.fullmatch(local) is not None else None


def _replace_projected_spans(
    raw: str,
    pattern_repls: tuple[tuple[re.Pattern[str], str], ...],
) -> str:
    """Match patterns on `project_text(raw).folded` and splice ONLY matched spans in `raw`.

    Preserves non-matching Greek/Cyrillic IDN labels untouched while rewriting
    fullwidth, homoglyph, and combining-mark obfuscated `[at]`/`[dot]`/`at`/`dot` separators.
    """
    proj = project_text(raw)
    spans: list[tuple[int, int, str]] = []
    for pat, repl in pattern_repls:
        for m in pat.finditer(proj.folded):
            rs, re_ = proj.raw_span(m.start(), m.end())
            if rs < re_:
                spans.append((rs, re_, repl))
    if not spans:
        return raw
    spans.sort(key=lambda item: (item[0], -item[1]))
    out: list[str] = []
    pos = 0
    for rs, re_, repl in spans:
        if rs < pos:
            continue
        out.append(raw[pos:rs])
        out.append(repl)
        pos = re_
    out.append(raw[pos:])
    return "".join(out)


def _extract_obfuscated_email_parts(source: str) -> tuple[str, str] | None:
    cand = _replace_projected_spans(
        source,
        ((_BRACKET_AT_RE, " @ "), (_BRACKET_DOT_RE, " . ")),
    ).strip()
    if (
        len(cand) >= 5
        and cand.startswith("<")
        and cand.endswith(">")
        and "<" not in cand[1:-1]
        and ">" not in cand[1:-1]
    ):
        cand = cand[1:-1].strip()
    cand = _WRAPPER_SQUOTE_RE.sub(" ", cand.replace('"', " "))
    cand = _DECORATIVE_TOKEN_RE.sub(r" \1 ", cand)
    word_rules: list[tuple[re.Pattern[str], str]] = []
    if "@" not in cand:
        word_rules.append((_WORD_AT_RE, "@"))
    word_rules.append((_WORD_DOT_RE, "."))
    cand = _replace_projected_spans(cand, tuple(word_rules))
    cand = _SPACE_DOT_RE.sub(".", _SPACE_AT_RE.sub("@", cand)).strip()
    if "@" not in cand or any(ch.isspace() for ch in cand):
        return None
    parts = cand.split("@")
    if len(parts) != 2:
        return None
    return (parts[0], parts[1])


def _extract_obfuscated_email_loose(struct_s: str) -> frozenset[tuple[str, str]]:
    """Run confusable-free and folded obfuscated email extraction for loose keys."""
    for source in (struct_s, _fold_str(struct_s)):
        split_res = _extract_obfuscated_email_parts(source)
        if split_res is None:
            continue
        raw_local, raw_dom = split_res
        local = _validate_local_part(_fold_str(raw_local))
        if local is None:
            continue
        _, loose_doms = _domain_variants(raw_dom)
        if loose_doms:
            return frozenset({("email", f"{local}@{d}") for d in loose_doms})
    return frozenset()


def _strip_rfc5322_comments(text: str) -> tuple[bool, str]:
    """Strip unquoted RFC 5322 CFWS `(...)` comments (nested & `\\`-escaped) in O(N).

    Unclosed `(` fails safe by preserving the unclosed tail without backtracking.
    """
    if "(" not in text:
        return (False, text)
    out: list[str] = []
    in_quote = False
    escaped = False
    depth = 0
    comment_start = -1
    had_comment = False
    for idx, ch in enumerate(text):
        if escaped:
            escaped = False
            if depth == 0:
                out.append(ch)
            continue
        if in_quote:
            out.append(ch)
            if ch == "\\":
                escaped = True
            elif ch == '"':
                in_quote = False
            continue
        if depth > 0:
            if ch == "\\":
                escaped = True
            elif ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
                if depth == 0:
                    had_comment = True
                    out.append(" ")
                    comment_start = -1
            continue
        if ch == '"':
            in_quote = True
            out.append(ch)
        elif ch == "(":
            depth = 1
            comment_start = idx
        else:
            out.append(ch)
    if depth > 0 and comment_start != -1:
        out.append(text[comment_start:])
    return (had_comment, "".join(out))


def _extract_unquoted_angle_addr(text: str) -> str | None:
    """Locate a single unquoted trailing `<addr>` span outside double quotes in O(N)."""
    if "<" not in text or not text.endswith(">"):
        return None
    in_quote = False
    escaped = False
    open_idx = -1
    close_idx = -1
    for idx, ch in enumerate(text):
        if escaped:
            escaped = False
            continue
        if in_quote:
            if ch == "\\":
                escaped = True
            elif ch == '"':
                in_quote = False
            continue
        if ch == '"':
            in_quote = True
        elif ch == "<":
            if open_idx != -1 or close_idx != -1:
                return None
            open_idx = idx
        elif ch == ">":
            if open_idx == -1 or close_idx != -1:
                return None
            close_idx = idx
    if in_quote or open_idx == -1 or close_idx != len(text) - 1:
        return None
    inner = text[open_idx + 1 : close_idx].strip()
    return inner if has_visible_character(inner) else None


_QUOTED_AT_SPACE_RE = re.compile(r'"\s*@\s*')
_BARE_RAW_SPLIT_RE = re.compile(r"[\s,;]+")


def _normalize_quoted_cfws_email(s: str) -> str | None:
    """Collapse CFWS spaces around `@` and within the domain suffix after the last `\"@`."""
    if '"' not in s or "@" not in s:
        return None
    collapsed = _QUOTED_AT_SPACE_RE.sub('"@', s)
    sep = collapsed.rfind('"@')
    if sep == -1:
        return collapsed if collapsed != s else None
    prefix = collapsed[: sep + 2]
    dom = _SPACE_DOT_RE.sub(".", collapsed[sep + 2 :])
    dom = "".join(ch for ch in dom if not ch.isspace())
    res = prefix + dom
    return res if res != s else None


def _strip_rfc5322_source_route(text: str) -> str | None:
    """Strip an obsolete RFC 5322 `@route[,@route2]:addr` source-route prefix (loose-only)."""
    s = text.strip(" \t\r\n")
    if not s.startswith("@") or ":" not in s:
        return None
    colon_idx = s.find(":")
    route_part = s[:colon_idx].strip(" \t\r\n")
    rest = s[colon_idx + 1 :].strip(" \t\r\n")
    if not has_visible_character(rest):
        return None
    hops = [h.strip(" \t\r\n") for h in route_part.split(",") if has_visible_character(h)]
    if not hops or not all(h.startswith("@") and has_visible_character(h[1:]) for h in hops):
        return None
    return rest


def _collect_angle_spans_quote_aware(text: str, *, track_outer_quotes: bool) -> list[str]:
    """Single-pass O(N) quote- and comment-aware `<...>` extractor preserving quoted or commented `>`."""
    spans: list[str] = []
    outer_quote = False
    inner_quote = False
    comment_depth = 0
    escaped = False
    open_idx = -1
    for idx, ch in enumerate(text):
        if escaped:
            escaped = False
            continue
        if open_idx != -1:
            if inner_quote:
                if ch == "\\":
                    escaped = True
                elif ch == '"':
                    inner_quote = False
                continue
            if comment_depth > 0:
                if ch == "\\":
                    escaped = True
                elif ch == "(":
                    comment_depth += 1
                elif ch == ")":
                    comment_depth -= 1
                continue
            if ch == '"':
                inner_quote = True
            elif ch == "(":
                comment_depth = 1
            elif ch == "<":
                open_idx = idx
            elif ch == ">":
                inner = text[open_idx + 1 : idx].strip(" \t\r\n")
                open_idx = -1
                if has_visible_character(inner):
                    spans.append(inner)
            continue
        if track_outer_quotes:
            if outer_quote:
                if ch == "\\":
                    escaped = True
                elif ch == '"':
                    outer_quote = False
                continue
            if ch == '"':
                outer_quote = True
                continue
        if ch == "<":
            open_idx = idx
            inner_quote = False
            comment_depth = 0
    return spans


def _extract_all_angle_addrs_loose(text: str) -> frozenset[tuple[str, str]]:
    """Pair quote-/comment-aware `<...>` matching with quote-blind fallback in O(N) (loose-only)."""
    if "<" not in text or ">" not in text:
        return frozenset()
    seen_inners: set[str] = set()
    for inner in _collect_angle_spans_quote_aware(text, track_outer_quotes=True):
        seen_inners.add(inner)
    for inner in _collect_angle_spans_quote_aware(text, track_outer_quotes=False):
        seen_inners.add(inner)
    # Quote-blind innermost `<...>` fallback (recovers addresses after an unclosed inner `"` or `(`).
    open_idx = -1
    for idx, ch in enumerate(text):
        if ch == "<":
            open_idx = idx
        elif ch == ">" and open_idx != -1:
            inner = text[open_idx + 1 : idx].strip(" \t\r\n")
            open_idx = -1
            if has_visible_character(inner):
                seen_inners.add(inner)
    found: set[tuple[str, str]] = set()
    for inner in seen_inners:
        found |= _extract_email_from_angle_inner(inner)
    return frozenset(found)


def _extract_email_from_angle_inner(angle_inner: str) -> frozenset[tuple[str, str]]:
    """Extract loose email keys from inside `<...>`: strips CFWS comments, `@route:`,
    and leading `mailto:` without re-entering angle scanning."""
    _, decoded = _unquote_normalized_bounded(angle_inner, max_rounds=MAX_UNQUOTE_ROUNDS)
    _, norm = _strip_email_structure(decoded)
    norm = norm.strip(" \t\r\n")
    if not has_visible_character(norm):
        return frozenset()

    candidates: list[str] = [norm]
    norm_quoted_cfws = _normalize_quoted_cfws_email(norm)
    if norm_quoted_cfws is not None:
        candidates.append(norm_quoted_cfws)
    had_comment, cfws_clean = _strip_rfc5322_comments(norm)
    cfws_trimmed = cfws_clean.strip(" \t\r\n")
    if had_comment and has_visible_character(cfws_trimmed) and cfws_trimmed != norm:
        candidates.append(cfws_trimmed)
        collapsed = _normalize_quoted_cfws_email(cfws_trimmed)
        if collapsed is not None:
            candidates.append(collapsed)

    expanded: list[str] = []
    seen: set[str] = set()
    for cand in candidates:
        if cand not in seen:
            seen.add(cand)
            expanded.append(cand)
        routed = _strip_rfc5322_source_route(cand)
        if routed is not None and routed not in seen:
            seen.add(routed)
            expanded.append(routed)

    found: set[tuple[str, str]] = set()
    for cand in expanded:
        if cand[:7].isascii() and cand[:7].lower() == "mailto:":
            _, uri_loose = extract_uri_keys(cand)
            found.update(item for item in uri_loose if item[0] == "email")
        else:
            found |= _extract_email_keys_impl(cand, allow_rfc5322=False)[1]
    return frozenset(found)


def _extract_bare_tokens_outside_angles_loose(text: str) -> frozenset[tuple[str, str]]:
    """Scan bare pre-/post-angle tokens outside `<...>` spans for embedded `@` addresses (loose-only)."""
    if "@" not in text or ("<" not in text and ">" not in text):
        return frozenset()
    # Blank matched innermost `<...>` spans (quote- and comment-aware inside `<...>`) so
    # an unclosed leading `<` does not swallow intervening bare addresses before the next `<...>`.
    outside_parts: list[str] = []
    pos = 0
    open_idx = -1
    inner_quote = False
    comment_depth = 0
    escaped = False
    for idx, ch in enumerate(text):
        if escaped:
            escaped = False
            continue
        if open_idx != -1:
            if inner_quote:
                if ch == "\\":
                    escaped = True
                elif ch == '"':
                    inner_quote = False
                continue
            if comment_depth > 0:
                if ch == "\\":
                    escaped = True
                elif ch == "(":
                    comment_depth += 1
                elif ch == ")":
                    comment_depth -= 1
                continue
            if ch == '"':
                inner_quote = True
            elif ch == "(":
                comment_depth = 1
            elif ch == "<":
                open_idx = idx
            elif ch == ">":
                outside_parts.append(text[pos:open_idx])
                outside_parts.append(" ")
                pos = idx + 1
                open_idx = -1
            continue
        if ch == "<":
            open_idx = idx
            inner_quote = False
            comment_depth = 0
    if pos < len(text):
        outside_parts.append(text[pos:])
    outside = "".join(outside_parts)
    if "@" not in outside:
        return frozenset()

    # Split outside text on unquoted whitespace, `,`, and `;`.
    tokens: list[str] = []
    buf: list[str] = []
    in_q = False
    esc = False
    for ch in outside:
        if esc:
            esc = False
            buf.append(ch)
            continue
        if in_q:
            buf.append(ch)
            if ch == "\\":
                esc = True
            elif ch == '"':
                in_q = False
            continue
        if ch == '"':
            in_q = True
            buf.append(ch)
        elif ch.isspace() or ch in ",;":
            if buf:
                tokens.append("".join(buf))
                buf.clear()
        else:
            buf.append(ch)
    if buf:
        tokens.append("".join(buf))

    found: set[tuple[str, str]] = set()
    for raw_tok in tokens:
        tok = raw_tok.strip(" \t\r\n")
        if "@" not in tok or not has_visible_character(tok):
            continue
        found |= _extract_email_from_angle_inner(tok)
        if len(tok) >= 3 and tok[0] in "\"'" and tok[-1] == tok[0]:
            unwrapped = tok[1:-1].strip(" \t\r\n")
            if "@" in unwrapped and has_visible_character(unwrapped):
                found |= _extract_email_from_angle_inner(unwrapped)
        # If an unclosed `"` fused multiple tokens (or `tok` carries whitespace + `@`
        # without being a well-formed quoted email `"local"@domain`), also split on raw
        # whitespace/`,`/`;` and trim edge quotes so bare emails are never swallowed.
        if (in_q or any(c.isspace() for c in tok)) and _QUOTED_EMAIL_RE.fullmatch(tok) is None:
            for raw_piece in _BARE_RAW_SPLIT_RE.split(tok):
                piece = raw_piece.strip("\"'")
                if "@" in piece and has_visible_character(piece):
                    found |= _extract_email_from_angle_inner(piece)
    return frozenset(found)


def _extract_email_keys_impl(raw_s: str, *, allow_rfc5322: bool) -> _KeyPair:
    pct_obf, decoded = _unquote_normalized_bounded(raw_s, max_rounds=MAX_UNQUOTE_ROUNDS)
    struct_obf, struct_s = _strip_email_structure(decoded)
    struct_s = struct_s.strip()
    if not struct_s or len(struct_s) > 512:
        return _EMPTY_KEYS

    base_obf = pct_obf or struct_obf
    was_angle_wrapped = False

    if (
        len(struct_s) >= 5
        and struct_s.startswith("<")
        and struct_s.endswith(">")
        and "@" in struct_s
        and "<" not in struct_s[1:-1]
        and ">" not in struct_s[1:-1]
    ):
        inner = struct_s[1:-1]
        if _has_edge_whitespace(inner):
            base_obf = True
        struct_s = inner.strip()
        was_angle_wrapped = True

    # Fast path 1: quoted local `"local"@domain` (preserves raw domain without letter folding).
    qm = _QUOTED_EMAIL_RE.fullmatch(struct_s)
    if qm is not None:
        has_escape = "\\" in qm.group(1)
        raw_local, raw_dom = _UNESCAPE_RE.sub(r"\1", qm.group(1)), qm.group(2)
        folded_local = _fold_str(raw_local)
        trimmed_local = folded_local.strip()
        local_obf = (
            has_escape
            or (not raw_local.isascii())
            or _has_obfuscation(raw_local)
            or (folded_local != trimmed_local)
            or raw_dom.endswith(".")
        )
        strict_dom, loose_doms = _domain_variants(raw_dom)
        local = (
            _validate_local_part(trimmed_local)
            or _validate_local_part(trimmed_local, allow_quoted_spaces=True)
        )
        if loose_doms and local is not None:
            strict_set = (
                frozenset({("email", f"{local}@{strict_dom}")})
                if (strict_dom is not None and not (base_obf or local_obf))
                else frozenset()
            )
            loose_set = frozenset({("email", f"{local}@{d}") for d in loose_doms}) | strict_set
            return (strict_set, loose_set)
        # Whitespace-only quoted local must fail closed and not fall through to spurious matches.
        if not trimmed_local:
            return _EMPTY_KEYS

    # Fast path 2: standard unquoted `local@domain` (confusable-free domain algebra).
    if "@" in struct_s and not any(ch.isspace() for ch in struct_s):
        parts = struct_s.split("@")
        if len(parts) == 2:
            raw_local, raw_dom = parts[0], parts[1]
            local_obf = (not raw_local.isascii()) or _has_obfuscation(raw_local) or raw_dom.endswith(".")
            local = _validate_local_part(_fold_str(raw_local))
            strict_dom, loose_doms = _domain_variants(raw_dom)
            if local is not None and loose_doms:
                strict_set = (
                    frozenset({("email", f"{local}@{strict_dom}")})
                    if (strict_dom is not None and not (base_obf or local_obf))
                    else frozenset()
                )
                loose_set = frozenset({("email", f"{local}@{d}") for d in loose_doms}) | strict_set
                if any(c in struct_s for c in "[](){}<>'\"") or not struct_s.isascii():
                    loose_set |= _extract_obfuscated_email_loose(struct_s)
                return (strict_set, loose_set)

    # Loose-only RFC 5322 CFWS comments `(...)`, quoted display-name `<addr>`, `@route:`, and `<mailto:...>`.
    if allow_rfc5322:
        if was_angle_wrapped:
            wrapped_loose = _extract_email_from_angle_inner(struct_s)
            if wrapped_loose:
                return (frozenset(), wrapped_loose)
        had_comment, cfws_clean = _strip_rfc5322_comments(struct_s)
        cfws_trimmed = cfws_clean.strip()
        if cfws_trimmed:
            angle_loose: set[tuple[str, str]] = set()
            angle_inner = _extract_unquoted_angle_addr(cfws_trimmed)
            if angle_inner is not None:
                angle_loose |= _extract_email_from_angle_inner(angle_inner)
            if "<" in struct_s and ">" in struct_s:
                if not angle_loose or struct_s.count("<") > 1:
                    angle_loose |= _extract_all_angle_addrs_loose(struct_s)
            if angle_loose:
                angle_loose |= _extract_bare_tokens_outside_angles_loose(struct_s)
                if had_comment and cfws_trimmed != struct_s:
                    angle_loose |= _extract_bare_tokens_outside_angles_loose(cfws_trimmed)
                return (frozenset(), frozenset(angle_loose))
            if had_comment and cfws_trimmed != struct_s:
                _, cfws_loose = _extract_email_keys_impl(cfws_trimmed, allow_rfc5322=False)
                collapsed_cfws = _normalize_quoted_cfws_email(cfws_trimmed)
                if collapsed_cfws is not None:
                    cfws_loose |= _extract_email_keys_impl(collapsed_cfws, allow_rfc5322=False)[1]
                if cfws_loose:
                    return (frozenset(), cfws_loose)

    # Obfuscated loose-only fallback 1: confusable-free split (preserves Greek/Cyrillic IDNs!).
    obf_loose = _extract_obfuscated_email_loose(struct_s)
    if obf_loose:
        return (frozenset(), obf_loose)

    return _EMPTY_KEYS


def extract_email_keys(raw: object) -> _KeyPair:
    """Extract canonical `("email", "local@domain")` strict and loose keys."""
    raw_s = _validate_exact_str(raw, label="email")
    return _extract_email_keys_impl(raw_s, allow_rfc5322=True)


# ---------------------------------------------------------------------------
# URI key extraction
# ---------------------------------------------------------------------------

def _safe_urlsplit(url: str) -> urllib.parse.SplitResult | None:
    try:
        return urllib.parse.urlsplit(url)
    except ValueError:
        return None


def _has_authority_obfuscation(parsed: urllib.parse.SplitResult, *, scheme: str = "") -> bool:
    """Return True if URI authority carries userinfo or non-canonical/invalid/empty port.

    For strict `https` only omitted port or exact `:443` is canonical; for strict `http`
    only omitted port or exact `:80` is canonical; for non-HTTP schemes any port is rejected.
    """
    if parsed.username is not None or parsed.password is not None or "@" in parsed.netloc:
        return True
    try:
        _ = parsed.port
    except ValueError:
        return True
    hostport = parsed.netloc.rsplit("@", 1)[-1]
    if ":" in hostport and not hostport.endswith("]"):
        port_str = hostport.rsplit(":", 1)[-1]
        if scheme == "https":
            return port_str != "443"
        if scheme == "http":
            return port_str != "80"
        return True
    return False


_COLON_CHARS: tuple[str, ...] = (":", "\uff1a", "\ufe55", "\u2236", "\ua789")
_SUPPORTED_URI_SCHEMES: frozenset[str] = frozenset({
    "mailto", "tel", "sms", "callto", "skype", "tg", "viber", "signal", "whatsapp", "http", "https",
})
_URI_STRUCT_DELIMS: frozenset[str] = frozenset({":", "/", "\\", "?", "#", "&", "=", ";", ","})
_URL_ASCII_WS_TRANS = str.maketrans("", "", "\t\n\r")
_DQUOTE_CONFUSABLE_TRANS = str.maketrans({ch: '"' for ch in "\u201c\u201d\u201e\u201f\u00ab\u00bb\u301d\u301e\u2033\uff02"})
_MAILTO_RAW_DELIM_RE = re.compile(r"[,;]")
_MAX_TG_UID_DIGITS = 20


@lru_cache(maxsize=2048)
def _is_combining_or_halfwidth_mark(ch: str) -> bool:
    """True for Mn/Mc/Me combining marks, spacing diacritics, and NFKD-combining Lm."""
    if ord(ch) < 0x80:
        return False
    cat = unicodedata.category(ch)
    if cat in _COMBINING_CATEGORIES or _is_spacing_diacritic(ch, cat):
        return True
    return _project_non_ascii_char(ch) == ("", True)


def _has_control_or_invisible(text: str) -> bool:
    """Return True if `text` carries any C0/DEL control, invisible, or non-ASCII space separator."""
    if text.isascii():
        return not text.isprintable()
    for ch in set(text):
        code = ord(ch)
        if code < 0x80:
            if code < 0x20 or code == 0x7F:
                return True
        else:
            cat = unicodedata.category(ch)
            if _is_invisible_codepoint(ch, cat) or cat in _SPACE_SEP_CATEGORIES:
                return True
    return False


def _split_unquoted(text: str, sep: str) -> list[str]:
    """Split `text` on `sep` outside double-quoted spans (respecting `\\` escapes).

    If an opening double quote is never closed before EOF, falls back to splitting
    the unclosed tail from that opening quote on `sep` so trailing recipients are
    not swallowed.
    """
    parts: list[str] = []
    start = 0
    in_quote = False
    escaped = False
    quote_open_idx = -1
    for idx, ch in enumerate(text):
        if escaped:
            escaped = False
            continue
        if in_quote:
            if ch == "\\":
                escaped = True
            elif ch == '"':
                in_quote = False
                quote_open_idx = -1
        else:
            if ch == '"':
                in_quote = True
                quote_open_idx = idx
            elif ch == sep:
                parts.append(text[start:idx])
                start = idx + 1
    if in_quote and quote_open_idx >= start:
        unclosed_parts = text[quote_open_idx:].split(sep)
        parts.append(text[start:quote_open_idx] + unclosed_parts[0])
        parts.extend(unclosed_parts[1:])
    else:
        parts.append(text[start:])
    return parts


def _split_uri_scheme(stripped: str) -> tuple[str, str] | None:
    """Extract `(scheme, raw_rest)` in O(len(scheme)) without projecting the full URI body."""
    colon_pos = -1
    for ch in _COLON_CHARS:
        idx = stripped.find(ch)
        if idx != -1 and (colon_pos == -1 or idx < colon_pos):
            colon_pos = idx
    if colon_pos <= 0:
        return None
    # Include trailing invisibles, non-whitespace controls, and combining/halfwidth marks after `:`.
    end_prefix = colon_pos + 1
    n = len(stripped)
    while end_prefix < n:
        ch = stripped[end_prefix]
        code = ord(ch)
        if code < 0x80:
            if (code < 0x20 and code not in (9, 10, 13)) or code == 0x7F:
                end_prefix += 1
                continue
            break
        cat = unicodedata.category(ch)
        if _is_invisible_codepoint(ch, cat) or _is_combining_or_halfwidth_mark(ch):
            end_prefix += 1
        else:
            break
    folded_prefix = _fold_str(stripped[:end_prefix])
    if not folded_prefix.endswith(":"):
        return None
    scheme = folded_prefix[:-1]
    if scheme not in _SUPPORTED_URI_SCHEMES:
        return None
    return (scheme, stripped[end_prefix:])


@lru_cache(maxsize=4096)
def _norm_uri_non_ascii_char(ch: str) -> tuple[str, bool]:
    cat = unicodedata.category(ch)
    if _is_invisible_codepoint(ch, cat) or _is_spacing_diacritic(ch, cat):
        return ("", False)
    if _is_combining_or_halfwidth_mark(ch):
        return (ch, True)
    return (_URI_DELIM_CONFUSABLE.get(ch, ch), False)


def _normalize_uri_delimiters(text: str) -> str:
    if not text:
        return ""
    if text.isascii():
        return text if text.isprintable() else _STRIP_ASCII_CTRL_RE.sub("", text)
    if len(text) >= 64:
        has_comb = False
        trans: dict[int, str] = {}
        for ch in set(text):
            code = ord(ch)
            if code < 0x80:
                if not (0x20 <= code <= 0x7E or code in (9, 10, 13)):
                    trans[code] = ""
            else:
                mapped, is_comb = _norm_uri_non_ascii_char(ch)
                if is_comb:
                    has_comb = True
                    break
                if mapped != ch:
                    trans[code] = mapped
        if not has_comb:
            return text.translate(trans) if trans else text
    out: list[str] = []
    for ch in text:
        code = ord(ch)
        if code < 0x80:
            if 0x20 <= code <= 0x7E or code in (9, 10, 13):
                out.append(ch)
            continue
        mapped, is_comb = _norm_uri_non_ascii_char(ch)
        if is_comb:
            # Strip combining/halfwidth marks attached to scheme `:` or structural delimiters
            # while preserving NFD combining marks on letters (e.g. `mu\u0308nchen.example.org`).
            if not out or out[-1] in _URI_STRUCT_DELIMS:
                continue
            out.append(mapped)
        elif mapped:
            out.append(mapped)
    return "".join(out)


def _parse_query_params(
    query: str,
    wanted_keys: frozenset[str] | None = None,
) -> tuple[int, list[tuple[str, str, str | None]]]:
    """Split a URI query string preserving raw `+` in `dec_v` and also computing an
    `application/x-www-form-urlencoded` `plus_v` (`+` -> space BEFORE percent-decoding,
    so `%2B` remains `+` while raw `+` becomes space) whenever `+` appears in raw `v`.

    Returns `(total_param_count, [(norm_k, dec_v, plus_v), ...])`.
    """
    total = 0
    params: list[tuple[str, str, str | None]] = []
    for pair in query.split("&"):
        if not pair:
            continue
        total += 1
        k, v = pair.split("=", 1) if "=" in pair else (pair, "")
        if k.isascii() and k.isprintable() and "%" not in k:
            norm_k = k.lower().strip()
        else:
            _, dec_k = _unquote_normalized_bounded(k, max_rounds=MAX_UNQUOTE_ROUNDS)
            norm_k = _fold_str(dec_k).strip()
        if wanted_keys is not None and norm_k not in wanted_keys:
            continue
        _, dec_v = _unquote_normalized_bounded(v, max_rounds=MAX_UNQUOTE_ROUNDS)
        plus_v: str | None = None
        if "+" in v:
            _, cand_plus = _unquote_normalized_bounded(
                v.replace("+", " "),
                max_rounds=MAX_UNQUOTE_ROUNDS,
            )
            if cand_plus != dec_v:
                plus_v = cand_plus
        params.append((norm_k, dec_v, plus_v))
    return (total, params)


def _valid_handle_body(token: str) -> str | None:
    body = token.strip().removeprefix("@").strip()
    if (
        not body
        or ".." in body
        or body.endswith(".")
        or _HANDLE_BODY_RE.fullmatch(body) is None
        or not any("a" <= c <= "z" or "0" <= c <= "9" for c in body)
    ):
        return None
    return body


def _add_phone_uri(
    strict: set[tuple[str, str]],
    loose: set[tuple[str, str]],
    target: str,
    e164_prefix: str,
    *,
    nat_prefix: str | None = None,
    assume_e164: bool = False,
    obf: bool = False,
) -> bool:
    """Parse phone target into `strict`/`loose`; return True iff any phone key was extracted."""
    pct_obf, decoded = _unquote_normalized_bounded(target, max_rounds=MAX_UNQUOTE_ROUNDS)
    p_s, p_l = parse_phone_keys(decoded)
    merged_l = set(p_l)
    stripped = _fold_str(decoded).strip()
    has_explicit_plus = stripped.startswith("+")
    if assume_e164 and stripped and not has_explicit_plus and not stripped.startswith("0"):
        merged_l |= parse_phone_keys("+" + stripped)[1]
    if not merged_l:
        return False

    loose |= merged_l
    pfx = nat_prefix if nat_prefix is not None else e164_prefix
    e164_vals = sorted(v for k, v in merged_l if k == "phone_e164")
    nat_vals = sorted(v for k, v in merged_l if k == "phone_nat")
    if e164_vals:
        loose.update(("uri", f"{e164_prefix}{v}") for v in e164_vals)
    if nat_vals:
        loose.update(("uri", f"{pfx}{v}") for v in nat_vals)

    # Never emit country-ambiguous or non-`+` strict E.164 URI keys (RFC 3966 requires `+`).
    has_strict_e164 = any(k == "phone_e164" for k, _ in p_s)
    allow_strict = (
        (not obf)
        and (not pct_obf)
        and bool(p_s)
        and (not assume_e164 or has_explicit_plus)
        and (not has_strict_e164 or has_explicit_plus)
    )
    if allow_strict:
        strict |= p_s
        if (s_e164 := sorted(v for k, v in p_s if k == "phone_e164")):
            strict.add(("uri", f"{e164_prefix}{s_e164[0]}"))
        elif (s_nat := sorted(v for k, v in p_s if k == "phone_nat")):
            strict.add(("uri", f"{pfx}{s_nat[0]}"))
    return True


def _add_handle_uri(
    strict: set[tuple[str, str]],
    loose: set[tuple[str, str]],
    raw_handle: str,
    uri_prefix: str,
    *,
    obf: bool = False,
    uri_override: str | None = None,
    reserved: frozenset[str] = frozenset(),
) -> bool:
    folded = _fold_str(raw_handle)
    trimmed = folded.strip()
    has_ws_pad = (folded != trimmed) or _has_edge_whitespace(raw_handle)
    has_leading_at = trimmed.startswith("@")
    candidate = trimmed.lstrip("@").strip() if has_leading_at else trimmed
    handle = _valid_handle_body(candidate)
    if handle is None or handle in reserved:
        return False
    keys = {("uri", uri_override or f"{uri_prefix}{handle}"), ("handle", handle)}
    loose |= keys
    if not obf and not has_leading_at and not has_ws_pad:
        strict |= keys
    return True


def _add_signal_fragment(
    strict: set[tuple[str, str]],
    loose: set[tuple[str, str]],
    frag: str,
    *,
    obf: bool,
) -> bool:
    pct_obf, dec_frag = _unquote_normalized_bounded(frag, max_rounds=MAX_UNQUOTE_ROUNDS)
    norm_frag = _normalize_uri_delimiters(dec_frag)
    has_sec_hash = "#" in norm_frag
    primary_frag = norm_frag.split("#", 1)[0]
    frag_obf = obf or pct_obf or has_sec_hash or (norm_frag != frag)

    folded_frag = _fold_str(primary_frag).strip()
    if folded_frag.startswith("p/"):
        raw_exact = primary_frag.startswith("p/") and not frag_obf
        raw_body = primary_frag[2:] if primary_frag.startswith("p/") else folded_frag[2:]
        has_extra = ("?" in raw_body) or ("/" in raw_body)
        clean_body = raw_body.split("?", 1)[0].split("/", 1)[0]
        return _add_phone_uri(
            strict,
            loose,
            clean_body,
            "https://signal.me/#p/+",
            assume_e164=True,
            obf=(frag_obf or not raw_exact or has_extra),
        )
    if folded_frag.startswith("u/"):
        raw_exact = primary_frag.startswith("u/") and not frag_obf
        raw_body = primary_frag[2:] if primary_frag.startswith("u/") else folded_frag[2:]
        has_extra = ("?" in raw_body) or ("/" in raw_body)
        clean_body = raw_body.split("?", 1)[0].split("/", 1)[0]
        return _add_handle_uri(
            strict,
            loose,
            clean_body,
            "https://signal.me/#u/",
            obf=(frag_obf or not raw_exact or has_extra),
        )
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
    has_extra = (
        norm_rest.startswith("//")
        or ("?" in norm_rest)
        or ("#" in norm_rest)
        or ("&" in norm_rest)
    )
    body = norm_rest.split("?", 1)[0].split("#", 1)[0].removeprefix("//")
    if scheme == "sms":
        body = body.split("&", 1)[0]
        raw_parts = body.split(",")
        has_empty = any(not has_visible_character(p) for p in raw_parts)
        recipients = [p.strip() for p in raw_parts if has_visible_character(p)]
    else:
        has_empty = "," in body
        recipients = [p.strip() for p in body.split(",") if has_visible_character(p)]

    multi = len(recipients) > 1 or has_empty
    for rcpt in recipients:
        has_semi = ";" in rcpt
        num_part, param_str = rcpt.split(";", 1) if has_semi else (rcpt, "")
        rcpt_obf = obf or has_extra or multi or has_semi
        _add_phone_uri(
            strict,
            loose,
            num_part,
            f"{scheme}:+",
            nat_prefix=f"{scheme}:",
            obf=rcpt_obf,
        )
        if param_str:
            _, dec_num = _unquote_normalized_bounded(num_part, max_rounds=MAX_UNQUOTE_ROUNDS)
            folded_num = _fold_str(dec_num).strip()
            if folded_num and len(folded_num) <= 128 and not folded_num.startswith("+"):
                seen_ctx: set[str] = set()
                seen_raw_pv: set[str] = set()
                for item in param_str.split(";"):
                    if "=" not in item:
                        continue
                    pk, pv = item.split("=", 1)
                    if pk.isascii() and pk.isprintable() and "%" not in pk:
                        norm_pk = pk.lower().strip()
                    else:
                        _, dec_pk = _unquote_normalized_bounded(pk, max_rounds=MAX_UNQUOTE_ROUNDS)
                        norm_pk = _fold_str(dec_pk).strip()
                    if norm_pk == "phone-context":
                        if pv in seen_raw_pv:
                            continue
                        seen_raw_pv.add(pv)
                        if pv.isascii() and pv.isprintable() and "%" not in pv:
                            ctx = pv.strip()
                        else:
                            _, dec_pv = _unquote_normalized_bounded(pv, max_rounds=MAX_UNQUOTE_ROUNDS)
                            ctx = _fold_str(dec_pv).strip()
                        if ctx.startswith("+") and len(ctx) <= 32 and ctx not in seen_ctx:
                            seen_ctx.add(ctx)
                            _add_phone_uri(
                                strict,
                                loose,
                                f"{ctx} {folded_num}",
                                f"{scheme}:+",
                                nat_prefix=f"{scheme}:",
                                obf=True,
                            )


def _decode_uri_host(raw_host: str) -> tuple[bool, str]:
    """Decode percent-encoded and Punycode URI hosts; return `(host_obf, folded_host)`."""
    pct_obf, unq_raw = _unquote_normalized_bounded(raw_host, max_rounds=MAX_UNQUOTE_ROUNDS)
    unq_h = unq_raw.strip()
    trailing_dot = unq_h.endswith(".")
    cleaned = unq_h.rstrip(".")
    idn_decoded = False
    if "xn--" in cleaned.lower():
        parts: list[str] = []
        for lbl in cleaned.split("."):
            u = _decode_idna_label(lbl)
            if u is not None:
                idn_decoded = True
                parts.append(u)
            else:
                parts.append(lbl)
        cleaned = ".".join(parts)
    folded_raw = _fold_str(cleaned).strip().rstrip(".")
    had_www = folded_raw.startswith("www.")
    folded = folded_raw.removeprefix("www.")
    return (pct_obf or trailing_dot or idn_decoded or had_www, folded)


def _split_mailto_parts(text: str) -> tuple[str, str, bool, bool]:
    """Split a `mailto:` body on the first unquoted `?` or `#` (quote- and escape-aware, O(N)).

    Returns `(raw_path, raw_query, has_unquoted_q, has_unquoted_h)`.
    If an opening quote is unclosed before EOF, falls back to the earliest `?`/`#`
    inside the unclosed tail so query/fragment splitting stays safe.
    """
    scan = text.translate(_DQUOTE_CONFUSABLE_TRANS)
    in_quote = False
    escaped = False
    quote_open_idx = -1
    q_idx = -1
    h_idx = -1
    for idx, ch in enumerate(scan):
        if escaped:
            escaped = False
            continue
        if in_quote:
            if ch == "\\":
                escaped = True
            elif ch == '"':
                in_quote = False
                quote_open_idx = -1
        else:
            if ch == '"':
                in_quote = True
                quote_open_idx = idx
            elif ch == "?" and q_idx == -1 and h_idx == -1:
                q_idx = idx
            elif ch == "#":
                h_idx = idx
                break
    if in_quote and quote_open_idx != -1 and q_idx == -1 and h_idx == -1:
        tail = scan[quote_open_idx:]
        tq = tail.find("?")
        th = tail.find("#")
        if th != -1 and (tq == -1 or th < tq):
            h_idx = quote_open_idx + th
        else:
            if tq != -1:
                q_idx = quote_open_idx + tq
            if th != -1:
                h_idx = quote_open_idx + th

    if q_idx != -1:
        raw_path = text[:q_idx]
        raw_query = text[q_idx + 1 : h_idx] if h_idx != -1 else text[q_idx + 1 :]
        return (raw_path, raw_query, True, h_idx != -1)
    if h_idx != -1:
        return (text[:h_idx], "", False, True)
    return (text, "", False, False)


_QUOTED_LOCAL_EMBED_SPLIT_RE = re.compile(r'[,;#"]')


def _extract_quoted_local_embedded_emails_loose(
    loose: set[tuple[str, str]],
    raw_local: str,
) -> None:
    """Scan the unquoted local-part prefix before `"@domain` split on `,`/`;`/`#`/`"`
    (plus whitespace sub-tokens when a segment contains `@`) for complete embedded `@`
    email addresses (zero false positives on `"alice,smith"@domain` / `"alice smith"@domain`)."""
    unescaped = _UNESCAPE_RE.sub(r"\1", raw_local)
    if "@" not in unescaped and "\uff20" not in unescaped and "\ufe6b" not in unescaped:
        return
    for raw_seg in _QUOTED_LOCAL_EMBED_SPLIT_RE.split(unescaped):
        seg = raw_seg.strip(" \t\r\n")
        if not has_visible_character(seg) or seg.startswith("@"):
            continue
        if "@" not in seg and "\uff20" not in seg and "\ufe6b" not in seg:
            continue
        _, seg_l = extract_email_keys(seg)
        for _, email in seg_l:
            loose.update((("email", email), ("uri", f"mailto:{email}")))
        if any(ch.isspace() for ch in seg):
            for tok in seg.split():
                if not has_visible_character(tok) or tok.startswith("@"):
                    continue
                if "@" not in tok and "\uff20" not in tok and "\ufe6b" not in tok:
                    continue
                _, tok_l = extract_email_keys(tok)
                for _, email in tok_l:
                    loose.update((("email", email), ("uri", f"mailto:{email}")))


def _extract_mailto_quote_subpieces_loose(
    loose: set[tuple[str, str]],
    piece: str,
) -> None:
    """Scan `"`-delimited sub-pieces of a `mailto:` piece in O(N), including embedded
    complete `@` addresses inside a `_QUOTED_EMAIL_RE` local-part."""
    if '"' not in piece:
        return
    qm = _QUOTED_EMAIL_RE.fullmatch(piece)
    if qm is not None:
        _extract_quoted_local_embedded_emails_loose(loose, qm.group(1))
        return
    for raw_sub in piece.split('"'):
        sub = raw_sub.strip()
        if not has_visible_character(sub) or sub.startswith("@"):
            continue
        if not (sub.isascii() and "@" not in sub and "at" not in sub.lower()):
            _, sub_l = extract_email_keys(sub)
            for _, email in sub_l:
                loose.update((("email", email), ("uri", f"mailto:{email}")))
        if "#" in sub:
            for hash_idx, raw_h in enumerate(sub.split("#")):
                part = raw_h.strip()
                if not has_visible_character(part) or part.startswith("@"):
                    continue
                if hash_idx == 0:
                    if not (part.isascii() and "@" not in part and "at" not in part.lower()):
                        _, part_l = extract_email_keys(part)
                        for _, email in part_l:
                            loose.update((("email", email), ("uri", f"mailto:{email}")))
                elif "@" in part or "\uff20" in part or "\ufe6b" in part:
                    _, part_l = extract_email_keys(part)
                    for _, email in part_l:
                        loose.update((("email", email), ("uri", f"mailto:{email}")))


def _extract_mailto_raw_delims_loose(
    loose: set[tuple[str, str]],
    token: str,
) -> None:
    """Loose-only raw `,`/`;` and embedded-`"` split for quote-containing `mailto:` tokens.

    Recovers recipients swallowed by quote-pairing desync (even or odd `"` counts)
    and complete embedded `@` addresses inside well-formed `\"local\"@domain` local-parts
    while skipping the trailing `tail\"@domain` fragment so legitimate quoted commas or
    semicolons never emit spurious tail addresses.
    """
    if '"' not in token:
        return
    qm = _QUOTED_EMAIL_RE.fullmatch(token)
    is_quoted_email = qm is not None
    if is_quoted_email:
        _extract_quoted_local_embedded_emails_loose(loose, qm.group(1))
    else:
        _extract_mailto_quote_subpieces_loose(loose, token)
    if "," not in token and ";" not in token:
        return
    raw_pieces = [p.strip() for p in _MAILTO_RAW_DELIM_RE.split(token) if has_visible_character(p)]
    if len(raw_pieces) <= 1:
        return
    if is_quoted_email:
        raw_pieces = raw_pieces[:-1]
    for piece in raw_pieces:
        if not (piece.isascii() and "@" not in piece and "at" not in piece.lower()):
            _, e_l = extract_email_keys(piece)
            for _, email in e_l:
                loose.update((("email", email), ("uri", f"mailto:{email}")))
        if not is_quoted_email:
            _extract_mailto_quote_subpieces_loose(loose, piece)


def _extract_mailto_raw_query_loose(
    loose: set[tuple[str, str]],
    norm_rest: str,
) -> None:
    """Loose-only O(N) scan across all `?`/`#`/`,`/`;` boundaries when `mailto:` carries quotes."""
    norm_rest_q = norm_rest.translate(_DQUOTE_CONFUSABLE_TRANS)
    if '"' not in norm_rest_q or ("?" not in norm_rest_q and "#" not in norm_rest_q):
        return

    def _add_mailto_piece(piece: str) -> None:
        if not has_visible_character(piece):
            return
        # Skip broken `tail"@domain` fragment of a well-formed quoted local-part
        # (e.g. `"alice?smith"@example.org`), while still scanning `"`-delimited
        # sub-pieces for every non-`_QUOTED_EMAIL_RE` piece carrying `"`.
        if not piece.startswith('"') and '"@' in piece:
            _extract_mailto_quote_subpieces_loose(loose, piece)
            return
        if not (piece.isascii() and "@" not in piece and "at" not in piece.lower()):
            _, e_l = extract_email_keys(piece)
            for _, email in e_l:
                loose.update((("email", email), ("uri", f"mailto:{email}")))
        _extract_mailto_quote_subpieces_loose(loose, piece)

    def _scan_raw_pieces(text_q: str) -> None:
        for raw_piece in _MAILTO_RAW_DELIM_RE.split(text_q):
            piece = raw_piece.strip()
            if not has_visible_character(piece):
                continue
            _add_mailto_piece(piece)
            if "#" in piece:
                _add_mailto_piece(piece.split("#", 1)[0].strip())

    q_segs = norm_rest_q.split("?")
    for idx, seg in enumerate(q_segs):
        if has_visible_character(seg) and (
            (not seg.isascii()) or ("@" in seg) or ("at" in seg.lower())
        ):
            _, dec_seg = _unquote_normalized_bounded(seg, max_rounds=MAX_UNQUOTE_ROUNDS)
            seg_q = (
                _normalize_uri_delimiters(dec_seg)
                .removeprefix("//")
                .translate(_DQUOTE_CONFUSABLE_TRANS)
            )
            _scan_raw_pieces(seg_q)
        if idx == 0 or "=" not in seg:
            continue
        _, q_params = _parse_query_params(seg, frozenset({"to", "cc", "bcc"}))
        for _, v, plus_v in q_params:
            for cand_v in (v, plus_v):
                if cand_v is None:
                    continue
                vq = cand_v.translate(_DQUOTE_CONFUSABLE_TRANS)
                for addr in (p.strip() for p in _split_unquoted(vq, ",") if has_visible_character(p)):
                    for sub in (s.strip() for s in _split_unquoted(addr, ";") if has_visible_character(s)):
                        _add_mailto_piece(sub)
                        if "#" in sub:
                            _add_mailto_piece(sub.split("#", 1)[0].strip())
                _scan_raw_pieces(vq)


def _extract_uri_keys_once(
    stripped: str,
    *,
    obf: bool,
    mailto_base_obf: bool | None = None,
) -> _KeyPair:
    split_res = _split_uri_scheme(stripped)
    if split_res is None:
        return _EMPTY_KEYS
    scheme, raw_rest = split_res
    norm_rest = _normalize_uri_delimiters(raw_rest)

    strict: set[tuple[str, str]] = set()
    loose: set[tuple[str, str]] = set()
    effective_obf = obf

    if scheme == "mailto":
        mailto_obf = (
            obf
            if mailto_base_obf is None
            else (
                mailto_base_obf
                or not stripped[:7].isascii()
                or stripped[:7].lower() != "mailto:"
                or raw_rest != stripped[7:]
                or norm_rest != raw_rest
            )
        )
        raw_path, raw_query, has_unquoted_q, has_unquoted_h = _split_mailto_parts(norm_rest)
        raw_path_q = raw_path.translate(_DQUOTE_CONFUSABLE_TRANS)
        if raw_path_q != raw_path:
            mailto_obf = True
        has_unquoted_semi_raw = len(_split_unquoted(raw_path_q, ";")) > 1
        has_extra = (
            norm_rest.startswith("//")
            or has_unquoted_q
            or has_unquoted_h
            or has_unquoted_semi_raw
        )
        _, dec_path = _unquote_normalized_bounded(raw_path, max_rounds=MAX_UNQUOTE_ROUNDS)
        path_raw = _normalize_uri_delimiters(dec_path).removeprefix("//")
        if path_raw != raw_path:
            mailto_obf = True
        path_raw_q = path_raw.translate(_DQUOTE_CONFUSABLE_TRANS)
        if path_raw_q != path_raw:
            mailto_obf = True
        effective_obf = mailto_obf
        has_angle = ("<" in norm_rest) or (">" in norm_rest) or ("<" in path_raw) or (">" in path_raw)
        raw_parts = _split_unquoted(path_raw_q, ",")
        has_empty_comma = (len(raw_parts) > 1) and any(not has_visible_character(p) for p in raw_parts)
        path_rcpts = [p.strip() for p in raw_parts if has_visible_character(p)]
        query_rcpts: list[str] = []
        if raw_query:
            _, q_params = _parse_query_params(raw_query, frozenset({"to", "cc", "bcc"}))
            for _, v, plus_v in q_params:
                vq = v.translate(_DQUOTE_CONFUSABLE_TRANS)
                query_rcpts.extend(
                    p.strip() for p in _split_unquoted(vq, ",") if has_visible_character(p)
                )
                if plus_v is not None:
                    pvq = plus_v.translate(_DQUOTE_CONFUSABLE_TRANS)
                    query_rcpts.extend(
                        p.strip() for p in _split_unquoted(pvq, ",") if has_visible_character(p)
                    )
        strict_ok = (
            (not mailto_obf)
            and (not has_extra)
            and (not has_angle)
            and (not has_empty_comma)
            and (len(path_rcpts) == 1)
            and (not query_rcpts)
        )
        for addr in path_rcpts:
            sub_raw = _split_unquoted(addr, ";")
            sub_addrs = [s.strip() for s in sub_raw if has_visible_character(s)]
            for sub in sub_addrs:
                e_s, e_l = extract_email_keys(sub)
                for _, email in e_l:
                    loose.update((("email", email), ("uri", f"mailto:{email}")))
                if strict_ok and len(sub_raw) == 1:
                    for _, email in e_s:
                        strict.update((("email", email), ("uri", f"mailto:{email}")))
                _extract_mailto_raw_delims_loose(loose, sub)
        for addr in query_rcpts:
            for sub in (s.strip() for s in _split_unquoted(addr, ";") if has_visible_character(s)):
                _, e_l = extract_email_keys(sub)
                for _, email in e_l:
                    loose.update((("email", email), ("uri", f"mailto:{email}")))
                _extract_mailto_raw_delims_loose(loose, sub)
        _extract_mailto_raw_query_loose(loose, norm_rest)

    elif scheme in ("tel", "sms"):
        _extract_tel_sms_recipients(strict, loose, scheme, norm_rest, obf=obf)

    elif scheme == "callto":
        _extract_tel_sms_recipients(strict, loose, "callto", norm_rest, obf=True)

    elif scheme == "skype":
        has_extra = (
            norm_rest.startswith("//")
            or ("?" in norm_rest)
            or ("#" in norm_rest)
            or (";" in norm_rest)
        )
        body = norm_rest.split("?", 1)[0].split("#", 1)[0].removeprefix("//")
        parts = body.split(";")
        sk_obf = obf or has_extra or len(parts) > 1
        for idx, part in enumerate(parts):
            pct_part, dec_part = _unquote_normalized_bounded(part, max_rounds=MAX_UNQUOTE_ROUNDS)
            decoded = _fold_str(dec_part).strip()
            part_obf = sk_obf or pct_part
            if not decoded:
                continue
            if idx > 0 and ("=" in decoded or decoded in _SKYPE_ACTIONS):
                continue
            if decoded.startswith("+"):
                _add_phone_uri(strict, loose, decoded, "skype:+", obf=part_obf)
            elif decoded.startswith("live:"):
                raw_after_live = decoded.removeprefix("live:")
                live_ws = _has_edge_whitespace(raw_after_live)
                trimmed_after_live = raw_after_live.strip()
                cid_cand = f"live:{trimmed_after_live}"
                if _SKYPE_LIVE_CID_LOOSE_RE.fullmatch(cid_cand) is not None:
                    keys = {("uri", f"skype:{cid_cand}"), ("handle", cid_cand)}
                    loose |= keys
                    if (
                        not part_obf
                        and not live_ws
                        and _SKYPE_LIVE_CID_STRICT_RE.fullmatch(cid_cand) is not None
                    ):
                        strict |= keys
                else:
                    _add_handle_uri(
                        strict,
                        loose,
                        raw_after_live,
                        "skype:live:",
                        obf=(part_obf or live_ws),
                    )
            else:
                _add_handle_uri(strict, loose, decoded, "skype:", obf=part_obf)

    elif scheme == "tg":
        if (parsed := _safe_urlsplit(f"tg:{norm_rest}")) is not None:
            total_params, id_params = _parse_query_params(
                parsed.query, frozenset({"domain", "phone", "id", "user_id"}),
            )
            action_ok = (
                (parsed.netloc.lower() in ("resolve", "user", "openmessage") and parsed.path in ("", "/"))
                or (not parsed.netloc and parsed.path.lower() in ("resolve", "user", "openmessage"))
            )
            tg_obf = (
                obf
                or _has_authority_obfuscation(parsed, scheme="tg")
                or (not action_ok)
                or ("#" in norm_rest)
                or ("&" in parsed.query)
                or total_params != 1
                or len(id_params) != 1
            )
            for k, v, plus_v in id_params:
                if k == "domain":
                    _add_handle_uri(
                        strict,
                        loose,
                        v,
                        "https://t.me/",
                        obf=tg_obf,
                        reserved=_TG_RESERVED,
                    )
                    if plus_v is not None:
                        _add_handle_uri(
                            strict,
                            loose,
                            plus_v,
                            "https://t.me/",
                            obf=True,
                            reserved=_TG_RESERVED,
                        )
                elif k == "phone":
                    _add_phone_uri(
                        strict,
                        loose,
                        v,
                        "https://t.me/+",
                        assume_e164=True,
                        obf=tg_obf,
                    )
                    if plus_v is not None:
                        _add_phone_uri(
                            strict,
                            loose,
                            plus_v,
                            "https://t.me/+",
                            assume_e164=True,
                            obf=True,
                        )
                elif k in ("id", "user_id"):
                    uid = _fold_str(v).strip()
                    if 1 <= len(uid) <= _MAX_TG_UID_DIGITS and all("0" <= c <= "9" for c in uid):
                        loose.add(("uri", f"tg:id:{uid}"))
                        if not tg_obf and not _has_edge_whitespace(v) and all("0" <= c <= "9" for c in v):
                            strict.add(("uri", f"tg:id:{uid}"))
                    if plus_v is not None:
                        p_uid = _fold_str(plus_v).strip()
                        if 1 <= len(p_uid) <= _MAX_TG_UID_DIGITS and all("0" <= c <= "9" for c in p_uid):
                            loose.add(("uri", f"tg:id:{p_uid}"))

    elif scheme == "viber":
        if (parsed := _safe_urlsplit(f"viber:{norm_rest}")) is not None:
            total_params, id_params = _parse_query_params(
                parsed.query, frozenset({"number", "chaturi"}),
            )
            action_ok = (
                parsed.netloc.lower() in ("chat", "add", "contact", "pa")
                and parsed.path in ("", "/")
            )
            viber_obf = (
                obf
                or _has_authority_obfuscation(parsed, scheme="viber")
                or (not action_ok)
                or ("#" in norm_rest)
                or ("&" in parsed.query)
                or total_params != 1
                or len(id_params) != 1
            )
            for k, v, plus_v in id_params:
                if k == "number":
                    _add_phone_uri(
                        strict,
                        loose,
                        v,
                        "viber:+",
                        assume_e164=True,
                        obf=viber_obf,
                    )
                    if plus_v is not None:
                        _add_phone_uri(
                            strict,
                            loose,
                            plus_v,
                            "viber:+",
                            assume_e164=True,
                            obf=True,
                        )
                elif k == "chaturi":
                    _add_handle_uri(strict, loose, v, "viber:", obf=viber_obf)
                    if plus_v is not None:
                        _add_handle_uri(strict, loose, plus_v, "viber:", obf=True)

    elif scheme == "signal":
        if (parsed := _safe_urlsplit(f"signal:{norm_rest}")) is not None:
            base_sig_obf = (
                obf
                or _has_authority_obfuscation(parsed, scheme="signal")
                or ("?" in norm_rest.split("#", 1)[0])
            )
            path_target = _strip_uri_target(norm_rest)
            netloc_low = parsed.netloc.lower()
            is_signal_me_host_any = netloc_low in ("signal.me", "www.signal.me") and parsed.path in ("", "/")
            is_signal_me_host_strict = netloc_low == "signal.me" and parsed.path in ("", "/")
            is_bare_signal_frag = (not norm_rest.startswith("//")) and (not parsed.netloc) and (not parsed.path)
            has_path_target = bool(path_target) and not is_signal_me_host_any
            has_frag = bool(parsed.fragment)
            has_hash = "#" in norm_rest
            multi = has_path_target and has_frag
            frag_ok = False
            if has_frag:
                frag_strict_ok = (
                    (not base_sig_obf)
                    and (not multi)
                    and (is_signal_me_host_strict or is_bare_signal_frag)
                )
                frag_ok = _add_signal_fragment(
                    strict,
                    loose,
                    parsed.fragment,
                    obf=(not frag_strict_ok),
                )
            # Also recover encoded `#u/...` or `#p/...` inside path even when a secondary `#extra` exists.
            if parsed.path:
                _, dec_path = _unquote_normalized_bounded(parsed.path, max_rounds=MAX_UNQUOTE_ROUNDS)
                norm_dec_path = _normalize_uri_delimiters(dec_path)
                if "#" in norm_dec_path:
                    path_frag = norm_dec_path.split("#", 1)[1]
                    if _add_signal_fragment(strict, loose, path_frag, obf=True):
                        frag_ok = True
                        strict.clear()
            if has_path_target:
                path_strict_ok = (
                    (not base_sig_obf)
                    and (not has_hash)
                    and (not norm_rest.startswith("//"))
                )
                _add_phone_uri(
                    strict,
                    loose,
                    path_target,
                    "signal:+",
                    assume_e164=True,
                    obf=(not path_strict_ok),
                )
            if multi or (has_frag and not frag_ok):
                strict.clear()

    elif scheme == "whatsapp":
        if (parsed := _safe_urlsplit(f"whatsapp:{norm_rest}")) is not None:
            total_params, q_pairs = _parse_query_params(parsed.query, frozenset({"phone"}))
            is_send_host = parsed.netloc.lower() == "send" and parsed.path in ("", "/")
            path_target = _strip_uri_target(norm_rest)
            has_path_phone = bool(path_target) and not is_send_host
            base_wa_obf = (
                obf
                or _has_authority_obfuscation(parsed, scheme="whatsapp")
                or ("#" in norm_rest)
            )
            multi = (len(q_pairs) > 1) or (has_path_phone and bool(q_pairs))
            if q_pairs:
                q_strict_ok = (
                    (not base_wa_obf)
                    and (not multi)
                    and is_send_host
                    and ("&" not in parsed.query)
                    and total_params == 1
                )
                for _, target, plus_target in q_pairs:
                    _add_phone_uri(
                        strict,
                        loose,
                        target,
                        "https://wa.me/",
                        assume_e164=True,
                        obf=(not q_strict_ok),
                    )
                    if plus_target is not None:
                        _add_phone_uri(
                            strict,
                            loose,
                            plus_target,
                            "https://wa.me/",
                            assume_e164=True,
                            obf=True,
                        )
            if has_path_phone:
                p_strict_ok = (
                    (not base_wa_obf)
                    and ("?" not in norm_rest)
                    and (not norm_rest.startswith("//"))
                )
                _add_phone_uri(
                    strict,
                    loose,
                    path_target,
                    "https://wa.me/",
                    assume_e164=True,
                    obf=(not p_strict_ok),
                )
            if multi:
                strict.clear()

    elif scheme in ("http", "https"):
        # WHATWG URL parser treats '\' as '/' before '?' or '#' in special schemes (http/https).
        q_idx = norm_rest.find("?")
        h_idx = norm_rest.find("#")
        split_at = min((i for i in (q_idx, h_idx) if i != -1), default=len(norm_rest))
        prefix_part = norm_rest[:split_at]
        has_backslash = "\\" in prefix_part
        if has_backslash:
            norm_rest = prefix_part.replace("\\", "/") + norm_rest[split_at:]
        if (parsed := _safe_urlsplit(f"{scheme}:{norm_rest}")) is not None:
            raw_host = parsed.hostname or ""
            if raw_host and not parsed.netloc.isascii():
                hostport = parsed.netloc.rsplit("@", 1)[-1]
                if not hostport.startswith("["):
                    raw_host = hostport.rsplit(":", 1)[0] if ":" in hostport else hostport
            host_dec_obf, host = _decode_uri_host(raw_host.strip())
            host_obf = (
                obf
                or has_backslash
                or _has_authority_obfuscation(parsed, scheme=scheme)
                or host_dec_obf
            )
            segs = [seg for seg in parsed.path.split("/") if seg]
            if host in ("t.me", "telegram.me") and segs:
                _, dec_seg0 = _unquote_normalized_bounded(segs[0], max_rounds=MAX_UNQUOTE_ROUNDS)
                seg0 = _fold_str(dec_seg0).strip()
                is_channel_s = seg0 == "s" and len(segs) >= 2
                seg = segs[1] if is_channel_s else segs[0]
                exact_path = (
                    parsed.path == f"/s/{segs[1]}"
                    if is_channel_s
                    else parsed.path == f"/{segs[0]}"
                )
                tg_obf = (
                    host_obf
                    or (not exact_path)
                    or ("?" in norm_rest)
                    or ("#" in norm_rest)
                )
                _, dec_seg = _unquote_normalized_bounded(seg, max_rounds=MAX_UNQUOTE_ROUNDS)
                decoded_seg = _fold_str(dec_seg).strip()
                if decoded_seg.startswith("+"):
                    _add_phone_uri(strict, loose, decoded_seg, "https://t.me/+", obf=tg_obf)
                else:
                    _add_handle_uri(
                        strict,
                        loose,
                        decoded_seg,
                        "https://t.me/",
                        obf=tg_obf,
                        reserved=_TG_RESERVED,
                    )
            elif host == "wa.me" and segs:
                exact_path = parsed.path == f"/{segs[0]}"
                wa_obf = (
                    host_obf
                    or (not exact_path)
                    or ("?" in norm_rest)
                    or ("#" in norm_rest)
                )
                _add_phone_uri(
                    strict,
                    loose,
                    segs[0],
                    "https://wa.me/",
                    assume_e164=True,
                    obf=wa_obf,
                )
            elif host in ("api.whatsapp.com", "web.whatsapp.com"):
                total_params, q_pairs = _parse_query_params(parsed.query, frozenset({"phone"}))
                path_ok = parsed.path in ("/send", "/send/")
                wa_obf = (
                    host_obf
                    or (host != "api.whatsapp.com")
                    or (not path_ok)
                    or ("#" in norm_rest)
                    or ("&" in parsed.query)
                    or total_params != 1
                    or len(q_pairs) != 1
                )
                for _, v, plus_v in q_pairs:
                    _add_phone_uri(
                        strict,
                        loose,
                        v,
                        "https://wa.me/",
                        assume_e164=True,
                        obf=wa_obf,
                    )
                    if plus_v is not None:
                        _add_phone_uri(
                            strict,
                            loose,
                            plus_v,
                            "https://wa.me/",
                            assume_e164=True,
                            obf=True,
                        )
            elif host == "signal.me":
                sig_obf = (
                    host_obf
                    or (parsed.path not in ("", "/"))
                    or ("?" in norm_rest.split("#", 1)[0])
                )
                if parsed.fragment:
                    _add_signal_fragment(strict, loose, parsed.fragment, obf=sig_obf)
                # Always check encoded `#u/...` / `#p/...` in path even when `#extra` fragment exists.
                if parsed.path:
                    _, dec_path = _unquote_normalized_bounded(parsed.path, max_rounds=MAX_UNQUOTE_ROUNDS)
                    norm_dec_path = _normalize_uri_delimiters(dec_path)
                    if "#" in norm_dec_path:
                        path_frag = norm_dec_path.split("#", 1)[1]
                        _add_signal_fragment(strict, loose, path_frag, obf=True)

    if effective_obf:
        strict.clear()
    loose |= strict
    return (frozenset(strict), frozenset(loose))


def _extract_uri_loose_variants(candidate: str, seen: set[str]) -> set[tuple[str, str]]:
    """Run loose-only URI extraction plus percent-decoded variants on `candidate`."""
    out: set[tuple[str, str]] = set()
    if not candidate or candidate in seen:
        return out
    seen.add(candidate)
    pct_norm_obf, norm_c = _normalize_percent_round(candidate)
    if norm_c and norm_c not in seen:
        seen.add(norm_c)
        out |= _extract_uri_keys_once(norm_c, obf=True)[1]
    elif norm_c == candidate:
        out |= _extract_uri_keys_once(candidate, obf=True)[1]
    if pct_norm_obf or has_percent_encoding(norm_c) or any(ch in _HASH_CONFUSABLE for ch in candidate):
        for preserve_hash in (False, True):
            _, unq = _unquote_normalized_bounded(
                candidate,
                max_rounds=MAX_UNQUOTE_ROUNDS,
                preserve_hash=preserve_hash,
            )
            unq = unq.strip()
            if unq and unq not in seen:
                seen.add(unq)
                out |= _extract_uri_keys_once(unq, obf=True)[1]
                if any(ws in unq for ws in ("\t", "\n", "\r")):
                    cleaned = unq.translate(_URL_ASCII_WS_TRANS).strip()
                    if cleaned and cleaned not in seen:
                        seen.add(cleaned)
                        out |= _extract_uri_keys_once(cleaned, obf=True)[1]
    return out


def extract_uri_keys(raw: object) -> _KeyPair:
    """Extract canonical URI keys plus underlying email/phone/handle keys."""
    raw_s = _validate_exact_str(raw, label="uri")
    stripped = raw_s.strip()
    if not stripped:
        return _EMPTY_KEYS
    pct_norm_obf, norm_s = _normalize_percent_round(stripped)
    pct = has_percent_encoding(norm_s)
    non_ascii = not stripped.isascii()
    has_hash_confusable = non_ascii and any(ch in stripped for ch in _HASH_CONFUSABLE)
    has_uri_confusable = non_ascii and (_URI_DELIM_CONFUSABLE_RE.search(stripped) is not None)
    has_ws = _WS_RE.search(stripped) is not None
    is_mailto_cand = stripped[:7].isascii() and stripped[:7].lower() == "mailto:"
    base_uri_obf = (
        pct
        or pct_norm_obf
        or has_uri_confusable
        or has_ws
        or (is_mailto_cand and _has_control_or_invisible(raw_s))
    )
    obf = base_uri_obf or _has_obfuscation(raw_s)

    strict, loose_fs = _extract_uri_keys_once(
        norm_s,
        obf=obf,
        mailto_base_obf=(base_uri_obf if is_mailto_cand else None),
    )
    loose: set[tuple[str, str]] = set(loose_fs)
    seen: set[str] = {norm_s}

    if pct or pct_norm_obf or has_hash_confusable:
        strict = frozenset()
        for preserve_hash in (False, True):
            _, unq = _unquote_normalized_bounded(
                stripped,
                max_rounds=MAX_UNQUOTE_ROUNDS,
                preserve_hash=preserve_hash,
            )
            unq = unq.strip()
            if unq and unq not in seen:
                seen.add(unq)
                loose |= _extract_uri_keys_once(unq, obf=True)[1]
            if unq and any(ws in unq for ws in ("\t", "\n", "\r")):
                cleaned = unq.translate(_URL_ASCII_WS_TRANS).strip()
                if cleaned and cleaned not in seen:
                    seen.add(cleaned)
                    loose |= _extract_uri_keys_once(cleaned, obf=True)[1]

    # WHATWG URL standard strips ASCII TAB/LF/CR anywhere in a URL (loose-only pass).
    if any(ws in stripped for ws in ("\t", "\n", "\r")):
        strict = frozenset()
        no_tnr = stripped.translate(_URL_ASCII_WS_TRANS).strip()
        loose |= _extract_uri_loose_variants(no_tnr, seen)

    loose |= strict
    return (strict, frozenset(loose))


# ---------------------------------------------------------------------------
# UUID, handle, and combined identity key extractors
# ---------------------------------------------------------------------------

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
        tail = s[12:]
        if _has_edge_whitespace(tail):
            obf = True
        s = tail.strip()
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
    after_at = s[1:]
    if _has_edge_whitespace(after_at):
        obf = True
    body = _valid_handle_body(after_at)
    if body is None:
        return _EMPTY_KEYS
    keys = frozenset({("handle", body)})
    return (frozenset() if obf else keys, keys)


def extract_identity_keys(raw: object) -> _KeyPair:
    """Extract combined `(strict_keys, loose_keys)` across all identity kinds."""
    raw_s = _validate_exact_str(raw, label="identity")
    strict: set[tuple[str, str]] = set()
    loose: set[tuple[str, str]] = set()
    for extractor in (
        extract_uri_keys,
        extract_email_keys,
        extract_uuid_keys,
        extract_handle_keys,
        parse_phone_keys,
    ):
        e_s, e_l = extractor(raw_s)
        strict |= e_s
        loose |= e_l
    loose |= strict
    return (frozenset(strict), frozenset(loose))
