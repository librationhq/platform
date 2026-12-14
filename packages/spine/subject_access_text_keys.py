"""Core text projection, closed marker policy, bounded percent-decoding, and
identity key container (PR-504b-1a, part 1a of the #504b text redactor).

Pure Python standard library only; zero imports from `subject_access_core`,
zero database access, zero walled paths. Provides:
  1. Closed redaction marker validation (`validate_redaction_marker`).
  2. Single-pass linear O(N) visual-homoglyph text projection with monotonic
     source-span mapping and idempotent Unicode folding (`ProjectedText`,
     `project_text`, `fold_text`).
  3. Bounded RFC 3986 `%XX` percent-encoding detection and decoding
     (`has_percent_encoding`, `unquote_bounded`).
  4. Frozen `IdentityKeySet` container enforcing `strict_keys <= loose_keys`
     with exact-type `(kind, value)` validation.
"""
from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from functools import lru_cache
import re
import unicodedata
import urllib.parse

__all__ = [
    "DEFAULT_REDACTION_MARKER",
    "MAX_TEXT_BYTES",
    "MAX_UNQUOTE_ROUNDS",
    "IdentityKeySet",
    "ProjectedText",
    "fold_text",
    "has_percent_encoding",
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
        if code >= 0x80 and _is_invisible_codepoint(ch, unicodedata.category(ch)):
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
