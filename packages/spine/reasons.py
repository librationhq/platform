"""One predicate for "a reason must contain a character a human can see".

**THE COVENANT POINT THIS DEFENDS.** D-078 called the typed reason a
*"covenant point, not a validation nicety"*: every grave act in this system
— signing a notice, refusing one, withdrawing one, ending one, freezing a
campus, putting a destroyed report back, correcting the record — is sealed
with a NAMED HUMAN and their REASON, into tables that forbid repair. The
reason is the only thing a later reader has when they ask why. An act whose
reason is blank is a signature with nothing above it.

**THE DEFEAT, DRIVEN RATHER THAN PREDICTED (2026-08-19).** Every guard in
this repo spelled that law `if not reason.strip():` on the server and
`reason.trim().length > 0` in the console, and BOTH pass a zero-width
character. Against the tree at `bc8f690`, eight console route paths were
driven with `reason` set to one invisible character each:

    route          ZWSP U+200B  ZWJ U+200D  BOM U+FEFF   U+3000  "  "
    readmit        404          404         404          422     422
    withdraw       404          404         404          422     422
    approve        404          404         404          422     422
    reject         404          404         404          422     422
    resolve        404          404         404          422     422
    freeze         200          409         409          422     422
    freeze/lift    200          409         409          422     422
    correction     404          404         404          422     422

24 route×character pairs walked past the guard. The 404s are the bogus id
the driver used — the REASON was accepted, and only the id refused. The
`200` is not a bogus anything: **the gravest switch in the product was
thrown, and this campus really stopped sending, on a reason that renders as
nothing at all.** The two 409s behind it are `0083` answering "this switch
is already where you are putting it" — the proof the first one took.

`.strip()` and `.trim()` are whitespace operations, and U+200B / U+200D /
U+FEFF are not whitespace: they are Unicode FORMAT characters (category
`Cf`). The separator-class invisibles (U+3000, U+00A0) were already refused,
which is why the hole read as closed for as long as it did.

**THE ANSWER IS THE UNICODE DATABASE'S OWN, NOT A DENYLIST.** A list of
"characters to also strip" is a guard that is exactly as current as the last
person who remembered to extend it. `str.isprintable()` is defined against
the character database itself — false for every character in the `Other`
(`C*`) and `Separator` (`Z*`) classes, ASCII space excepted — so the
predicate below asks the question the law actually asks and inherits every
future addition to those classes for free.

**IT IS A PREDICATE, NOT A RAISER, AND THAT IS THE POINT.** Each of the
call sites carries its OWN refusal sentence — the covenant's words for that
act, in the founder's register ("an approval with no reason is a signature
with nothing above it", "a refusal nobody can explain is one nobody can
appeal"). A shared function that raised would have to carry ONE sentence and
would delete the other twelve. So this returns a bool and every site keeps
its own words; only the TEST changes.

**IT NEVER REWRITES THE OPERATOR'S WORDS.** It reads and returns a bool. A
reason that is visible-plus-invisible (`"repair done​"`) is ACCEPTED
and stored byte-for-byte as the operator typed it. Refuse or accept, never
silently mutate: a guard that quietly deleted characters out of a sentence
about to be sealed would be the same false record by a politer route.

**THE CLIENT MIRRORS THIS, AND THE MIRROR IS MEASURED.**
`web/src/console/reason.ts` spells the same predicate as
`/[^\\p{C}\\p{Z}]/u` — the complement of `Other` ∪ `Separator`, which is
this function's definition transliterated. Driven across all 1,112,064
non-surrogate code points, the two agree everywhere except 4,803 characters
ASSIGNED in Unicode 17 (Node's ICU) and still UNASSIGNED in Unicode 16
(this Python's `unicodedata`, 16.0.0). **Every one of those 4,803 is in the
fail-safe direction — the console arms, the server refuses — and there are
ZERO in the direction that would block a lawful operator.** The residual is
version skew between two runtimes' character databases, not a difference of
opinion between two predicates, and no spelling of either one removes it.

**A LONE COMBINING MARK PASSES** (U+0301 alone is category `Mn`, printable,
not space). It renders as a stray accent — something a human CAN see — so
that is the honest answer rather than a hole, and it is named here so a
later reader does not have to re-derive it.

**WHAT THIS DOES NOT COVER, SAID PLAINLY.** Two act-level guards in the
same class still spell the old test, because they live in files held by
another arc on this tree and an unrelated cure does not get to edit them:
`notify/compose.py::record_approval` and `notify/confession.py`'s C1b
reason. Both sit BEHIND a cured route (`/notices/{id}/approve` and
`/cards/{id}/corrections` respectively), so no daylight caller reaches them
with an invisible reason today; a non-route caller still can. Flagged, not
designed around.
— RETIRED 2026-08-20 (the visibility-belt arc; marked, never deleted): the
two named guards were converted in that arc's own diff, so this paragraph
describes a state that no longer exists; kept as the record of when the
gap was open.
"""
from __future__ import annotations

import re
import uuid


#: Store half (0107 clause (1), Unicode 16.0): every character in Unicode
#: `Other` (C*: Cc, Cf, Cs, Co) and `Separator` (Z*: Zs, Zl, Zp), matching
#: `db/migrations/0107_a_stated_line_must_be_visible.sql` clause (1) byte for
#: byte. Passed to PostgreSQL `regexp_replace(col, %s, '', 'g') <> ''` when a
#: SQL filter must match `has_visible_character` without 0107/0109 clause (2)'s
#: single-line restriction (report bodies may lawfully contain newlines).
SQL_INVISIBLE_CHARS_REGEX = (
    r"[\u0000-\u0020\u007F-\u00A0\u00AD\u0600-\u0605\u061C\u06DD\u070F"
    r"\u0890-\u0891\u08E2\u1680\u180E\u2000-\u200F\u2028-\u202F"
    r"\u205F-\u2064\u2066-\u206F\u3000\uE000-\uF8FF\uFEFF\uFFF9-\uFFFB"
    r"\U000110BD\U000110CD\U00013430-\U0001343F\U0001BCA0-\U0001BCA3"
    r"\U0001D173-\U0001D17A\U000E0001\U000E0020-\U000E007F"
    r"\U000F0000-\U000FFFFD\U00100000-\U0010FFFD]"
)

#: Store half (0107 clause (2), as replaced by 0109): C0 + DEL + C1 +
#: LINE/PARAGRAPH SEPARATOR + the nine bidi embedding/override/isolate controls
#: (`U+202A-U+202E`, `U+2066-U+2069`). Shared between `console_api._CONTROL`,
#: `require_visible_single_line`, and `spine.is_visible_text` clause (2).
SINGLE_LINE_CONTROL_RE = re.compile(
    r"[\x00-\x1f\x7f-\x9f\u2028\u2029\u202a-\u202e\u2066-\u2069]"
)

#: Store half (0109 clause (2)) plus lone UTF-16 surrogates (`\ud800-\udfff`,
#: category `Cs`, unencodable in UTF-8/PostgreSQL): C0 controls (`\x00-\x1f`),
#: DEL + C1 controls (`\x7f-\x9f`), LINE/PARAGRAPH SEPARATOR (`\u2028-\u2029`),
#: and the nine Unicode bidi embedding/override/isolate controls
#: (`\u202A-\u202E`, `\u2066-\u2069`). Matches
#: `db/migrations/0109_a_stated_line_may_not_reverse_itself.sql` clause (2)
#: byte for byte for every valid Unicode scalar, while also refusing lone
#: surrogates before any database write. Bidi MARKS (`\u200E`, `\u200F`,
#: `\u061C`) are intentionally excluded because they reorder no run.
FORBIDDEN_SINGLE_LINE_CHARS_RE = re.compile(
    r"[\x00-\x1f\x7f-\x9f\u2028\u2029\u202a-\u202e\u2066-\u2069\ud800-\udfff]"
)

#: PostgreSQL-accepted UUID input forms: standard hyphenated, unhyphenated
#: 32-hex, or `{braced}` hyphenated/32-hex. Rejects RFC-4122 `urn:uuid:`
#: prefixes (which PostgreSQL `uuid_in` refuses), malformed strings, and
#: trailing newlines (matched via `.fullmatch()`).
_PG_UUID_RE = re.compile(
    r"(?:\{[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\}"
    r"|\{[0-9a-fA-F]{32}\}"
    r"|[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}"
    r"|[0-9a-fA-F]{32})",
    re.ASCII,
)

#: Strict canonical lowercase hyphenated RFC-4122 UUID text (`8-4-4-4-12`).
_STRICT_UUID_RE = re.compile(
    r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}",
    re.ASCII,
)


def has_visible_character(reason: str | None) -> bool:
    """True when `reason` is an exact `str` containing at least one character
    a human can see.

    Empty, `None`, non-`str` (including `str` subclasses), whitespace-only,
    and invisible-only (zero-width space, zero-width joiner, byte-order mark,
    and every other `Other`/`Separator` character) are all False — they are
    the absence of a reason wearing the shape of one. The value itself is
    never touched.
    """
    if type(reason) is not str:
        return False
    return any(c.isprintable() and not c.isspace() for c in reason)


def is_visible_single_line(text: str | None) -> bool:
    """True when `text` satisfies 0107 clause (1) AND 0109 clause (2):
    exact `str` containing at least one visible character
    (`has_visible_character`) and carrying no control character,
    line/paragraph separator, Unicode bidi override/embedding/isolate
    control, or lone UTF-16 surrogate. The value itself is never rewritten.
    """
    if type(text) is not str:
        return False
    return (has_visible_character(text)
            and FORBIDDEN_SINGLE_LINE_CHARS_RE.search(text) is None)


def require_visible_single_line(
    text: str | None,
    *,
    empty_message: str | None = None,
    field: str | None = None,
    field_name: str | None = None,
) -> str:
    """Enforce 0107 clause (1) + 0109 clause (2) on a single-line operator
    field before any database write:
    1. Exact ``str`` (refuses ``None``, ``int``, ``list``, ``bytes``, ``str``
       subclasses);
    2. Contains at least one visible character (``has_visible_character``);
    3. Contains no C0/C1/DEL controls (including NUL, ``\\t``, ``\\n``, ``\\r``,
       ANSI ``\\x1b``), Unicode line/paragraph separators (``U+2028-U+2029``),
       0109 bidi controls (``U+202A-U+202E``, ``U+2066-U+2069``), or lone
       UTF-16 surrogates (``U+D800-U+DFFF``).

    Raises `ValueError(empty_message)` when blank/invisible (preserving each
    call site's covenant refusal sentence) and raises `ValueError` naming
    `field`/`field_name` when forbidden characters are present. Returns `text`
    unchanged — never silently mutates the caller's words.
    """
    label = (
        field if field is not None
        else (field_name if field_name is not None else "stated line")
    )
    if type(text) is not str:
        raise ValueError(
            empty_message
            or f"{label} must be a non-empty plain-text string")
    if not has_visible_character(text):
        raise ValueError(
            empty_message
            or f"{label} must contain at least one visible character")
    if FORBIDDEN_SINGLE_LINE_CHARS_RE.search(text) is not None:
        raise ValueError(
            f"{label} must be one line of plain text — control characters, "
            "line/paragraph separators, bidi overrides, and lone surrogates "
            "are refused (0107/0109)")
    return text


def _canonical_uuid_obj(value: uuid.UUID) -> str | None:
    """Format an exact `uuid.UUID` instance to canonical lowercase RFC-4122
    text, returning `None` if its internal state was tampered out of range."""
    raw_int = getattr(value, "int", None)
    if type(raw_int) is not int or not (0 <= raw_int < (1 << 128)):
        return None
    try:
        canonical = uuid.UUID.__str__(value)
    except (OverflowError, TypeError, ValueError):
        return None
    if type(canonical) is not str or _STRICT_UUID_RE.fullmatch(canonical) is None:
        return None
    return canonical


def require_canonical_uuid(value: object, *, field: str = "id") -> str:
    """Validate a caller-supplied PostgreSQL UUID input (exact `uuid.UUID` or
    exact `str` in hyphenated, 32-hex, or braced form) and return canonical
    lowercase hyphenated RFC-4122 text.

    Raises `ValueError` (naming only `field` and `type(value).__name__`,
    never reflecting raw untrusted input) before any SQL when `value` is
    malformed, uses a non-PostgreSQL `urn:uuid:` prefix, carries
    whitespace/newlines, is a `uuid.UUID`/`str` subclass, or is not a
    `uuid.UUID`/`str`.
    """
    if type(value) is uuid.UUID:
        canonical = _canonical_uuid_obj(value)
        if canonical is not None:
            return canonical
    elif type(value) is str and _PG_UUID_RE.fullmatch(value) is not None:
        canonical = str(uuid.UUID(value))
        if _STRICT_UUID_RE.fullmatch(canonical) is not None:
            return canonical
    raise ValueError(
        f"{field} must be a valid UUID (hyphenated, 32-hex, or braced), "
        f"got {type(value).__name__}")


def normalize_db_uuid(value: object) -> str:
    """Canonicalize a database-returned UUID value; preserves exact plain
    non-whitespace printable single-line mock sentinel strings returned by
    offline cursor stubs while refusing `None`, subclasses (`uuid.UUID`/`str`
    subclasses), non-UUID objects, and blank/control/format/whitespace/
    `urn:uuid:` strings with `ValueError` (never reflecting raw input)."""
    if type(value) is uuid.UUID:
        canonical = _canonical_uuid_obj(value)
        if canonical is None:
            raise ValueError(
                "database UUID value must be a valid UUID, "
                f"got {type(value).__name__}")
        return canonical
    if type(value) is str:
        if _PG_UUID_RE.fullmatch(value) is not None:
            canonical = str(uuid.UUID(value))
            if _STRICT_UUID_RE.fullmatch(canonical) is None:
                raise ValueError(
                    "database UUID value must be a valid UUID, "
                    f"got {type(value).__name__}")
            return canonical
        if (bool(value)
                and all(c.isprintable() and not c.isspace() for c in value)
                and FORBIDDEN_SINGLE_LINE_CHARS_RE.search(value) is None
                and not value.lower().startswith("urn:uuid:")):
            return value
        raise ValueError(
            "database UUID value must be a valid UUID or printable "
            "non-whitespace mock sentinel, got str")
    raise ValueError(
        "database UUID value must be uuid.UUID or str, "
        f"got {type(value).__name__}")
