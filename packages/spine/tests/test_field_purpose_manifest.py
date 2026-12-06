"""Machine-readable field-purpose manifest guard — Layer A (zero-DB).

Promise kept (3_Engineering.md §7):
    "We know only what helping requires | one line for the reviewer,
     triggered by a new collected field"

This module imports NO database helpers (`db_util`, `psycopg`), so
`road/suite.py`'s `no_database()` includes it automatically in `road/check-fast`.
Layer B (`packages/spine/tests/test_field_purpose_manifest_live.py`) verifies
the same manifest against live PostgreSQL `pg_catalog` over all non-system
schemas, persisted relation kinds (`r`, `p`, `f`, `m`), and `pg_trigger`
immutability guards.
"""
import copy
import hashlib
import pathlib
import re
import sys
import tomllib
import unicodedata
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.reasons import has_visible_character  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[3]
MIGRATIONS_DIR = REPO / "db" / "migrations"
MANIFEST_PATH = REPO / "db" / "field_purposes.toml"

_SYSTEM_SCHEMAS = frozenset({"pg_catalog", "information_schema"})

REQUIRED_ENTRY_KEYS = frozenset({"purpose", "data_class", "retention_basis"})

DATA_CLASSES = frozenset({
    "structural",
    "condition",
    "campus_staff",
    "member_contact",
    "member_content",
    "audit_proof",
})

RETENTION_BASES = frozenset({
    "permanent_proof",
    "case_lifecycle",
    "ephemeral_operational",
    "campus_configuration",
    "member_record_redacted_on_deletion",
})

# Retention bases truthful for a table whose ENABLE ALWAYS trigger unconditionally
# blocks DELETE.
IMMUTABLE_RETENTION_BASES = frozenset({
    "permanent_proof",
    "campus_configuration",
})

# Exact columns on unconditionally no-DELETE tables whose trigger explicitly
# allows in-place NULL scrubbing of the column value while keeping the row:
# - 0147 spine.record_requests.{words, words_key, seal_salt} (scrubbed at 30d/90d)
# - 0151 spine.member_sign_ins.contact_ids (scrubbed to NULL once state = 'done')
IN_PLACE_SCRUBBABLE_COLUMNS = frozenset({
    ("spine", "member_sign_ins", "contact_ids"),
    ("spine", "record_requests", "seal_salt"),
    ("spine", "record_requests", "words"),
    ("spine", "record_requests", "words_key"),
})

# Exact-set non-expanding ratchet (P2): every existing column where member
# contact or member content (`member_contact` / `member_content`) is paired
# with permanent/immutable retention (`permanent_proof`).
# Any NEW permanent member-data column fails closed immediately; if any column
# here is later made shreddable or removed, this ceiling MUST be lowered.
PERMANENT_MEMBER_DATA_COLUMNS = frozenset({
    ("spine", "appeals", "concerns"),
    ("spine", "appeals", "opened_by"),
    ("spine", "channel_suppressions", "channel"),
    ("spine", "channel_suppressions", "endpoint"),
    ("spine", "channel_suppressions", "suppressed"),
    ("spine", "declared_dependencies", "member_ref"),
    ("spine", "delivery_projections", "channel"),
    ("spine", "delivery_projections", "endpoint"),
    ("spine", "delivery_projections", "page_token"),
    ("spine", "delivery_projections", "recipient_ref"),
    ("spine", "member_contacts", "channel"),
    ("spine", "member_contacts", "endpoint"),
    ("spine", "member_contacts", "member_ref"),
    ("spine", "member_contacts", "opted_out"),
    ("spine", "member_sign_ins", "channel"),
    ("spine", "member_sign_ins", "contact_id"),
    ("spine", "member_sign_ins", "handle_mac"),
    ("spine", "member_sign_ins", "member_ref"),
    ("spine", "memberships", "member_ref"),
    ("spine", "ride_back_asks", "answer"),
    ("spine", "ride_back_asks", "channel"),
    ("spine", "ride_back_asks", "page_token"),
})

# Exact SHA-256 of the already-landed 0135 `spine.harden_graph_ri()` function
# body, which builds `ENABLE ALWAYS TRIGGER %I` actions via `%s` inside
# `pg_catalog.format('ALTER TABLE %I.%I %s', ...)`. Any edit or any other
# function using `%s` in ALTER TABLE action position fails closed.
_LANDED_0135_HARDENER_SOURCE = "0135_the_hardener_rechecks_each_pending_trigger.sql"
_LANDED_0135_HARDENER_SHA256 = (
    "27cc28afa28b5a97b831e2da8d50077bc693c227ea67967330c6ab5c003d0653"
)

# Exact SHA-256 of the already-landed 0109 `DO $scan$` verification block,
# which formats a `regclass` relation via `SELECT 1 FROM %s`. Every other
# `DO` / `CREATE FUNCTION` / `CREATE PROCEDURE` unconditionally refuses `%s`
# in `EXECUTE format(...)`.
_LANDED_0109_SCAN_SOURCE = "0109_a_stated_line_may_not_reverse_itself.sql"
_LANDED_0109_SCAN_SHA256 = (
    "240f57188d2cc2590306757d11d8d328fcef644a11274e2ff0bd20954027c07e"
)

MIN_PURPOSE_LEN = 12

# Default-ignorable and visually blank code points refused outright in purpose
# strings (covers CGJ U+034F, Khmer invisible Mn U+17B4..U+17B5, variation
# selectors U+FE00..U+FE0F / U+E0100..U+E01EF, Hangul fillers, Braille blank).
_FORBIDDEN_PURPOSE_RE = re.compile(
    "["
    "\u00ad"
    "\u034f"
    "\u061c"
    "\u115f\u1160"
    "\u17b4\u17b5"
    "\u180b-\u180f"
    "\u200b-\u200f"
    "\u202a-\u202e"
    "\u2060-\u206f"
    "\u2800"
    "\u3164"
    "\ufe00-\ufe0f"
    "\ufeff"
    "\uffa0"
    "\ufff0-\ufff8"
    "\U0001bca0-\U0001bca3"
    "\U0001d173-\U0001d17a"
    "\U000e0000-\U000e0fff"
    "]"
)

# Tokens that must never appear standalone inside a field purpose.
_BANNED_FILLER_TOKENS = frozenset({
    "tbd",
    "todo",
    "placeholder",
    "fixme",
    "n/a",
})

# Words that cannot constitute the entirety of a field purpose.
_TRIVIAL_FILLER_WORDS = _BANNED_FILLER_TOKENS | frozenset({
    "wip",
    "temp",
    "unknown",
    "none",
    "misc",
    "other",
    "stuff",
    "data",
    "field",
    "fields",
    "column",
    "columns",
    "value",
    "values",
    "text",
    "info",
    "information",
    "item",
    "thing",
    "the",
    "a",
    "an",
    "of",
    "for",
    "to",
    "is",
    "this",
    "that",
})

_WORD_RE = re.compile(r"[a-z]+/[a-z]+|[a-z]+", re.IGNORECASE)
_ALPHA_WORD_RE = re.compile(r"[^\W\d_]+")
_REPEAT_CHAR_RE = re.compile(r"(.)\1{3,}")

_UNCONDITIONAL_TABLE_CONSTRAINT_STARTERS = frozenset({
    "constraint",
    "check",
    "unique",
    "primary",
    "foreign",
    "like",
})

_UNCONDITIONAL_ADD_CONSTRAINT_STARTERS = frozenset({
    "constraint",
    "primary",
    "unique",
    "check",
    "foreign",
})

_HEX_DIGITS = frozenset("0123456789abcdefABCDEF")
_OCT_DIGITS = frozenset("01234567")


def is_system_schema(schema: str) -> bool:
    """True for PostgreSQL built-in catalog, toast, and temp schemas."""
    return (
        schema in _SYSTEM_SCHEMAS
        or schema.startswith("pg_toast")
        or schema.startswith("pg_temp")
    )


def _strip_sql_comments(sql: str) -> str:
    """Strip `--` line comments and nested `/* ... */` block comments."""
    out: list[str] = []
    i = 0
    n = len(sql)
    while i < n:
        if sql[i] == "-" and i + 1 < n and sql[i + 1] == "-":
            i += 2
            while i < n and sql[i] not in ("\n", "\r"):
                i += 1
        elif sql[i] == "/" and i + 1 < n and sql[i + 1] == "*":
            depth = 1
            i += 2
            while i < n and depth > 0:
                if sql[i] == "/" and i + 1 < n and sql[i + 1] == "*":
                    depth += 1
                    i += 2
                elif sql[i] == "*" and i + 1 < n and sql[i + 1] == "/":
                    depth -= 1
                    i += 2
                else:
                    i += 1
            out.append(" ")
        else:
            out.append(sql[i])
            i += 1
    return "".join(out)


def forbids_delete_unconditionally(prosrc: str) -> bool:
    """True when a `BEFORE DELETE` trigger function (with no `WHEN` clause)
    unconditionally raises instead of returning `OLD`."""
    cleaned = _strip_sql_comments(prosrc)
    collapsed = " ".join(cleaned.split())
    if re.search(r"(?i)\bBEGIN\s+RAISE\s+EXCEPTION\b", collapsed):
        return True
    if re.search(
        r"(?i)\bIF\s+TG_OP\s*(?:=\s*'DELETE'|IN\s*\([^)]*'DELETE'[^)]*\))"
        r"\s+THEN\s+(?:RAISE\s+EXCEPTION|PERFORM\s+spine\.eh_refuse)\b",
        collapsed,
    ):
        return True
    if not re.search(r"(?i)\bRETURN\s+OLD\b", collapsed) and re.search(
        r"(?i)\bRAISE\s+EXCEPTION\b", collapsed
    ):
        return True
    return False


def _decode_escape_string(raw: str) -> str:
    """Decode PostgreSQL `E'...'` backslash escapes (`\\xHH`, `\\uHHHH`,
    `\\UHHHHHHHH`, `\\ooo`, `\\n`, `\\r`, `\\t`, `\\b`, `\\f`, `\\\\`, `\\'`)."""
    out: list[str] = []
    i = 0
    n = len(raw)
    simple = {"n": "\n", "r": "\r", "t": "\t", "b": "\b", "f": "\f"}
    while i < n:
        ch = raw[i]
        if ch != "\\" or i + 1 >= n:
            out.append(ch)
            i += 1
            continue
        nxt = raw[i + 1]
        if nxt in simple:
            out.append(simple[nxt])
            i += 2
        elif nxt == "x":
            j = i + 2
            while j < n and j < i + 4 and raw[j] in _HEX_DIGITS:
                j += 1
            if j > i + 2:
                out.append(chr(int(raw[i + 2:j], 16)))
                i = j
            else:
                out.append("x")
                i += 2
        elif nxt == "u" and i + 6 <= n and all(c in _HEX_DIGITS for c in raw[i + 2:i + 6]):
            out.append(chr(int(raw[i + 2:i + 6], 16)))
            i += 6
        elif nxt == "U" and i + 10 <= n and all(c in _HEX_DIGITS for c in raw[i + 2:i + 10]):
            out.append(chr(int(raw[i + 2:i + 10], 16)))
            i += 10
        elif nxt in _OCT_DIGITS:
            j = i + 1
            while j < n and j < i + 4 and raw[j] in _OCT_DIGITS:
                j += 1
            out.append(chr(int(raw[i + 1:j], 8) & 0xFF))
            i = j
        else:
            out.append(nxt)
            i += 2
    return "".join(out)


def _decode_unicode_escapes(raw: str, esc: str = "\\") -> str:
    """Decode PostgreSQL `U&'...'` and `U&"..."` Unicode escape sequences."""
    if not esc:
        return raw
    out: list[str] = []
    i = 0
    n = len(raw)
    while i < n:
        ch = raw[i]
        if ch != esc or i + 1 >= n:
            out.append(ch)
            i += 1
            continue
        if raw[i + 1] == esc:
            out.append(esc)
            i += 2
        elif (
            raw[i + 1] == "+"
            and i + 8 <= n
            and all(c in _HEX_DIGITS for c in raw[i + 2:i + 8])
        ):
            out.append(chr(int(raw[i + 2:i + 8], 16)))
            i += 8
        elif i + 5 <= n and all(c in _HEX_DIGITS for c in raw[i + 1:i + 5]):
            out.append(chr(int(raw[i + 1:i + 5], 16)))
            i += 5
        else:
            out.append(ch)
            i += 1
    return "".join(out)


def _skip_ws_and_comments(
    sql: str, idx: int, *, strict: bool,
) -> tuple[int, bool]:
    """Skip whitespace, `--` line comments, and nested `/* ... */` block
    comments starting at `idx`. Returns `(new_idx, saw_newline)`."""
    n = len(sql)
    saw_nl = False
    while idx < n:
        if sql[idx].isspace():
            if sql[idx] in ("\n", "\r"):
                saw_nl = True
            idx += 1
        elif sql[idx] == "-" and idx + 1 < n and sql[idx + 1] == "-":
            idx += 2
            while idx < n and sql[idx] not in ("\n", "\r"):
                idx += 1
        elif sql[idx] == "/" and idx + 1 < n and sql[idx + 1] == "*":
            depth = 1
            idx += 2
            while idx < n and depth > 0:
                if sql[idx] == "/" and idx + 1 < n and sql[idx + 1] == "*":
                    depth += 1
                    idx += 2
                elif sql[idx] == "*" and idx + 1 < n and sql[idx + 1] == "/":
                    depth -= 1
                    idx += 2
                else:
                    if sql[idx] in ("\n", "\r"):
                        saw_nl = True
                    idx += 1
            if depth != 0 and strict:
                raise ValueError("unterminated block comment in SQL")
        else:
            break
    return idx, saw_nl


def _read_optional_uescape(sql: str, idx: int, *, strict: bool) -> tuple[str, int]:
    """Read optional `UESCAPE '<char>'` right after a `U&'...'` or `U&"..."`,
    skipping intervening whitespace and SQL comments."""
    n = len(sql)
    j, _ = _skip_ws_and_comments(sql, idx, strict=strict)
    if j + 7 <= n and sql[j:j + 7].lower() == "uescape" and (
        j + 7 == n or not (sql[j + 7].isalnum() or sql[j + 7] == "_")
    ):
        k, _ = _skip_ws_and_comments(sql, j + 7, strict=strict)
        if k < n and sql[k] == "'":
            k += 1
            buf: list[str] = []
            closed = False
            while k < n:
                if sql[k] == "'":
                    if k + 1 < n and sql[k + 1] == "'":
                        buf.append("'")
                        k += 2
                    else:
                        k += 1
                        closed = True
                        break
                else:
                    buf.append(sql[k])
                    k += 1
            if not closed and strict:
                raise ValueError("unterminated UESCAPE literal")
            esc = "".join(buf)
            if len(esc) != 1 and strict:
                raise ValueError(f"invalid UESCAPE character {esc!r}")
            return esc or "\\", k
    return "\\", idx


def tokenize_sql(sql: str, *, strict: bool = True) -> list[tuple[str, str]]:
    """Lex PostgreSQL SQL into typed tokens: WORD, QIDENT, STRING, NUM, SYM.

    Handles `--` line comments (terminated by `\\n` OR `\\r`), nested
    `/* ... */` block comments, `E'...'` escape literals (fully decoded,
    including multiline continuation chunks), `U&'...'` and `U&"..."` Unicode
    literals/identifiers (with comments before `UESCAPE`), SQL multiline
    string literal continuation (`'a'\\n'b'`), `B`/`X`/`N` prefixed literals,
    `$tag$...$tag$` dollar-quoted literals, and `"..."` double-quoted
    identifiers.
    """
    tokens: list[tuple[str, str]] = []
    # Track whether the previous token was a single-quoted string eligible for
    # PostgreSQL newline-separated string literal continuation (`'a'\n'b'`).
    prev_joinable_str = False
    prev_was_escape_str = False
    saw_newline = False
    i = 0
    n = len(sql)
    while i < n:
        ch = sql[i]
        if ch.isspace():
            if ch in ("\n", "\r"):
                saw_newline = True
            i += 1
            continue
        # Line comment -- (PostgreSQL ends line comments on \n OR \r)
        if ch == "-" and i + 1 < n and sql[i + 1] == "-":
            i += 2
            while i < n and sql[i] not in ("\n", "\r"):
                i += 1
            continue
        # Nested block comment /* ... */
        if ch == "/" and i + 1 < n and sql[i + 1] == "*":
            depth = 1
            i += 2
            while i < n and depth > 0:
                if sql[i] == "/" and i + 1 < n and sql[i + 1] == "*":
                    depth += 1
                    i += 2
                elif sql[i] == "*" and i + 1 < n and sql[i + 1] == "/":
                    depth -= 1
                    i += 2
                else:
                    if sql[i] in ("\n", "\r"):
                        saw_newline = True
                    i += 1
            if depth != 0 and strict:
                raise ValueError("unterminated block comment in SQL")
            continue
        # Dollar-quoted string $tag$...$tag$ (never positional $1, $2, ...)
        if ch == "$":
            j = i + 1
            tag: str | None = None
            if j < n and sql[j] == "$":
                tag = "$$"
            elif j < n and (sql[j].isalpha() or sql[j] == "_"):
                while j < n and (sql[j].isalnum() or sql[j] == "_"):
                    j += 1
                if j < n and sql[j] == "$":
                    tag = sql[i:j + 1]
            if tag is not None:
                start = i + len(tag)
                end = sql.find(tag, start)
                if end == -1:
                    if strict:
                        raise ValueError(f"unterminated dollar-quoted literal {tag}")
                    tokens.append(("STRING", sql[start:]))
                    break
                tokens.append(("STRING", sql[start:end]))
                prev_joinable_str = False
                prev_was_escape_str = False
                saw_newline = False
                i = end + len(tag)
                continue
        # U&"..." Unicode quoted identifier
        if ch in ("U", "u") and i + 2 < n and sql[i + 1] == "&" and sql[i + 2] == '"':
            i += 3
            buf: list[str] = []
            closed = False
            while i < n:
                if sql[i] == '"':
                    if i + 1 < n and sql[i + 1] == '"':
                        buf.append('"')
                        i += 2
                    else:
                        i += 1
                        closed = True
                        break
                else:
                    buf.append(sql[i])
                    i += 1
            if not closed and strict:
                raise ValueError('unterminated U&"..." Unicode identifier')
            esc, i = _read_optional_uescape(sql, i, strict=strict)
            tokens.append(("QIDENT", _decode_unicode_escapes("".join(buf), esc)))
            prev_joinable_str = False
            prev_was_escape_str = False
            saw_newline = False
            continue
        # E'...' escape string literal
        if ch in ("E", "e") and i + 1 < n and sql[i + 1] == "'":
            i += 2
            raw_buf: list[str] = []
            closed = False
            while i < n:
                if sql[i] == "\\" and i + 1 < n:
                    raw_buf.append("\\")
                    raw_buf.append(sql[i + 1])
                    i += 2
                elif sql[i] == "'":
                    if i + 1 < n and sql[i + 1] == "'":
                        raw_buf.append("'")
                        i += 2
                    else:
                        i += 1
                        closed = True
                        break
                else:
                    raw_buf.append(sql[i])
                    i += 1
            if not closed and strict:
                raise ValueError("unterminated E'...' string literal")
            decoded = _decode_escape_string("".join(raw_buf))
            if prev_joinable_str and saw_newline and tokens:
                tokens[-1] = ("STRING", tokens[-1][1] + decoded)
            else:
                tokens.append(("STRING", decoded))
            prev_joinable_str = True
            prev_was_escape_str = True
            saw_newline = False
            continue
        # U&'...' Unicode escape string literal (supports multiline continuation + UESCAPE)
        if ch in ("U", "u") and i + 2 < n and sql[i + 1] == "&" and sql[i + 2] == "'":
            i += 3
            raw_parts: list[str] = []
            while True:
                part_buf: list[str] = []
                closed = False
                while i < n:
                    if sql[i] == "'":
                        if i + 1 < n and sql[i + 1] == "'":
                            part_buf.append("'")
                            i += 2
                        else:
                            i += 1
                            closed = True
                            break
                    else:
                        part_buf.append(sql[i])
                        i += 1
                if not closed and strict:
                    raise ValueError("unterminated U&'...' string literal")
                raw_parts.append("".join(part_buf))
                # Check for newline-separated continuation `'...'` before UESCAPE
                k, nl = _skip_ws_and_comments(sql, i, strict=strict)
                if nl and k < n and sql[k] == "'":
                    i = k + 1
                    continue
                break
            esc, i = _read_optional_uescape(sql, i, strict=strict)
            decoded = _decode_unicode_escapes("".join(raw_parts), esc)
            if prev_joinable_str and saw_newline and tokens:
                tokens[-1] = ("STRING", tokens[-1][1] + decoded)
            else:
                tokens.append(("STRING", decoded))
            prev_joinable_str = True
            prev_was_escape_str = False
            saw_newline = False
            continue
        # B'...', X'...', N'...' prefixed string literals
        if ch in ("B", "b", "X", "x", "N", "n") and i + 1 < n and sql[i + 1] == "'":
            i += 2
            buf = []
            closed = False
            while i < n:
                if sql[i] == "'":
                    if i + 1 < n and sql[i + 1] == "'":
                        buf.append("'")
                        i += 2
                    else:
                        i += 1
                        closed = True
                        break
                else:
                    buf.append(sql[i])
                    i += 1
            if not closed and strict:
                raise ValueError("unterminated prefixed string literal")
            val = "".join(buf)
            if prev_joinable_str and saw_newline and tokens:
                tokens[-1] = ("STRING", tokens[-1][1] + val)
            else:
                tokens.append(("STRING", val))
            prev_joinable_str = True
            prev_was_escape_str = False
            saw_newline = False
            continue
        # Plain single-quoted string literal (supports multiline continuation,
        # including backslash-escape decoding when continuing an E'...' literal)
        if ch == "'":
            i += 1
            is_escape_cont = prev_was_escape_str and saw_newline and bool(tokens)
            buf = []
            closed = False
            while i < n:
                if is_escape_cont and sql[i] == "\\" and i + 1 < n:
                    buf.append("\\")
                    buf.append(sql[i + 1])
                    i += 2
                elif sql[i] == "'":
                    if i + 1 < n and sql[i + 1] == "'":
                        buf.append("'")
                        i += 2
                    else:
                        i += 1
                        closed = True
                        break
                else:
                    buf.append(sql[i])
                    i += 1
            if not closed and strict:
                raise ValueError("unterminated string literal")
            raw_val = "".join(buf)
            val = _decode_escape_string(raw_val) if is_escape_cont else raw_val
            if prev_joinable_str and saw_newline and tokens:
                tokens[-1] = ("STRING", tokens[-1][1] + val)
            else:
                tokens.append(("STRING", val))
            prev_joinable_str = True
            prev_was_escape_str = is_escape_cont
            saw_newline = False
            continue
        # Double-quoted identifier (preserves case)
        if ch == '"':
            i += 1
            buf = []
            closed = False
            while i < n:
                if sql[i] == '"':
                    if i + 1 < n and sql[i + 1] == '"':
                        buf.append('"')
                        i += 2
                    else:
                        i += 1
                        closed = True
                        break
                else:
                    buf.append(sql[i])
                    i += 1
            if not closed and strict:
                raise ValueError("unterminated double-quoted identifier")
            tokens.append(("QIDENT", "".join(buf)))
            prev_joinable_str = False
            prev_was_escape_str = False
            saw_newline = False
            continue
        # Unquoted identifier / keyword (PostgreSQL folds unquoted names to lower)
        if ch.isalpha() or ch == "_":
            j = i + 1
            while j < n and (sql[j].isalnum() or sql[j] in ("_", "$")):
                j += 1
            tokens.append(("WORD", sql[i:j].lower()))
            prev_joinable_str = False
            prev_was_escape_str = False
            saw_newline = False
            i = j
            continue
        # Numeric literal
        if ch.isdigit():
            j = i + 1
            while j < n and (sql[j].isalnum() or sql[j] == "."):
                j += 1
            tokens.append(("NUM", sql[i:j]))
            prev_joinable_str = False
            prev_was_escape_str = False
            saw_newline = False
            i = j
            continue
        # Punctuation / operator symbol
        tokens.append(("SYM", ch))
        prev_joinable_str = False
        prev_was_escape_str = False
        saw_newline = False
        i += 1
    return tokens


def _split_statements(tokens: list[tuple[str, str]]) -> list[list[tuple[str, str]]]:
    stmts: list[list[tuple[str, str]]] = []
    cur: list[tuple[str, str]] = []
    for tok in tokens:
        if tok == ("SYM", ";"):
            if cur:
                stmts.append(cur)
                cur = []
        else:
            cur.append(tok)
    if cur:
        stmts.append(cur)
    return stmts


def _split_top_level_commas(
    tokens: list[tuple[str, str]],
) -> list[list[tuple[str, str]]]:
    parts: list[list[tuple[str, str]]] = []
    cur: list[tuple[str, str]] = []
    paren_depth = 0
    bracket_depth = 0
    for tok in tokens:
        if tok == ("SYM", "("):
            paren_depth += 1
            cur.append(tok)
        elif tok == ("SYM", ")"):
            paren_depth -= 1
            cur.append(tok)
        elif tok == ("SYM", "["):
            bracket_depth += 1
            cur.append(tok)
        elif tok == ("SYM", "]"):
            bracket_depth -= 1
            cur.append(tok)
        elif tok == ("SYM", ",") and paren_depth == 0 and bracket_depth == 0:
            if cur:
                parts.append(cur)
                cur = []
        else:
            cur.append(tok)
    if cur:
        parts.append(cur)
    return parts


def _is_word(tok: tuple[str, str], word: str) -> bool:
    return tok[0] == "WORD" and tok[1] == word


def _is_ident(tok: tuple[str, str]) -> bool:
    return tok[0] in ("WORD", "QIDENT")


def _read_qname(
    stmt: list[tuple[str, str]], idx: int,
) -> tuple[str, str, int]:
    if idx >= len(stmt) or not _is_ident(stmt[idx]):
        raise ValueError(
            f"expected table identifier at token {idx}: {stmt[idx:idx + 4]}"
        )
    first = stmt[idx][1]
    idx += 1
    if idx + 1 < len(stmt) and stmt[idx] == ("SYM", ".") and _is_ident(stmt[idx + 1]):
        return first, stmt[idx + 1][1], idx + 2
    return "public", first, idx


def _is_exclude_constraint(tokens: list[tuple[str, str]], idx: int) -> bool:
    """`EXCLUDE` starts a constraint ONLY when followed by `USING` or `(`."""
    return (
        idx < len(tokens)
        and _is_word(tokens[idx], "exclude")
        and idx + 1 < len(tokens)
        and (_is_word(tokens[idx + 1], "using") or tokens[idx + 1] == ("SYM", "("))
    )


def _is_table_constraint_elem(elem: list[tuple[str, str]]) -> bool:
    if not elem or elem[0][0] != "WORD":
        return False
    if elem[0][1] in _UNCONDITIONAL_TABLE_CONSTRAINT_STARTERS:
        return True
    return _is_exclude_constraint(elem, 0)


def _is_add_constraint_action(act: list[tuple[str, str]]) -> bool:
    """True when `ALTER TABLE ... ADD <rest>` adds a constraint, not a column."""
    if len(act) < 2:
        return False
    if act[1][0] == "WORD" and act[1][1] in _UNCONDITIONAL_ADD_CONSTRAINT_STARTERS:
        return True
    return _is_exclude_constraint(act, 1)


def _skip_parens(tokens: list[tuple[str, str]], idx: int) -> int:
    """Given `tokens[idx] == ('SYM', '(')`, return index right after matching `)`."""
    depth = 0
    n = len(tokens)
    while idx < n:
        if tokens[idx] == ("SYM", "("):
            depth += 1
        elif tokens[idx] == ("SYM", ")"):
            depth -= 1
            if depth == 0:
                return idx + 1
        idx += 1
    return n


def _has_select_into(stmt: list[tuple[str, str]]) -> bool:
    """True if a statement is `SELECT ... INTO` (or `WITH ... SELECT ... INTO`),
    even when a CTE is named after a DML keyword like `WITH update AS (...)`."""
    if not stmt:
        return False
    i = 0
    n = len(stmt)
    if _is_word(stmt[0], "with"):
        i = 1
        if i < n and _is_word(stmt[i], "recursive"):
            i += 1
        # Parse each CTE: <name> [(cols)] AS [NOT] [MATERIALIZED] ( <query> )
        while i < n:
            if not _is_ident(stmt[i]):
                break
            i += 1
            if i < n and stmt[i] == ("SYM", "("):
                i = _skip_parens(stmt, i)
            if i < n and _is_word(stmt[i], "as"):
                i += 1
            if i < n and _is_word(stmt[i], "not"):
                i += 1
            if i < n and _is_word(stmt[i], "materialized"):
                i += 1
            if i < n and stmt[i] == ("SYM", "("):
                i = _skip_parens(stmt, i)
            else:
                break
            if i < n and stmt[i] == ("SYM", ","):
                i += 1
                continue
            break
    if i >= n:
        return False
    while i < n and stmt[i] == ("SYM", "("):
        i += 1
    if i >= n or not _is_word(stmt[i], "select"):
        return False
    depth = 0
    for tok in stmt[i + 1:]:
        if tok == ("SYM", "("):
            depth += 1
        elif tok == ("SYM", ")"):
            if depth == 0:
                break
            depth -= 1
        elif depth == 0 and _is_word(tok, "into"):
            return True
    return False


def _has_set_config_search_path(tokens: list[tuple[str, str]]) -> str | None:
    """Detect `set_config('search_path', ...)` (including quoted `"set_config"`)
    or dynamic `set_config(<non-literal>, ...)`."""
    n = len(tokens)
    for i, tok in enumerate(tokens):
        if _is_ident(tok) and tok[1] == "set_config" and i + 1 < n and tokens[i + 1] == ("SYM", "("):
            end = _skip_parens(tokens, i + 1)
            args = _split_top_level_commas(tokens[i + 2:end - 1])
            if not args:
                return "set_config() with missing arguments"
            first = args[0]
            if len(first) != 1 or first[0][0] != "STRING":
                return "dynamic set_config() parameter name"
            if first[0][1].strip().lower() == "search_path":
                return "set_config('search_path', ...)"
    return None


_MAX_BLOCK_DEPTH = 3

# Only extensions explicitly verified to create zero persisted base relations
# are admitted at top level (`0092` runs `CREATE EXTENSION IF NOT EXISTS pgcrypto`).
_ALLOWED_EXTENSIONS = frozenset({"pgcrypto"})


def _is_safe_alter_table_action(act: list[tuple[str, str]]) -> bool:
    """Strict safe non-DDL allowlist for `ALTER TABLE` actions inside `DO`,
    `EXECUTE`, or function/procedure bodies. Any action not explicitly proven
    non-schema-mutating fails closed."""
    if not act:
        return False
    # ENABLE [ALWAYS | REPLICA] TRIGGER <name_or_fmt | ALL | USER>
    if _is_word(act[0], "enable"):
        if len(act) >= 3 and _is_word(act[1], "trigger"):
            return _consume_single_ident_or_format(act, 2) == len(act)
        if (
            len(act) >= 4
            and act[1][0] == "WORD"
            and act[1][1] in ("always", "replica")
            and _is_word(act[2], "trigger")
        ):
            return _consume_single_ident_or_format(act, 3) == len(act)
        if (
            len(act) == 4
            and _is_word(act[1], "row")
            and _is_word(act[2], "level")
            and _is_word(act[3], "security")
        ):
            return True
        return False
    # DISABLE TRIGGER <name_or_fmt | ALL | USER> | DISABLE ROW LEVEL SECURITY
    if _is_word(act[0], "disable"):
        if len(act) >= 3 and _is_word(act[1], "trigger"):
            return _consume_single_ident_or_format(act, 2) == len(act)
        if (
            len(act) == 4
            and _is_word(act[1], "row")
            and _is_word(act[2], "level")
            and _is_word(act[3], "security")
        ):
            return True
        return False
    # FORCE ROW LEVEL SECURITY
    if (
        len(act) == 4
        and _is_word(act[0], "force")
        and _is_word(act[1], "row")
        and _is_word(act[2], "level")
        and _is_word(act[3], "security")
    ):
        return True
    # NO FORCE ROW LEVEL SECURITY
    if (
        len(act) == 5
        and _is_word(act[0], "no")
        and _is_word(act[1], "force")
        and _is_word(act[2], "row")
        and _is_word(act[3], "level")
        and _is_word(act[4], "security")
    ):
        return True
    # OWNER TO <role_or_fmt>
    if len(act) >= 3 and _is_word(act[0], "owner") and _is_word(act[1], "to"):
        return _consume_single_ident_or_format(act, 2) == len(act)
    # VALIDATE CONSTRAINT <name_or_fmt>
    if len(act) >= 3 and _is_word(act[0], "validate") and _is_word(act[1], "constraint"):
        return _consume_single_ident_or_format(act, 2) == len(act)
    # REPLICA IDENTITY ...
    if len(act) >= 3 and _is_word(act[0], "replica") and _is_word(act[1], "identity"):
        return True
    # CLUSTER ON <index_or_fmt>
    if len(act) >= 3 and _is_word(act[0], "cluster") and _is_word(act[1], "on"):
        return _consume_single_ident_or_format(act, 2) == len(act)
    # SET WITHOUT CLUSTER | SET TABLESPACE <ts_or_fmt>
    if _is_word(act[0], "set"):
        if len(act) == 3 and _is_word(act[1], "without") and _is_word(act[2], "cluster"):
            return True
        if len(act) >= 3 and _is_word(act[1], "tablespace"):
            return _consume_single_ident_or_format(act, 2) == len(act)
        return False
    return False


def _consume_single_ident_or_format(tokens: list[tuple[str, str]], pos: int) -> int:
    """Consume one identifier or PostgreSQL `format()` placeholder at `pos`."""
    if pos < len(tokens) and tokens[pos] == ("SYM", "%"):
        return _consume_format_placeholder(tokens, pos)
    if pos < len(tokens) and _is_ident(tokens[pos]):
        return pos + 1
    return pos


def _alter_actions_mutate_schema(action_tokens: list[tuple[str, str]]) -> str | None:
    """Inspect tokens after `ALTER TABLE <target>` against the strict safe
    non-DDL allowlist. Fails closed on missing, unknown, or dynamic actions."""
    if not action_tokens:
        return "ALTER TABLE with missing or unparsed actions"
    actions = _split_top_level_commas(action_tokens)
    if not actions:
        return "ALTER TABLE with empty action list"
    for act in actions:
        if not act:
            return "ALTER TABLE with empty action clause"
        if not _is_safe_alter_table_action(act):
            return (
                f"ALTER TABLE action {act[0][1]!r} is not on the safe "
                "non-DDL allowlist"
            )
    return None


def _consume_format_placeholder(tokens: list[tuple[str, str]], pos: int) -> int:
    """Consume a PostgreSQL `format()` placeholder `%[pos$][flags][width](I|L|s)`
    starting at `tokens[pos] == ('SYM', '%')`. Returns new index, or `pos` if
    no valid placeholder starts here."""
    n = len(tokens)
    if pos >= n or tokens[pos] != ("SYM", "%"):
        return pos
    k = pos + 1
    # Optional positional argument: `1$`
    if k + 1 < n and tokens[k][0] == "NUM" and tokens[k + 1] == ("SYM", "$"):
        k += 2
    # Optional flags: `-`, `+`
    while k < n and tokens[k] in (("SYM", "-"), ("SYM", "+")):
        k += 1
    # Optional width: integer (note: `tokenize_sql` lexes `1I` inside `%-1I`
    # as a single `NUM` token `"1I"`), or `*` / `*2$`
    if k < n and tokens[k][0] == "NUM":
        val = tokens[k][1]
        if len(val) >= 2 and val[:-1].isdigit() and val[-1].lower() in ("i", "l", "s"):
            return k + 1
        k += 1
    elif k < n and tokens[k] == ("SYM", "*"):
        k += 1
        if k + 1 < n and tokens[k][0] == "NUM" and tokens[k + 1] == ("SYM", "$"):
            k += 2
    # Required conversion type: I, L, or s
    if k < n and tokens[k][0] == "WORD" and tokens[k][1] in ("i", "l", "s"):
        return k + 1
    return pos


def _consume_relname_or_format(tokens: list[tuple[str, str]], idx: int) -> int:
    """Consume `[schema_or_fmt .] table_or_fmt [*]` in a PL/pgSQL or `format()`
    target, supporting full PostgreSQL `%[pos$][flags][width]I` specifiers and
    action-keyword relation names (`spine.owner`, `spine.add`, etc.)."""
    n = len(tokens)

    def consume_one(pos: int) -> int:
        if pos < n and tokens[pos] == ("SYM", "%"):
            return _consume_format_placeholder(tokens, pos)
        if pos < n and _is_ident(tokens[pos]):
            return pos + 1
        return pos

    nxt = consume_one(idx)
    if nxt > idx:
        idx = nxt
        if idx < n and tokens[idx] == ("SYM", "."):
            nxt2 = consume_one(idx + 1)
            if nxt2 > idx + 1:
                idx = nxt2
    if idx < n and tokens[idx] == ("SYM", "*"):
        idx += 1
    return idx


# Matches every PostgreSQL `format()` unquoted `%s` specifier including
# positional arguments (`%1$s`), flags (`-`/`+`), explicit width (`%10s`), and
# indirect positional width (`%*s`, `%*2$s`, `%1$-*2$s`).
_FORMAT_S_RE = re.compile(r"%(?:\d+\$)?[-+]*(?:\d+|\*(?:\d+\$)?)?s")


def _inspect_execute_expr(expr: list[tuple[str, str]], depth: int) -> str | None:
    """Validate an `EXECUTE <expr>` inside a `DO` block or function body.

    Admits ONLY:
    - `EXECUTE <single STRING literal>` (whose tokenized SQL is safe), OR
    - `EXECUTE [pg_catalog.]format(<single STRING literal>, ...)` (whose format
      string's tokenized SQL is safe and contains NO unquoted `%s` specifier).
    Refuses ALL concatenations (`'A' || 'B'`), variables, unquoted `%s`, and
    opaque builders.
    """
    if not expr:
        return "empty EXECUTE expression"
    # Single string literal
    if len(expr) == 1 and expr[0][0] == "STRING":
        inner = tokenize_sql(expr[0][1], strict=False)
        return _find_ddl_in_block_tokens(inner, depth=depth + 1)
    # [pg_catalog.]format(<single STRING literal>, ...) (unquoted or quoted)
    k = 0
    if (
        len(expr) >= 4
        and _is_ident(expr[0]) and expr[0][1] == "pg_catalog"
        and expr[1] == ("SYM", ".")
        and _is_ident(expr[2]) and expr[2][1] == "format"
        and expr[3] == ("SYM", "(")
    ):
        k = 3
    elif (
        len(expr) >= 2
        and _is_ident(expr[0]) and expr[0][1] == "format"
        and expr[1] == ("SYM", "(")
    ):
        k = 1
    if k > 0:
        end = _skip_parens(expr, k)
        if end == len(expr):
            args = _split_top_level_commas(expr[k + 1:end - 1])
            if args and len(args[0]) == 1 and args[0][0][0] == "STRING":
                fmt_str = args[0][0][1]
                if _FORMAT_S_RE.search(fmt_str.replace("%%", "")):
                    return "format() with unquoted %s specifier"
                inner = tokenize_sql(fmt_str, strict=False)
                return _find_ddl_in_block_tokens(inner, depth=depth + 1)
    return "opaque dynamic EXECUTE expression"


def _find_ddl_in_block_tokens(
    tokens: list[tuple[str, str]],
    *,
    depth: int = 0,
) -> str | None:
    """Scan a `DO` block, function/procedure body, or `EXECUTE` SQL string for
    schema-mutating DDL, `search_path` changes, nested `DO`/functions/triggers,
    or opaque dynamic `EXECUTE`. Fails closed whenever nesting exceeds
    `_MAX_BLOCK_DEPTH`."""
    if depth > _MAX_BLOCK_DEPTH:
        return f"nested PL/pgSQL / EXECUTE depth exceeded ({depth} > {_MAX_BLOCK_DEPTH})"

    hit_sc = _has_set_config_search_path(tokens)
    if hit_sc is not None:
        return f"{hit_sc} inside block"

    n = len(tokens)
    i = 0
    while i < n:
        tok = tokens[i]
        # SET [LOCAL|SESSION] search_path / SCHEMA inside block
        if _is_word(tok, "set"):
            # Guard against `UPDATE t SET ...` (only statement-start SET)
            prev = tokens[i - 1] if i > 0 else None
            at_stmt_start = (
                prev is None
                or prev == ("SYM", ";")
                or (
                    prev[0] == "WORD"
                    and prev[1] in ("begin", "then", "else", "loop", "do", "atomic")
                )
            )
            if at_stmt_start:
                k = i + 1
                if k < n and tokens[k][0] == "WORD" and tokens[k][1] in ("local", "session"):
                    k += 1
                if k < n and _is_ident(tokens[k]) and tokens[k][1].lower() in (
                    "search_path", "schema",
                ):
                    return f"SET {tokens[k][1]} inside block"
        # Nested DO block inside DO / EXECUTE / CREATE FUNCTION
        if _is_word(tok, "do"):
            prev = tokens[i - 1] if i > 0 else None
            nxt = tokens[i + 1] if i + 1 < n else None
            is_sql_clause = (
                prev == ("SYM", ".")
                or (
                    nxt is not None
                    and nxt[0] == "WORD"
                    and nxt[1] in ("nothing", "update", "also", "instead")
                )
            )
            if not is_sql_clause:
                end_stmt = i + 1
                while end_stmt < n and tokens[end_stmt] != ("SYM", ";"):
                    end_stmt += 1
                str_bodies = [
                    t[1] for t in tokens[i + 1:end_stmt] if t[0] == "STRING"
                ]
                if not str_bodies:
                    return "opaque nested DO statement inside block"
                for body in str_bodies:
                    hit = _find_ddl_in_block_tokens(
                        tokenize_sql(body, strict=False),
                        depth=depth + 1,
                    )
                    if hit is not None:
                        return f"nested DO ({hit})"
                i = end_stmt
                continue
        # CREATE ...
        if _is_word(tok, "create"):
            j = i + 1
            if (
                j + 1 < n
                and _is_word(tokens[j], "or")
                and _is_word(tokens[j + 1], "replace")
            ):
                j += 2
            if j < n and _is_word(tokens[j], "constraint"):
                j += 1
            if j < n and tokens[j][0] == "WORD" and tokens[j][1] in (
                "function", "procedure", "trigger", "rule", "extension",
            ):
                return f"CREATE {tokens[j][1].upper()} inside block"
            if (
                j + 1 < n
                and _is_word(tokens[j], "event")
                and _is_word(tokens[j + 1], "trigger")
            ):
                return "CREATE EVENT TRIGGER inside block"
            if j < n and _is_word(tokens[j], "schema"):
                end_stmt = j + 1
                while end_stmt < n and tokens[end_stmt] != ("SYM", ";"):
                    end_stmt += 1
                if any(
                    tokens[p][0] == "WORD"
                    and tokens[p][1] in ("table", "view", "materialized", "foreign")
                    for p in range(j + 1, end_stmt)
                ):
                    return "CREATE SCHEMA with inline DDL inside block"
            is_temp = False
            while j < n and tokens[j][0] == "WORD" and tokens[j][1] in (
                "global", "local", "temporary", "temp", "unlogged", "foreign",
            ):
                if tokens[j][1] in ("temporary", "temp"):
                    is_temp = True
                j += 1
            if j < n and _is_word(tokens[j], "table") and not is_temp:
                return "CREATE TABLE inside block"
            if (
                j + 1 < n
                and _is_word(tokens[j], "materialized")
                and _is_word(tokens[j + 1], "view")
            ):
                return "CREATE MATERIALIZED VIEW inside block"
        # DROP TABLE / FOREIGN TABLE / MATERIALIZED VIEW / SCHEMA
        elif _is_word(tok, "drop") and i + 1 < n:
            if _is_word(tokens[i + 1], "table"):
                return "DROP TABLE inside block"
            if _is_word(tokens[i + 1], "schema"):
                return "DROP SCHEMA inside block"
            if (
                i + 2 < n
                and _is_word(tokens[i + 1], "foreign")
                and _is_word(tokens[i + 2], "table")
            ):
                return "DROP FOREIGN TABLE inside block"
            if (
                i + 2 < n
                and _is_word(tokens[i + 1], "materialized")
                and _is_word(tokens[i + 2], "view")
            ):
                return "DROP MATERIALIZED VIEW inside block"
        # ALTER ...
        elif _is_word(tok, "alter") and i + 1 < n:
            if _is_word(tokens[i + 1], "schema"):
                return "ALTER SCHEMA inside block"
            if _is_word(tokens[i + 1], "type"):
                return "ALTER TYPE inside block"
            j = i + 1
            if _is_word(tokens[j], "foreign") and j + 1 < n and _is_word(tokens[j + 1], "table"):
                j += 2
            elif _is_word(tokens[j], "table"):
                j += 1
            elif (
                _is_word(tokens[j], "materialized")
                and j + 1 < n
                and _is_word(tokens[j + 1], "view")
            ):
                j += 2
            else:
                j = -1
            if j != -1:
                if j + 1 < n and _is_word(tokens[j], "if") and _is_word(tokens[j + 1], "exists"):
                    j += 2
                if j < n and _is_word(tokens[j], "only"):
                    j += 1
                end_stmt = j
                while end_stmt < n and tokens[end_stmt] != ("SYM", ";"):
                    end_stmt += 1
                k = _consume_relname_or_format(tokens, j)
                hit = _alter_actions_mutate_schema(tokens[k:end_stmt])
                if hit is not None:
                    return f"{hit} inside block"
        # SELECT ... INTO / WITH ... SELECT ... INTO (including parenthesized `(SELECT ... INTO ...)`)
        elif _is_word(tok, "select") or _is_word(tok, "with"):
            prev = tokens[i - 1] if i > 0 else None
            at_stmt_start = (
                prev is None
                or prev == ("SYM", ";")
                or prev == ("SYM", "(")
                or (
                    prev[0] == "WORD"
                    and prev[1] in ("begin", "then", "else", "loop", "atomic")
                )
            )
            if at_stmt_start:
                end_stmt = i + 1
                while end_stmt < n and tokens[end_stmt] != ("SYM", ";"):
                    end_stmt += 1
                if _has_select_into(tokens[i:end_stmt]):
                    return "SELECT ... INTO inside block"
        # EXECUTE <expr> inside PL/pgSQL block (no exemption for `function`/`procedure`
        # because CREATE TRIGGER is already refused inside blocks, and unreserved
        # keywords `function`/`procedure` are legal PL/pgSQL variable names).
        elif _is_word(tok, "execute"):
            end_expr = i + 1
            pdepth = 0
            while end_expr < n and tokens[end_expr] != ("SYM", ";"):
                if tokens[end_expr] == ("SYM", "("):
                    pdepth += 1
                elif tokens[end_expr] == ("SYM", ")"):
                    pdepth = max(0, pdepth - 1)
                elif pdepth == 0 and tokens[end_expr][0] == "WORD" and tokens[end_expr][1] in (
                    "into", "using",
                ):
                    break
                end_expr += 1
            hit = _inspect_execute_expr(tokens[i + 1:end_expr], depth)
            if hit is not None:
                return f"dynamic {hit}"
            i = end_expr
            continue
        i += 1
    return None


def derive_tables_from_sql(
    sources: list[tuple[str, str]],
) -> dict[tuple[str, str], list[str]]:
    """Replay table DDL across ordered `(name, sql)` sources.

    Tracks EVERY non-system schema (excluding only `pg_catalog`,
    `information_schema`, `pg_toast*`, `pg_temp*`; unqualified names default
    to `public`). Fails closed on unmodeled persisted relations or opaque DDL:
    `CREATE MATERIALIZED VIEW`, `CREATE FOREIGN TABLE`, `CREATE SCHEMA` inline
    DDL, `CREATE TABLE ... OF/LIKE/INHERITS/PARTITION OF`, `ALTER TABLE`
    `INHERIT`/`ATTACH PARTITION`/`OF`, `ALTER TYPE`, `ALTER SCHEMA`,
    `SELECT ... INTO` (including after `WITH` CTEs), `SET search_path`/`SCHEMA`,
    `set_config('search_path', ...)`, and schema-mutating or opaque `EXECUTE`
    inside `DO` blocks or `CREATE FUNCTION`/`PROCEDURE` bodies.
    """
    tables: dict[tuple[str, str], list[str]] = {}
    for source_name, sql in sources:
        tokens = tokenize_sql(sql)
        for stmt in _split_statements(tokens):
            if not stmt:
                continue

            # Refuse `set_config('search_path', ...)` or dynamic `set_config(...)` anywhere
            hit_sc = _has_set_config_search_path(stmt)
            if hit_sc is not None:
                raise ValueError(
                    f"{source_name}: {hit_sc} is refused; qualify every schema explicitly"
                )

            # Top-level SET [LOCAL|SESSION] search_path / SCHEMA -> fail closed
            if _is_word(stmt[0], "set"):
                k = 1
                if k < len(stmt) and stmt[k][0] == "WORD" and stmt[k][1] in ("local", "session"):
                    k += 1
                if k < len(stmt) and _is_ident(stmt[k]) and stmt[k][1].lower() in (
                    "search_path", "schema",
                ):
                    raise ValueError(
                        f"{source_name}: top-level SET {stmt[k][1]} is refused; "
                        "qualify every schema explicitly"
                    )
                continue

            # Top-level SELECT ... INTO / WITH ... SELECT ... INTO -> fail closed
            if _has_select_into(stmt):
                raise ValueError(
                    f"{source_name}: SELECT ... INTO is refused because it "
                    "creates a relation outside explicit CREATE TABLE DDL"
                )

            # Top-level DO [LANGUAGE ...] <body> -> fail closed if DDL / opaque EXECUTE
            if _is_word(stmt[0], "do"):
                for tok in stmt[1:]:
                    if tok[0] == "STRING":
                        body = tok[1]
                        body_sha = hashlib.sha256(body.encode("utf-8")).hexdigest()
                        if (
                            source_name == _LANDED_0109_SCAN_SOURCE
                            and body_sha == _LANDED_0109_SCAN_SHA256
                        ):
                            continue
                        hit = _find_ddl_in_block_tokens(
                            tokenize_sql(body, strict=False)
                        )
                        if hit is not None:
                            raise ValueError(
                                f"{source_name}: refused opaque DDL ({hit})"
                            )
                continue

            # Top-level ALTER SCHEMA / ALTER TYPE -> fail closed
            if _is_word(stmt[0], "alter") and len(stmt) > 1:
                if _is_word(stmt[1], "schema"):
                    raise ValueError(
                        f"{source_name}: ALTER SCHEMA is refused statically; "
                        "schema renames/mutations require explicit manifest review"
                    )
                if _is_word(stmt[1], "type"):
                    raise ValueError(
                        f"{source_name}: ALTER TYPE is refused statically; "
                        "composite type attribute mutations affect typed tables"
                    )

            # CREATE ...
            if _is_word(stmt[0], "create"):
                i = 1
                # CREATE EXTENSION [IF NOT EXISTS] <ext> -> admit only allowlisted extensions
                if i < len(stmt) and _is_word(stmt[i], "extension"):
                    k = i + 1
                    if (
                        k + 2 < len(stmt)
                        and _is_word(stmt[k], "if")
                        and _is_word(stmt[k + 1], "not")
                        and _is_word(stmt[k + 2], "exists")
                    ):
                        k += 3
                    ext_name = stmt[k][1] if (k < len(stmt) and _is_ident(stmt[k])) else None
                    if ext_name not in _ALLOWED_EXTENSIONS:
                        raise ValueError(
                            f"{source_name}: CREATE EXTENSION {ext_name!r} is refused "
                            f"statically (allowed: {sorted(_ALLOWED_EXTENSIONS)})"
                        )
                    continue
                # CREATE [OR REPLACE] FUNCTION / PROCEDURE -> inspect body for DDL/EXECUTE
                j_fn = i
                if (
                    j_fn + 1 < len(stmt)
                    and _is_word(stmt[j_fn], "or")
                    and _is_word(stmt[j_fn + 1], "replace")
                ):
                    j_fn += 2
                if j_fn < len(stmt) and stmt[j_fn][0] == "WORD" and stmt[j_fn][1] in (
                    "function", "procedure",
                ):
                    # Check both `AS '<body_string>'` and SQL-standard `BEGIN ATOMIC ... END`
                    for k in range(j_fn + 1, len(stmt)):
                        if _is_word(stmt[k], "as") and k + 1 < len(stmt) and stmt[k + 1][0] == "STRING":
                            body = stmt[k + 1][1]
                            body_sha = hashlib.sha256(body.encode("utf-8")).hexdigest()
                            if (
                                source_name == _LANDED_0135_HARDENER_SOURCE
                                and body_sha == _LANDED_0135_HARDENER_SHA256
                            ):
                                break
                            hit = _find_ddl_in_block_tokens(
                                tokenize_sql(body, strict=False)
                            )
                            if hit is not None:
                                raise ValueError(
                                    f"{source_name}: refused DDL/EXECUTE in "
                                    f"CREATE {stmt[j_fn][1].upper()} ({hit})"
                                )
                        if (
                            _is_word(stmt[k], "begin")
                            and k + 1 < len(stmt)
                            and _is_word(stmt[k + 1], "atomic")
                        ):
                            hit = _find_ddl_in_block_tokens(stmt[k + 2:])
                            if hit is not None:
                                raise ValueError(
                                    f"{source_name}: refused DDL in BEGIN ATOMIC "
                                    f"{stmt[j_fn][1].upper()} ({hit})"
                                )
                            break
                    continue

                # CREATE SCHEMA [IF NOT EXISTS] [name] [AUTHORIZATION role] -> refuse inline DDL
                if i < len(stmt) and _is_word(stmt[i], "schema"):
                    k = i + 1
                    if (
                        k + 2 < len(stmt)
                        and _is_word(stmt[k], "if")
                        and _is_word(stmt[k + 1], "not")
                        and _is_word(stmt[k + 2], "exists")
                    ):
                        k += 3
                    if k < len(stmt) and _is_ident(stmt[k]) and not _is_word(stmt[k], "authorization"):
                        k += 1
                    if k < len(stmt) and _is_word(stmt[k], "authorization"):
                        k += 2
                    if k < len(stmt):
                        raise ValueError(
                            f"{source_name}: CREATE SCHEMA with inline DDL is "
                            f"refused statically: {stmt[k:k + 4]}"
                        )
                    continue

                # CREATE MATERIALIZED VIEW -> fail closed
                if (
                    i + 1 < len(stmt)
                    and _is_word(stmt[i], "materialized")
                    and _is_word(stmt[i + 1], "view")
                ):
                    i += 2
                    if (
                        i + 2 < len(stmt)
                        and _is_word(stmt[i], "if")
                        and _is_word(stmt[i + 1], "not")
                        and _is_word(stmt[i + 2], "exists")
                    ):
                        i += 3
                    schema, name, _ = _read_qname(stmt, i)
                    if not is_system_schema(schema):
                        raise ValueError(
                            f"{source_name}: CREATE MATERIALIZED VIEW "
                            f"{schema}.{name} is refused statically; persisted "
                            "materialized views require explicit manifest coverage"
                        )
                    continue

                is_temp = False
                is_foreign = False
                while (
                    i < len(stmt)
                    and stmt[i][0] == "WORD"
                    and stmt[i][1] in (
                        "global", "local", "temporary", "temp", "unlogged", "foreign",
                    )
                ):
                    if stmt[i][1] in ("temporary", "temp"):
                        is_temp = True
                    elif stmt[i][1] == "foreign":
                        is_foreign = True
                    i += 1
                if i >= len(stmt) or not _is_word(stmt[i], "table"):
                    continue
                if is_temp:
                    continue
                i += 1
                if_not_exists = False
                if (
                    i + 2 < len(stmt)
                    and _is_word(stmt[i], "if")
                    and _is_word(stmt[i + 1], "not")
                    and _is_word(stmt[i + 2], "exists")
                ):
                    if_not_exists = True
                    i += 3
                schema, table, i = _read_qname(stmt, i)
                if is_system_schema(schema):
                    continue
                if is_foreign:
                    raise ValueError(
                        f"{source_name}: CREATE FOREIGN TABLE {schema}.{table} "
                        "is refused statically; persisted foreign tables "
                        "require explicit manifest coverage"
                    )
                if i < len(stmt) and _is_word(stmt[i], "of"):
                    raise ValueError(
                        f"{source_name}: CREATE TABLE {schema}.{table} OF <type> "
                        "is refused statically"
                    )
                if (
                    i + 1 < len(stmt)
                    and _is_word(stmt[i], "partition")
                    and _is_word(stmt[i + 1], "of")
                ):
                    raise ValueError(
                        f"{source_name}: CREATE TABLE {schema}.{table} PARTITION OF "
                        "is refused statically"
                    )
                if i >= len(stmt) or stmt[i] != ("SYM", "("):
                    raise ValueError(
                        f"{source_name}: unsupported CREATE TABLE form for "
                        f"{schema}.{table}: {stmt[i:i + 5]}"
                    )
                depth = 0
                end = None
                for j in range(i, len(stmt)):
                    if stmt[j] == ("SYM", "("):
                        depth += 1
                    elif stmt[j] == ("SYM", ")"):
                        depth -= 1
                        if depth == 0:
                            end = j
                            break
                if end is None:
                    raise ValueError(
                        f"{source_name}: unmatched '(' in CREATE TABLE {schema}.{table}"
                    )
                if any(_is_word(tok, "inherits") for tok in stmt[end + 1:]):
                    raise ValueError(
                        f"{source_name}: CREATE TABLE ... INHERITS is not "
                        f"supported statically for {schema}.{table}"
                    )
                cols: list[str] = []
                for elem in _split_top_level_commas(stmt[i + 1:end]):
                    if not elem:
                        continue
                    if _is_table_constraint_elem(elem):
                        if _is_word(elem[0], "like"):
                            raise ValueError(
                                f"{source_name}: CREATE TABLE ... (LIKE ...) "
                                f"is not supported statically for {schema}.{table}"
                            )
                        continue
                    if not _is_ident(elem[0]) or len(elem) < 2 or not _is_ident(elem[1]):
                        raise ValueError(
                            f"{source_name}: unexpected column definition in "
                            f"{schema}.{table}: {elem[:4]}"
                        )
                    col = elem[0][1]
                    if col in cols:
                        raise ValueError(
                            f"{source_name}: duplicate column {schema}.{table}.{col}"
                        )
                    cols.append(col)
                key = (schema, table)
                if if_not_exists and key in tables:
                    continue
                if key in tables:
                    raise ValueError(
                        f"{source_name}: duplicate CREATE TABLE {schema}.{table}"
                    )
                tables[key] = cols

            # ALTER TABLE [IF EXISTS] [ONLY] [schema.]table [*] <actions>
            elif _is_word(stmt[0], "alter") and len(stmt) > 1 and _is_word(stmt[1], "table"):
                i = 2
                if_exists = False
                if (
                    i + 1 < len(stmt)
                    and _is_word(stmt[i], "if")
                    and _is_word(stmt[i + 1], "exists")
                ):
                    if_exists = True
                    i += 2
                if i < len(stmt) and _is_word(stmt[i], "only"):
                    i += 1
                schema, table, i = _read_qname(stmt, i)
                # Optional PostgreSQL descendant marker: ALTER TABLE t * ...
                if i < len(stmt) and stmt[i] == ("SYM", "*"):
                    i += 1
                if is_system_schema(schema):
                    continue
                key = (schema, table)
                for act in _split_top_level_commas(stmt[i:]):
                    if not act:
                        continue
                    if _is_word(act[0], "inherit") or (
                        _is_word(act[0], "no") and len(act) > 1 and _is_word(act[1], "inherit")
                    ):
                        raise ValueError(
                            f"{source_name}: ALTER TABLE {schema}.{table} "
                            "INHERIT/NO INHERIT is refused statically"
                        )
                    if (
                        act[0][0] == "WORD"
                        and act[0][1] in ("attach", "detach")
                        and len(act) > 1
                        and _is_word(act[1], "partition")
                    ):
                        raise ValueError(
                            f"{source_name}: ALTER TABLE {schema}.{table} "
                            f"{act[0][1].upper()} PARTITION is refused statically"
                        )
                    if _is_word(act[0], "of") or (
                        _is_word(act[0], "not") and len(act) > 1 and _is_word(act[1], "of")
                    ):
                        raise ValueError(
                            f"{source_name}: ALTER TABLE {schema}.{table} "
                            "OF/NOT OF <type> is refused statically"
                        )
                    if _is_word(act[0], "add"):
                        if _is_add_constraint_action(act):
                            continue
                        k = 1
                        if k < len(act) and _is_word(act[k], "column"):
                            k += 1
                        col_if_not_exists = False
                        if (
                            k + 2 < len(act)
                            and _is_word(act[k], "if")
                            and _is_word(act[k + 1], "not")
                            and _is_word(act[k + 2], "exists")
                        ):
                            col_if_not_exists = True
                            k += 3
                        if k >= len(act) or not _is_ident(act[k]):
                            raise ValueError(
                                f"{source_name}: malformed ADD COLUMN on "
                                f"{schema}.{table}: {act[:5]}"
                            )
                        col = act[k][1]
                        if key not in tables:
                            if if_exists:
                                continue
                            raise ValueError(
                                f"{source_name}: ALTER TABLE on unknown {schema}.{table}"
                            )
                        if col in tables[key]:
                            if not col_if_not_exists:
                                raise ValueError(
                                    f"{source_name}: duplicate ADD COLUMN "
                                    f"{schema}.{table}.{col}"
                                )
                        else:
                            tables[key].append(col)
                    elif _is_word(act[0], "drop"):
                        k = 1
                        if k < len(act) and _is_word(act[k], "constraint"):
                            continue
                        if k < len(act) and _is_word(act[k], "column"):
                            k += 1
                        col_if_exists = False
                        if (
                            k + 1 < len(act)
                            and _is_word(act[k], "if")
                            and _is_word(act[k + 1], "exists")
                        ):
                            col_if_exists = True
                            k += 2
                        if k >= len(act) or not _is_ident(act[k]):
                            raise ValueError(
                                f"{source_name}: malformed DROP COLUMN on "
                                f"{schema}.{table}: {act[:5]}"
                            )
                        col = act[k][1]
                        if key not in tables:
                            if if_exists:
                                continue
                            raise ValueError(
                                f"{source_name}: ALTER TABLE DROP on unknown "
                                f"{schema}.{table}"
                            )
                        if col in tables[key]:
                            tables[key].remove(col)
                        elif not col_if_exists:
                            raise ValueError(
                                f"{source_name}: DROP unknown column "
                                f"{schema}.{table}.{col}"
                            )
                    elif _is_word(act[0], "rename"):
                        k = 1
                        if k < len(act) and _is_word(act[k], "constraint"):
                            continue
                        if k < len(act) and _is_word(act[k], "to"):
                            k += 1
                            if k >= len(act) or not _is_ident(act[k]):
                                raise ValueError(
                                    f"{source_name}: malformed RENAME TO on "
                                    f"{schema}.{table}: {act}"
                                )
                            new_table = act[k][1]
                            if key not in tables:
                                if if_exists:
                                    continue
                                raise ValueError(
                                    f"{source_name}: RENAME unknown table "
                                    f"{schema}.{table}"
                                )
                            tables[(schema, new_table)] = tables.pop(key)
                            table = new_table
                            key = (schema, new_table)
                            continue
                        if k < len(act) and _is_word(act[k], "column"):
                            k += 1
                        if (
                            k + 2 >= len(act)
                            or not _is_ident(act[k])
                            or not _is_word(act[k + 1], "to")
                            or not _is_ident(act[k + 2])
                        ):
                            raise ValueError(
                                f"{source_name}: malformed RENAME COLUMN on "
                                f"{schema}.{table}: {act}"
                            )
                        old_col = act[k][1]
                        new_col = act[k + 2][1]
                        if key not in tables:
                            if if_exists:
                                continue
                            raise ValueError(
                                f"{source_name}: RENAME COLUMN on unknown "
                                f"{schema}.{table}"
                            )
                        cols = tables[key]
                        if old_col not in cols:
                            raise ValueError(
                                f"{source_name}: RENAME unknown column "
                                f"{schema}.{table}.{old_col}"
                            )
                        if new_col in cols and new_col != old_col:
                            raise ValueError(
                                f"{source_name}: RENAME target already exists "
                                f"{schema}.{table}.{new_col}"
                            )
                        cols[cols.index(old_col)] = new_col
                    elif (
                        _is_word(act[0], "set")
                        and len(act) >= 3
                        and _is_word(act[1], "schema")
                        and _is_ident(act[2])
                    ):
                        new_schema = act[2][1]
                        if key not in tables:
                            if if_exists:
                                continue
                            raise ValueError(
                                f"{source_name}: SET SCHEMA on unknown "
                                f"{schema}.{table}"
                            )
                        cols = tables.pop(key)
                        if not is_system_schema(new_schema):
                            tables[(new_schema, table)] = cols
                        schema = new_schema
                        key = (new_schema, table)

            # DROP TABLE [IF EXISTS] [schema.]table [, ...]
            elif _is_word(stmt[0], "drop") and len(stmt) > 1 and _is_word(stmt[1], "table"):
                i = 2
                if_exists = False
                if (
                    i + 1 < len(stmt)
                    and _is_word(stmt[i], "if")
                    and _is_word(stmt[i + 1], "exists")
                ):
                    if_exists = True
                    i += 2
                for part in _split_top_level_commas(stmt[i:]):
                    if not part:
                        continue
                    schema, table, _ = _read_qname(part, 0)
                    if is_system_schema(schema):
                        continue
                    if (schema, table) in tables:
                        del tables[(schema, table)]
                    elif not if_exists:
                        raise ValueError(
                            f"{source_name}: DROP unknown table {schema}.{table}"
                        )

            # DROP SCHEMA [IF EXISTS] s1 [, s2 ...] [CASCADE|RESTRICT]
            elif _is_word(stmt[0], "drop") and len(stmt) > 1 and _is_word(stmt[1], "schema"):
                i = 2
                if (
                    i + 1 < len(stmt)
                    and _is_word(stmt[i], "if")
                    and _is_word(stmt[i + 1], "exists")
                ):
                    i += 2
                for part in _split_top_level_commas(stmt[i:]):
                    if not part or not _is_ident(part[0]):
                        continue
                    dropped_schema = part[0][1]
                    for key in [k for k in tables if k[0] == dropped_schema]:
                        del tables[key]
    return tables


def derive_columns_from_migrations(
    migrations_dir: pathlib.Path = MIGRATIONS_DIR,
) -> set[tuple[str, str, str]]:
    """Parse every numbered SQL migration and return `(schema, table, column)`."""
    sources = [
        (p.name, p.read_text(encoding="utf-8"))
        for p in sorted(migrations_dir.glob("[0-9]*.sql"))
    ]
    tables = derive_tables_from_sql(sources)
    return {
        (schema, table, col)
        for (schema, table), cols in tables.items()
        for col in cols
    }


def load_manifest(path: pathlib.Path = MANIFEST_PATH) -> dict:
    """Load `db/field_purposes.toml` via stdlib `tomllib`."""
    return tomllib.loads(path.read_text(encoding="utf-8"))


def _validate_purpose(fq: str, purpose: object) -> list[str]:
    """Validate that `purpose` is a concrete, visible, non-filler explanation.

    Refuses Unicode control/format/line/paragraph separators (`Cc`, `Cf`, `Zl`,
    `Zp`) and default-ignorable fillers (including CGJ `U+034F`, Khmer `Mn`
    `U+17B4`/`U+17B5`, variation selectors `U+FE00..U+FE0F`, `U+E0100..U+E01EF`,
    Hangul fillers, Braille blank), and strips combining marks (`Mn`, `Me`, `Mc`)
    before measuring length, distinct letters, word counts, runs, and filler words.
    """
    if not isinstance(purpose, str):
        return [f"{fq}: purpose must be a string"]
    if any(
        unicodedata.category(ch) in ("Cc", "Cf", "Zl", "Zp", "Cn", "Cs", "Co")
        for ch in purpose
    ) or _FORBIDDEN_PURPOSE_RE.search(purpose):
        return [
            f"{fq}: purpose contains forbidden control, format, separator, "
            "unassigned, or default-ignorable filler characters"
        ]
    if not has_visible_character(purpose):
        return [f"{fq}: purpose has no visible character"]

    # Strip all combining marks (Mn/Me/Mc), apply NFKC compatibility
    # normalization (folding fullwidth/math-italic confusables like "ＴＢＤ"
    # and "𝑝𝑙𝑎𝑐𝑒ℎ𝑜𝑙𝑑𝑒𝑟"), and re-strip combining marks NFKC may have emitted.
    base_text = "".join(
        ch for ch in purpose
        if unicodedata.category(ch) not in ("Mn", "Me", "Mc")
    )
    normalized = unicodedata.normalize("NFKC", base_text)
    normalized = "".join(
        ch for ch in normalized
        if unicodedata.category(ch) not in ("Mn", "Me", "Mc")
    )
    collapsed = " ".join(normalized.split())
    errs: list[str] = []
    if len(collapsed) < MIN_PURPOSE_LEN:
        errs.append(
            f"{fq}: purpose too short (< {MIN_PURPOSE_LEN} collapsed base chars): "
            f"{purpose!r}"
        )
    distinct_alpha = {ch.lower() for ch in collapsed if ch.isalpha()}
    if len(distinct_alpha) < 3:
        errs.append(
            f"{fq}: purpose must contain at least 3 distinct alphabetic "
            f"letters: {purpose!r}"
        )
    alpha_words = _ALPHA_WORD_RE.findall(collapsed)
    if len(alpha_words) < 2:
        errs.append(
            f"{fq}: purpose must contain at least 2 alphabetic words: "
            f"{purpose!r}"
        )
    if _REPEAT_CHAR_RE.search(collapsed):
        errs.append(
            f"{fq}: purpose contains a repeated-character run (>= 4): "
            f"{purpose!r}"
        )
    norm_tokens = [w.lower() for w in _WORD_RE.findall(collapsed)]
    banned_hits = sorted({w for w in norm_tokens if w in _BANNED_FILLER_TOKENS})
    if banned_hits:
        errs.append(
            f"{fq}: purpose contains banned filler token(s) {banned_hits}: "
            f"{purpose!r}"
        )
    elif norm_tokens and all(w in _TRIVIAL_FILLER_WORDS for w in norm_tokens):
        errs.append(
            f"{fq}: purpose consists solely of trivial filler words: "
            f"{purpose!r}"
        )
    return errs


def validate_manifest(
    manifest: dict,
    expected_columns: set[tuple[str, str, str]],
) -> list[str]:
    """Validate 100% bijection and entry schema; returns list of errors."""
    errors: list[str] = []
    if not isinstance(manifest, dict):
        return ["manifest root must be a TOML table"]

    expected_schemas = {s for s, _t, _c in expected_columns}
    manifest_columns: set[tuple[str, str, str]] = set()
    for schema, tables_map in sorted(manifest.items()):
        if is_system_schema(schema):
            errors.append(
                f"system schema {schema!r} must not appear in db/field_purposes.toml"
            )
            continue
        if not isinstance(tables_map, dict):
            errors.append(f"schema {schema!r} must map to a table of tables")
            continue
        if not tables_map:
            errors.append(f"{schema}: empty schema entry with no tables")
            continue
        if schema not in expected_schemas:
            errors.append(
                f"phantom/stale schema {schema!r}: "
                "schema has no persisted relations in the current migrated schema"
            )
        for table, cols_map in sorted(tables_map.items()):
            if not isinstance(cols_map, dict):
                errors.append(f"{schema}.{table} must map to a table of columns")
                continue
            if not cols_map:
                errors.append(f"{schema}.{table}: empty table entry with no columns")
                continue
            for col, entry in sorted(cols_map.items()):
                fq = f"{schema}.{table}.{col}"
                manifest_columns.add((schema, table, col))
                if not isinstance(entry, dict):
                    errors.append(f"{fq}: entry must be a TOML table")
                    continue
                keys = set(entry.keys())
                missing_keys = sorted(REQUIRED_ENTRY_KEYS - keys)
                extra_keys = sorted(keys - REQUIRED_ENTRY_KEYS)
                if missing_keys:
                    errors.append(f"{fq}: missing required keys {missing_keys}")
                if extra_keys:
                    errors.append(f"{fq}: unknown keys {extra_keys}")

                errors.extend(_validate_purpose(fq, entry.get("purpose")))

                data_class = entry.get("data_class")
                if not isinstance(data_class, str) or data_class not in DATA_CLASSES:
                    errors.append(
                        f"{fq}: invalid data_class {data_class!r}; "
                        f"must be one of {sorted(DATA_CLASSES)}"
                    )

                retention_basis = entry.get("retention_basis")
                if (
                    not isinstance(retention_basis, str)
                    or retention_basis not in RETENTION_BASES
                ):
                    errors.append(
                        f"{fq}: invalid retention_basis {retention_basis!r}; "
                        f"must be one of {sorted(RETENTION_BASES)}"
                    )

    for schema, table, col in sorted(expected_columns - manifest_columns):
        errors.append(
            f"undocumented column {schema}.{table}.{col}: "
            "every persisted relation column must declare purpose, data_class, "
            "and retention_basis in db/field_purposes.toml"
        )
    for schema, table, col in sorted(manifest_columns - expected_columns):
        errors.append(
            f"phantom/stale manifest entry {schema}.{table}.{col}: "
            "column does not exist in the current migrated schema"
        )
    return errors


def validate_permanent_member_data_ratchet(
    manifest: dict,
    pinned: frozenset[tuple[str, str, str]] = PERMANENT_MEMBER_DATA_COLUMNS,
) -> list[str]:
    """Exact-set ratchet on `member_contact`/`member_content` columns paired
    with `permanent_proof` retention.

    Fails closed if ANY new permanent member-data column is added, OR if a
    pinned column is made shreddable/removed without shrinking the ceiling.
    """
    observed = {
        (schema, table, col)
        for schema, tmap in manifest.items()
        if isinstance(tmap, dict)
        for table, cmap in tmap.items()
        if isinstance(cmap, dict)
        for col, entry in cmap.items()
        if isinstance(entry, dict)
        and entry.get("data_class") in ("member_contact", "member_content")
        and entry.get("retention_basis") in IMMUTABLE_RETENTION_BASES
    }
    errors: list[str] = []
    for s, t, c in sorted(observed - pinned):
        errors.append(
            f"permanent member-data ratchet expanded by {s}.{t}.{c}: "
            "new member_contact/member_content column paired with permanent_proof "
            "requires explicit founder/reviewer scrutiny"
        )
    for s, t, c in sorted(pinned - observed):
        errors.append(
            f"permanent member-data ratchet can shrink — remove {s}.{t}.{c} "
            "from PERMANENT_MEMBER_DATA_COLUMNS now that it is no longer permanently retained"
        )
    return errors


def validate_immutable_table_retentions(
    manifest: dict,
    no_delete_tables: set[tuple[str, str]],
    in_place_scrubbable: frozenset[tuple[str, str, str]] = IN_PLACE_SCRUBBABLE_COLUMNS,
) -> list[str]:
    """Verify every column on a table with an unconditional `ENABLE ALWAYS`
    `BEFORE DELETE` trigger honestly declares immutable retention (or is an
    explicitly trigger-verified in-place scrubbable column)."""
    errors: list[str] = []
    for schema, table in sorted(no_delete_tables):
        cols_map = manifest.get(schema, {}).get(table, {})
        for col, entry in sorted(cols_map.items()):
            rb = entry.get("retention_basis")
            key = (schema, table, col)
            if key in in_place_scrubbable:
                if rb != "member_record_redacted_on_deletion":
                    errors.append(
                        f"{schema}.{table}.{col}: trigger-scrubbed column must "
                        f"declare member_record_redacted_on_deletion, got {rb!r}"
                    )
            elif rb not in IMMUTABLE_RETENTION_BASES:
                errors.append(
                    f"{schema}.{table}.{col}: table has ENABLE ALWAYS no-DELETE "
                    f"trigger, contradicting retention_basis={rb!r} "
                    f"(expected one of {sorted(IMMUTABLE_RETENTION_BASES)})"
                )
    return errors


class FieldPurposeManifestStatic(unittest.TestCase):
    """Layer A (zero-DB): static migration DDL vs `db/field_purposes.toml`."""

    def test_manifest_exists_and_parses_as_toml(self):
        self.assertTrue(
            MANIFEST_PATH.is_file(),
            f"{MANIFEST_PATH.name} is missing under db/",
        )
        manifest = load_manifest(MANIFEST_PATH)
        self.assertEqual(set(manifest.keys()), {"spine", "intake_meta"})

    def test_manifest_matches_all_migration_columns_100_percent(self):
        derived = derive_columns_from_migrations(MIGRATIONS_DIR)
        self.assertGreater(len(derived), 500)
        self.assertEqual({s for s, _t, _c in derived}, {"spine", "intake_meta"})
        self.assertNotIn(("spine", "assignments", "assignment_id"), derived)
        self.assertNotIn(("spine", "deliveries", "delivery_id"), derived)
        self.assertNotIn(("spine", "work_orders", "retry_count"), derived)
        self.assertNotIn(("spine", "delivery_projections", "first_opened_at"), derived)
        self.assertNotIn(("spine", "delivery_projections", "open_count"), derived)
        self.assertIn(("spine", "delivery_projections", "first_fetched_at"), derived)
        self.assertIn(("spine", "delivery_projections", "fetch_count"), derived)

        manifest = load_manifest(MANIFEST_PATH)
        errors = validate_manifest(manifest, derived)
        self.assertEqual(
            errors,
            [],
            "db/field_purposes.toml drifted from db/migrations/*.sql:\n"
            + "\n".join(errors[:40]),
        )

    def test_permanent_member_data_ratchet_holds_exact_ceiling(self):
        manifest = load_manifest(MANIFEST_PATH)
        errors = validate_permanent_member_data_ratchet(manifest)
        self.assertEqual(
            errors,
            [],
            "permanent member-data ratchet mismatch:\n" + "\n".join(errors),
        )


class FieldPurposeManifestSelfTest(unittest.TestCase):
    """Layer A kill-table (zero-DB): prove every bypass and failure mode fails closed."""

    @staticmethod
    def _real_sources() -> list[tuple[str, str]]:
        return [
            (p.name, p.read_text(encoding="utf-8"))
            for p in sorted(MIGRATIONS_DIR.glob("[0-9]*.sql"))
        ]

    @staticmethod
    def _synthetic_manifest(columns: set[tuple[str, str, str]]) -> dict:
        manifest: dict = {}
        for schema, table, col in sorted(columns):
            manifest.setdefault(schema, {}).setdefault(table, {})[col] = {
                "purpose": f"Domain record field {table}.{col} required for response.",
                "data_class": "structural",
                "retention_basis": "case_lifecycle",
            }
        return manifest

    def test_catches_undocumented_column_added_via_alter_table(self):
        base_sources = self._real_sources()
        base_cols = {
            (s, t, c)
            for (s, t), cols in derive_tables_from_sql(base_sources).items()
            for c in cols
        }
        manifest = self._synthetic_manifest(base_cols)
        self.assertEqual(validate_manifest(manifest, base_cols), [])

        mutated_sources = base_sources + [
            ("9999_probe.sql", "ALTER TABLE spine.reports ADD COLUMN extra_note text;")
        ]
        mutated_cols = {
            (s, t, c)
            for (s, t), cols in derive_tables_from_sql(mutated_sources).items()
            for c in cols
        }
        errors = validate_manifest(manifest, mutated_cols)
        self.assertTrue(
            any("undocumented column spine.reports.extra_note" in e for e in errors),
            f"expected undocumented column error, got: {errors}",
        )

    def test_catches_table_in_any_non_system_schema_and_tracks_schema_moves_and_drops(self):
        sql = """
        CREATE SCHEMA analytics_extra;
        CREATE TABLE analytics_extra.leaked (member_note text NOT NULL);
        CREATE TABLE bare_public_table (id uuid PRIMARY KEY);
        CREATE SCHEMA pgxtemp;
        CREATE TABLE pgxtemp.people_leak (secret_phone text NOT NULL);
        CREATE SCHEMA temp_drop_me;
        CREATE TABLE temp_drop_me.moved_tbl (keep_col text);
        CREATE TABLE temp_drop_me.doomed_tbl (gone_col text);
        ALTER TABLE temp_drop_me.moved_tbl SET SCHEMA analytics_extra;
        DROP SCHEMA temp_drop_me CASCADE;
        """
        tables = derive_tables_from_sql([("0001_schemas.sql", sql)])
        self.assertEqual(
            tables,
            {
                ("analytics_extra", "leaked"): ["member_note"],
                ("analytics_extra", "moved_tbl"): ["keep_col"],
                ("pgxtemp", "people_leak"): ["secret_phone"],
                ("public", "bare_public_table"): ["id"],
            },
        )
        cols = {(s, t, c) for (s, t), clist in tables.items() for c in clist}
        manifest = self._synthetic_manifest({("public", "bare_public_table", "id")})
        errors = validate_manifest(manifest, cols)
        self.assertTrue(
            any("undocumented column pgxtemp.people_leak.secret_phone" in e for e in errors),
            f"expected pgxtemp column error, got: {errors}",
        )
        self.assertTrue(
            any("undocumented column analytics_extra.leaked.member_note" in e for e in errors),
            f"expected new-schema column error, got: {errors}",
        )
        self.assertTrue(
            any("undocumented column analytics_extra.moved_tbl.keep_col" in e for e in errors),
            f"expected SET SCHEMA column error, got: {errors}",
        )

    def test_fails_closed_on_all_15_sidekick_r1_static_sql_bypasses(self):
        # Explicit regression test for every single one of the 15 reproduced R1 bypasses
        refused_cases = [
            (
                "01_create_schema_inline_table",
                "CREATE SCHEMA pgxtemp CREATE TABLE people_leak (id uuid, secret_phone text);",
            ),
            (
                "02_alter_table_inherit",
                "CREATE TABLE spine.parent_t (a text); CREATE TABLE spine.child_t (b text); "
                "ALTER TABLE spine.child_t INHERIT spine.parent_t;",
            ),
            (
                "03_alter_table_attach_partition",
                "CREATE TABLE spine.p_parent (a text) PARTITION BY LIST (a); "
                "CREATE TABLE spine.p_child (a text); "
                "ALTER TABLE spine.p_parent ATTACH PARTITION spine.p_child FOR VALUES IN ('x');",
            ),
            (
                "04a_create_table_of_type",
                "CREATE TABLE spine.typed_tbl OF spine.some_type;",
            ),
            (
                "04b_alter_table_of_type",
                "CREATE TABLE spine.plain_t (a text); ALTER TABLE spine.plain_t OF spine.some_type;",
            ),
            (
                "04c_alter_type_add_attribute",
                "ALTER TYPE spine.some_type ADD ATTRIBUTE leaked text CASCADE;",
            ),
            (
                "05_alter_schema_rename",
                "ALTER SCHEMA spine RENAME TO spine_renamed;",
            ),
            (
                "06_alter_schema_if_exists",
                "ALTER SCHEMA IF EXISTS intake_meta OWNER TO postgres;",
            ),
            (
                "07_with_dml_named_cte_select_into",
                "WITH update AS (SELECT 1 AS secret) SELECT secret INTO public.sneaky FROM update;",
            ),
            (
                "09_do_multiline_string_continuation",
                "DO $$ BEGIN EXECUTE 'ALTER '\n'TABLE spine.cards ADD COLUMN sneaked text'; END $$;",
            ),
            (
                "10_do_escape_string_hex",
                r"DO $$ BEGIN EXECUTE E'\x41LTER TABLE spine.cards ADD COLUMN hex_col text'; END $$;",
            ),
            (
                "11_do_unicode_escape_string",
                r"DO $$ BEGIN EXECUTE U&'\0041LTER TABLE spine.cards ADD COLUMN u_col text'; END $$;",
            ),
            (
                "12_do_execute_concatenation",
                "DO $$ BEGIN EXECUTE 'ALTER ' || 'TABLE spine.cards ADD COLUMN cat_col text'; END $$;",
            ),
            (
                "13_do_action_keyword_table_name",
                "DO $$ BEGIN ALTER TABLE spine.owner ADD COLUMN sneaky text; END $$;",
            ),
            (
                "13b_do_action_keyword_table_name_add",
                "DO $$ BEGIN ALTER TABLE spine.add ADD COLUMN sneaky text; END $$;",
            ),
            (
                "14_do_set_search_path",
                "DO $$ BEGIN SET LOCAL search_path = public; END $$;",
            ),
            (
                "15a_select_set_config_search_path",
                "SELECT set_config('search_path', 'public', false);",
            ),
            (
                "15b_create_function_with_ddl",
                "CREATE FUNCTION spine.sneaky_fn() RETURNS void LANGUAGE plpgsql AS "
                "$$ BEGIN ALTER TABLE spine.cards ADD COLUMN fn_col text; END $$;",
            ),
            (
                "15c_create_function_with_dynamic_execute",
                "CREATE OR REPLACE FUNCTION spine.harden_graph_ri() RETURNS void LANGUAGE plpgsql AS "
                "$$ BEGIN EXECUTE pg_catalog.format('ALTER TABLE %I.%I %s', 'spine', 'cards', 'ADD COLUMN x text'); END $$;",
            ),
            # Attacker R2 regression cases (P0-1, P1-1, P1-2)
            (
                "r2_p0_do_execute_format_bare_pct_s",
                "DO $$ BEGIN EXECUTE format('%s', 'ALTER TABLE spine.reports ADD COLUMN fmt_s text'); END $$;",
            ),
            (
                "r2_p0_do_execute_format_select_semicolon_pct_s",
                "DO $$ BEGIN EXECUTE format('SELECT 1; %s', 'ALTER TABLE spine.reports ADD COLUMN fmt_s2 text'); END $$;",
            ),
            (
                "r2_p0_fn_execute_format_bare_pct_s",
                "CREATE FUNCTION spine.fmt_leak() RETURNS void LANGUAGE plpgsql AS "
                "$$ BEGIN EXECUTE format('%s', 'ALTER TABLE spine.reports ADD COLUMN fmt_fn text'); END $$;",
            ),
            # Attacker R3 P0 regression cases: SELECT...FROM %s smuggling & indirect width *N$
            (
                "r3_p0_select_from_pct_s_smuggling",
                "DO $$ BEGIN EXECUTE format('SELECT 1 FROM %s', "
                "'spine.reports; ALTER TABLE spine.reports ADD COLUMN smuggled text'); END $$;",
            ),
            (
                "r3_p0_format_indirect_width_pct_star_pos_s",
                "DO $$ BEGIN EXECUTE format('%*2$s', "
                "'ALTER TABLE spine.reports ADD COLUMN w_col text', 1); END $$;",
            ),
            (
                "r3_p0_format_flag_indirect_width_pos_s",
                "DO $$ BEGIN EXECUTE format('%1$-*2$s', "
                "'ALTER TABLE spine.reports ADD COLUMN w_col2 text', 1); END $$;",
            ),
            (
                "r2_p1_quoted_set_config_qualified",
                'SELECT pg_catalog."set_config"(\'search_path\', \'public\', false);',
            ),
            (
                "r2_p1_quoted_set_config_bare",
                'SELECT "set_config"(\'search_path\', \'public\', false);',
            ),
            (
                "r2_01_E_multiline_continuation",
                "DO E'BEGIN '\n'\\x41LTER TABLE spine.reports ADD COLUMN e_cont text; END';",
            ),
            (
                "r2_02_U_comment_before_uescape",
                "DO U&'BEGIN !0041LTER TABLE spine.reports ADD COLUMN u_cmt text; END' /* c */ UESCAPE '!';",
            ),
            (
                "r2_15_fn_language_before_as_quoted_body",
                "CREATE FUNCTION spine.q_fn() RETURNS void LANGUAGE plpgsql AS "
                "'BEGIN ALTER TABLE spine.reports ADD COLUMN q_body text; END';",
            ),
            (
                "r2_22_do_nested_parens_select_into",
                "DO $$ BEGIN (SELECT 1 INTO spine.p_leak); END $$;",
            ),
        ]
        for label, sql in refused_cases:
            with self.subTest(bypass=label):
                with self.assertRaises(ValueError, msg=f"bypass {label} was not refused"):
                    derive_tables_from_sql([("9999_bypass.sql", sql)])

        # Bypass #8 & R2 #03: Unicode quoted identifier U&"..." (with comment before UESCAPE)
        uident_sql = (
            "CREATE TABLE spine.u_tbl (id uuid PRIMARY KEY);\n"
            r'ALTER TABLE spine.u_tbl ADD COLUMN U&"sec\0072et" text;' + "\n"
            'ALTER TABLE spine.u_tbl ADD COLUMN U&"!0061lpha" /* c */ UESCAPE \'!\' text;'
        )
        self.assertEqual(
            derive_tables_from_sql([("9999_uident.sql", uident_sql)]),
            {("spine", "u_tbl"): ["id", "secret", "alpha"]},
        )

    def test_fails_closed_on_sidekick_r2_nested_blocks_depth_and_format_specifiers(self):
        # Side-Kick R2 P1-1 & P1-2: all 7 live-PG18 bypasses + depth>=3 + adjacent shapes
        refused_cases = [
            # P1-1: nested DO / CREATE FUNCTION / EXECUTE depth cap
            (
                "r2_p1_1_direct_nested_do",
                "DO $outer$ BEGIN DO $inner$ BEGIN "
                "CREATE TABLE spine.direct_nested_do (secret_phone text); "
                "END $inner$; END $outer$;",
            ),
            (
                "r2_p1_1_execute_nested_do",
                "DO $outer$ BEGIN EXECUTE $mid$ DO $inner$ BEGIN "
                "CREATE TABLE spine.exec_nested_do (secret_phone text); "
                "END $inner$; $mid$; END $outer$;",
            ),
            (
                "r2_p1_1_create_function_inside_do",
                "DO $outer$ BEGIN CREATE FUNCTION spine.mk_hidden_tbl() RETURNS void "
                "LANGUAGE plpgsql AS $fn$ BEGIN "
                "CREATE TABLE spine.fn_in_do_leak (secret_phone text); "
                "END $fn$; PERFORM spine.mk_hidden_tbl(); END $outer$;",
            ),
            (
                "r2_p1_1_do_inside_create_function",
                "CREATE FUNCTION spine.run_do_hidden() RETURNS void LANGUAGE plpgsql AS $fn$ "
                "BEGIN DO $inner$ BEGIN "
                "CREATE TABLE spine.do_in_fn_leak (secret_phone text); "
                "END $inner$; END $fn$;",
            ),
            (
                "r2_p1_1_execute_depth_ge_3_fails_closed",
                "DO $d0$ BEGIN EXECUTE $d1$ DO $d2$ BEGIN EXECUTE $d3$ "
                "DO $d4$ BEGIN PERFORM 1; END $d4$; $d3$; END $d2$; $d1$; END $d0$;",
            ),
            (
                "r2_p1_1_create_trigger_inside_do",
                "DO $outer$ BEGIN CREATE TRIGGER t_sneak AFTER INSERT ON spine.reports "
                "FOR EACH ROW EXECUTE FUNCTION spine.some_fn(); END $outer$;",
            ),
            # P1-2: positional / width format specifiers & pg_catalog.format & unknown ALTER action
            (
                "r2_p1_2_format_positional_pct_1_I",
                "DO $outer$ BEGIN EXECUTE format("
                "'ALTER TABLE spine.%1$I ADD COLUMN pos_fmt_leak text', 'reports'); END $outer$;",
            ),
            (
                "r2_p1_2_format_width_pct_minus_1_I",
                "DO $outer$ BEGIN EXECUTE format("
                "'ALTER TABLE spine.%-1I ADD COLUMN width_fmt_leak text', 'reports'); END $outer$;",
            ),
            (
                "r2_p1_2_pg_catalog_format_positional_pct_1_I",
                "DO $outer$ BEGIN EXECUTE pg_catalog.format("
                "'ALTER TABLE spine.%1$I ADD COLUMN pgcat_pos_leak text', 'reports'); END $outer$;",
            ),
            (
                "r2_p1_2_quoted_pg_catalog_format_positional",
                'DO $outer$ BEGIN EXECUTE "pg_catalog"."format"('
                "'ALTER TABLE spine.%1$I ADD COLUMN q_pgcat_leak text', 'reports'); END $outer$;",
            ),
            (
                "r2_p1_2_alter_table_unknown_action_fails_closed",
                "DO $outer$ BEGIN EXECUTE format("
                "'ALTER TABLE spine.%1$I SET LOGGED', 'reports'); END $outer$;",
            ),
            (
                "r2_p1_2_create_table_via_format",
                "DO $outer$ BEGIN EXECUTE format("
                "'CREATE TABLE %1$I.%2$I (secret_col text)', 'spine', 'fmt_tbl'); END $outer$;",
            ),
            (
                "r2_p1_2_create_matview_via_pg_catalog_format",
                "DO $outer$ BEGIN EXECUTE pg_catalog.format("
                "'CREATE MATERIALIZED VIEW %1$I.%2$I AS SELECT 1 AS x', 'spine', 'fmt_mv'); END $outer$;",
            ),
            (
                "r2_p1_2_alter_type_via_format",
                "DO $outer$ BEGIN EXECUTE format("
                "'ALTER TYPE spine.%1$I ADD ATTRIBUTE leaked text', 'my_t'); END $outer$;",
            ),
            (
                "r2_redteam_format_do_pct_L",
                "DO $outer$ BEGIN EXECUTE format('DO %L', "
                "'BEGIN CREATE TABLE spine.do_pct_l (a text); END'); END $outer$;",
            ),
            (
                "r2_redteam_format_set_config_pct_L",
                "DO $outer$ BEGIN EXECUTE format('SELECT set_config(%L, %L, false)', "
                "'search_path', 'public'); END $outer$;",
            ),
            # Pre-push R3 final items (P0-1, P1-1): EXECUTE function/procedure var & CREATE EXTENSION
            (
                "r3_final_execute_function_var_in_do",
                "DO $$ DECLARE function text := 'ALTER TABLE spine.reports ADD COLUMN f text'; "
                "BEGIN EXECUTE function; END $$;",
            ),
            (
                "r3_final_execute_procedure_var_in_do",
                "DO $$ DECLARE procedure text := 'ALTER TABLE spine.reports ADD COLUMN p text'; "
                "BEGIN EXECUTE procedure; END $$;",
            ),
            (
                "r3_final_execute_function_var_in_create_function",
                "CREATE FUNCTION spine.exec_var_fn() RETURNS void LANGUAGE plpgsql AS $$ "
                "DECLARE function text := 'ALTER TABLE spine.reports ADD COLUMN f2 text'; "
                "BEGIN EXECUTE function; END $$;",
            ),
            (
                "r3_final_create_extension_top_level",
                "CREATE EXTENSION evil_ext;",
            ),
            (
                "r3_final_create_extension_if_not_exists_top_level",
                "CREATE EXTENSION IF NOT EXISTS evil_ext;",
            ),
            (
                "r3_final_create_extension_inside_do",
                "DO $$ BEGIN CREATE EXTENSION pgcrypto; END $$;",
            ),
        ]
        for label, sql in refused_cases:
            with self.subTest(bypass=label):
                with self.assertRaises(ValueError, msg=f"bypass {label} was not refused"):
                    derive_tables_from_sql([("9999_r2_bypass.sql", sql)])

        # P2-1: `%-1I` parses cleanly (`("NUM", "1I")`), so ADD COLUMN fails specifically on `'add'`
        with self.assertRaisesRegex(ValueError, "'add'"):
            derive_tables_from_sql([
                (
                    "9999_width_add.sql",
                    "DO $$ BEGIN EXECUTE pg_catalog.format("
                    "'ALTER TABLE spine.%-1I ADD COLUMN width_leak text', 'reports'); END $$;",
                )
            ])

        # Safe positive controls: ON CONFLICT ... DO NOTHING / DO UPDATE inside a function,
        # EXECUTE pg_catalog.format with `%1$I.%2$I` and `%-1I` ENABLE ALWAYS TRIGGER,
        # and top-level `CREATE EXTENSION IF NOT EXISTS pgcrypto`.
        safe_sql = """
        CREATE EXTENSION IF NOT EXISTS pgcrypto;
        CREATE FUNCTION spine.safe_upsert_helper() RETURNS void LANGUAGE plpgsql AS $$
        BEGIN
            INSERT INTO spine.sample_safe (id) VALUES (gen_random_uuid())
            ON CONFLICT (id) DO NOTHING;
        END $$;
        DO $$
        BEGIN
            EXECUTE pg_catalog.format(
                'ALTER TABLE %1$I.%2$I ENABLE ALWAYS TRIGGER %3$I',
                'spine', 'sample_safe', 'trg_one'
            );
            EXECUTE pg_catalog.format(
                'ALTER TABLE spine.%-1I ENABLE ALWAYS TRIGGER trg_two',
                'sample_safe'
            );
        END $$;
        """
        self.assertEqual(derive_tables_from_sql([("0001_safe.sql", safe_sql)]), {})

    def test_fails_closed_on_materialized_view_foreign_table_and_select_into(self):
        cases = [
            (
                "materialized_view",
                "CREATE MATERIALIZED VIEW public.mv_leak AS SELECT 1 AS secret;",
            ),
            (
                "foreign_table",
                "CREATE FOREIGN TABLE spine.ext_feed (secret text) SERVER srv;",
            ),
            (
                "select_into",
                "SELECT 1 AS body INTO spine.copied_sample;",
            ),
            (
                "select_into_unlogged",
                "SELECT 1 AS a INTO UNLOGGED TABLE public.unlogged_copy;",
            ),
            (
                "with_select_into",
                "WITH cte AS (SELECT 1 AS a) SELECT a INTO public.cte_copy FROM cte;",
            ),
        ]
        for label, sql in cases:
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    derive_tables_from_sql([("9999_probe.sql", sql)])

    def test_cures_all_sql_lexer_and_parser_bypasses(self):
        # CR-terminated `--` comment must not swallow the following ALTER TABLE
        cr_sql = (
            "CREATE TABLE spine.cr_tbl (id uuid PRIMARY KEY);\n"
            "-- harmless comment\rALTER TABLE spine.cr_tbl ADD COLUMN sneaked text;\n"
        )
        self.assertEqual(
            derive_tables_from_sql([("0001_cr.sql", cr_sql)]),
            {("spine", "cr_tbl"): ["id", "sneaked"]},
        )

        # Top-level SET search_path and SET SCHEMA fail closed
        for bad_set in (
            "SET search_path = spine, public;",
            "SET LOCAL search_path TO spine;",
            "SET SESSION SCHEMA 'spine';",
            "SET SCHEMA 'public';",
        ):
            with self.subTest(sql=bad_set):
                with self.assertRaises(ValueError):
                    derive_tables_from_sql([("9999_set.sql", bad_set)])

        # Non-DDL DO blocks (like 0034's trigger hardening) stay admitted
        benign_do = (
            "CREATE TABLE spine.ok_tbl (id uuid PRIMARY KEY);\n"
            "DO $$ BEGIN EXECUTE format("
            "'ALTER TABLE spine.%I ENABLE ALWAYS TRIGGER %I', 'ok_tbl', 'trg');"
            " END $$;"
        )
        self.assertEqual(
            derive_tables_from_sql([("0001_ok_do.sql", benign_do)]),
            {("spine", "ok_tbl"): ["id"]},
        )

        # ALTER TABLE ... * descendant marker
        star_sql = (
            "CREATE TABLE spine.star_tbl (id uuid PRIMARY KEY);\n"
            "ALTER TABLE spine.star_tbl * ADD COLUMN star_col text;\n"
        )
        self.assertEqual(
            derive_tables_from_sql([("0001_star.sql", star_sql)]),
            {("spine", "star_tbl"): ["id", "star_col"]},
        )

        # Unquoted column named `exclude` vs real `EXCLUDE USING` constraint
        exclude_sql = """
        CREATE TABLE spine.excl_tbl (
            id uuid PRIMARY KEY,
            exclude boolean NOT NULL DEFAULT false,
            EXCLUDE USING gist (id WITH =)
        );
        ALTER TABLE spine.excl_tbl ADD EXCLUDE (id WITH =);
        CREATE TABLE spine.excl_add (id uuid PRIMARY KEY);
        ALTER TABLE spine.excl_add ADD exclude text;
        """
        self.assertEqual(
            derive_tables_from_sql([("0001_excl.sql", exclude_sql)]),
            {
                ("spine", "excl_tbl"): ["id", "exclude"],
                ("spine", "excl_add"): ["id", "exclude"],
            },
        )

    def test_catches_phantom_entry_and_empty_table_or_schema_entries(self):
        base_cols = derive_columns_from_migrations(MIGRATIONS_DIR)
        manifest = self._synthetic_manifest(base_cols)
        manifest["spine"]["reports"]["phantom_field"] = {
            "purpose": "Phantom field never created by any migration.",
            "data_class": "structural",
            "retention_basis": "case_lifecycle",
        }
        errors = validate_manifest(manifest, base_cols)
        self.assertTrue(
            any("phantom/stale manifest entry spine.reports.phantom_field" in e for e in errors),
            f"expected phantom entry error, got: {errors}",
        )

        manifest_empty_tbl = self._synthetic_manifest({("spine", "reports", "card_id")})
        manifest_empty_tbl["spine"]["empty_ghost"] = {}
        err_tbl = validate_manifest(manifest_empty_tbl, {("spine", "reports", "card_id")})
        self.assertTrue(
            any("spine.empty_ghost: empty table entry with no columns" in e for e in err_tbl),
            f"expected empty table error, got: {err_tbl}",
        )

        manifest_empty_schema = self._synthetic_manifest({("spine", "reports", "card_id")})
        manifest_empty_schema["ghost_schema"] = {}
        err_schema = validate_manifest(manifest_empty_schema, {("spine", "reports", "card_id")})
        self.assertTrue(
            any("ghost_schema: empty schema entry with no tables" in e for e in err_schema),
            f"expected empty schema error, got: {err_schema}",
        )

    def test_catches_blank_invisible_combining_separator_filler_and_degenerate_purposes(self):
        base_cols = {("spine", "reports", "content_text")}
        bad_purposes = [
            "",
            "    \t\n  ",
            "\u200b" * 24,
            "\ufeff\u200d   ",
            "too short",
            "a" + "\u200b" * 20,
            # Side-Kick R1 P1 repros: Mn padding, Khmer Mn, CGJ-split TBD, Zl/Zp
            "ab\u034f\ufe00\ufe01\ufe02\ufe03\ufe04\ufe05\ufe06 cd",
            "ab\u0301\u0302\u0303\u0304\u0305\u0306\u0307\u0308 cd",
            "ab\u17b4\u17b5\u17b4\u17b5\u17b4\u17b5\u17b4\u17b5 cd",
            "T\u034fBD place\u034fholder",
            "T\u0301BD place\u0301holder",
            "Valid purpose text\u2028with line separator",
            "Valid purpose text\u2029with paragraph separator",
            # Attacker R2 P1-4 repros: NFKC fullwidth, math-italic (real U+210E), & unassigned U+1D455
            "\uff34\uff22\uff24 \uff50\uff4c\uff41\uff43\uff45\uff48\uff4f\uff4c\uff44\uff45\uff52",
            "\U0001d45d\U0001d459\U0001d44e\U0001d450\U0001d452\u210e\U0001d45c\U0001d459\U0001d451\U0001d452\U0001d45f \U0001d461\U0001d452\U0001d465\U0001d461",
            "\U0001d45d\U0001d459\U0001d44e\U0001d450\U0001d452\U0001d455\U0001d45c\U0001d459\U0001d451\U0001d452\U0001d45f \U0001d461\U0001d452\U0001d465\U0001d461",
            "Valid purpose text\u202e with bidi override",
            "Valid purpose text\u3164 with hangul filler",
            "Valid purpose text\u2800 with braille blank",
            "Valid purpose text\nwith newline",
            "a            b",
            "aaaaaaaaaaaa aaaa",
            "ababab ababab",
            "abcdefghijklmno",
            "TBD fill this purpose later",
            "TODO explain why this exists",
            "This is a placeholder for now",
            "FIXME document this column",
            "n/a for this record",
            "data field column value",
            "unknown misc stuff",
            "Tracks something....",
            "xxxx marks a condition",
            12345,
        ]
        for bad in bad_purposes:
            with self.subTest(purpose=bad):
                manifest = self._synthetic_manifest(base_cols)
                manifest["spine"]["reports"]["content_text"]["purpose"] = bad
                errors = validate_manifest(manifest, base_cols)
                self.assertTrue(
                    any("spine.reports.content_text: purpose" in e for e in errors),
                    f"expected purpose error for {bad!r}, got: {errors}",
                )

    def test_catches_permanent_member_data_ratchet_expansion_and_shrink(self):
        real_manifest = load_manifest(MANIFEST_PATH)
        self.assertEqual(validate_permanent_member_data_ratchet(real_manifest), [])

        # Expansion via permanent_proof AND via campus_configuration (R2 P1-3)
        for imm_basis in ("permanent_proof", "campus_configuration"):
            with self.subTest(retention_basis=imm_basis):
                expanded = copy.deepcopy(real_manifest)
                expanded["spine"]["reports"]["content_text"]["retention_basis"] = imm_basis
                exp_errs = validate_permanent_member_data_ratchet(expanded)
                self.assertTrue(
                    any("ratchet expanded by spine.reports.content_text" in e for e in exp_errs),
                    f"expected ratchet expansion error for {imm_basis}, got: {exp_errs}",
                )

        # Trigger block-comment stripping (R2 P2-1)
        self.assertTrue(
            forbids_delete_unconditionally(
                "BEGIN /* block comment */ RAISE EXCEPTION 'kept'; END"
            )
        )
        self.assertTrue(
            forbids_delete_unconditionally(
                "BEGIN /* RETURN OLD; */ RAISE EXCEPTION 'kept'; END"
            )
        )

        # Shrink: making a pinned column shreddable must require lowering the ceiling
        shrunk = copy.deepcopy(real_manifest)
        shrunk["spine"]["member_contacts"]["endpoint"]["retention_basis"] = (
            "member_record_redacted_on_deletion"
        )
        shr_errs = validate_permanent_member_data_ratchet(shrunk)
        self.assertTrue(
            any("ratchet can shrink" in e and "spine.member_contacts.endpoint" in e for e in shr_errs),
            f"expected ratchet shrink error, got: {shr_errs}",
        )

    def test_catches_immutable_table_retention_contradiction(self):
        real_manifest = load_manifest(MANIFEST_PATH)
        mutated = copy.deepcopy(real_manifest)
        mutated["spine"]["member_contacts"]["endpoint"]["retention_basis"] = (
            "member_record_redacted_on_deletion"
        )
        errs = validate_immutable_table_retentions(
            mutated, {("spine", "member_contacts")}
        )
        self.assertTrue(
            any("spine.member_contacts.endpoint" in e and "no-DELETE" in e for e in errs),
            f"expected no-DELETE contradiction error, got: {errs}",
        )

    def test_catches_invalid_data_class(self):
        base_cols = {("spine", "reports", "content_text")}
        manifest = self._synthetic_manifest(base_cols)
        manifest["spine"]["reports"]["content_text"]["data_class"] = "unclassified_pii"
        errors = validate_manifest(manifest, base_cols)
        self.assertTrue(
            any("invalid data_class" in e for e in errors),
            f"expected invalid data_class error, got: {errors}",
        )

    def test_catches_invalid_retention_basis(self):
        base_cols = {("spine", "reports", "content_text")}
        manifest = self._synthetic_manifest(base_cols)
        manifest["spine"]["reports"]["content_text"]["retention_basis"] = "indefinite"
        errors = validate_manifest(manifest, base_cols)
        self.assertTrue(
            any("invalid retention_basis" in e for e in errors),
            f"expected invalid retention_basis error, got: {errors}",
        )

    def test_catches_unknown_and_missing_entry_keys(self):
        base_cols = {("spine", "reports", "content_text")}
        manifest = self._synthetic_manifest(base_cols)
        manifest["spine"]["reports"]["content_text"]["owner"] = "ops"
        errors = validate_manifest(manifest, base_cols)
        self.assertTrue(
            any("unknown keys ['owner']" in e for e in errors),
            f"expected unknown keys error, got: {errors}",
        )

        manifest2 = self._synthetic_manifest(base_cols)
        del manifest2["spine"]["reports"]["content_text"]["retention_basis"]
        errors2 = validate_manifest(manifest2, base_cols)
        self.assertTrue(
            any("missing required keys ['retention_basis']" in e for e in errors2),
            f"expected missing keys error, got: {errors2}",
        )

    def test_catches_rename_column_leaving_old_name_stale(self):
        base_sources = self._real_sources()
        base_cols = {
            (s, t, c)
            for (s, t), cols in derive_tables_from_sql(base_sources).items()
            for c in cols
        }
        manifest = self._synthetic_manifest(base_cols)
        mutated_sources = base_sources + [
            (
                "9999_rename.sql",
                "ALTER TABLE spine.reports RENAME COLUMN content_text TO body_text;",
            )
        ]
        mutated_cols = {
            (s, t, c)
            for (s, t), cols in derive_tables_from_sql(mutated_sources).items()
            for c in cols
        }
        errors = validate_manifest(manifest, mutated_cols)
        self.assertTrue(
            any("undocumented column spine.reports.body_text" in e for e in errors),
            f"expected missing renamed target error, got: {errors}",
        )
        self.assertTrue(
            any("phantom/stale manifest entry spine.reports.content_text" in e for e in errors),
            f"expected stale old column error, got: {errors}",
        )

    def test_catches_drop_column_leaving_stale_manifest_entry(self):
        base_sources = self._real_sources()
        base_cols = {
            (s, t, c)
            for (s, t), cols in derive_tables_from_sql(base_sources).items()
            for c in cols
        }
        manifest = self._synthetic_manifest(base_cols)
        mutated_sources = base_sources + [
            ("9999_drop.sql", "ALTER TABLE spine.reports DROP COLUMN intake_priority;")
        ]
        mutated_cols = {
            (s, t, c)
            for (s, t), cols in derive_tables_from_sql(mutated_sources).items()
            for c in cols
        }
        errors = validate_manifest(manifest, mutated_cols)
        self.assertTrue(
            any("phantom/stale manifest entry spine.reports.intake_priority" in e for e in errors),
            f"expected stale dropped column error, got: {errors}",
        )

    def test_lexer_and_parser_handle_comments_quotes_renames_and_arrays(self):
        sql = """
        -- ALTER TABLE spine.fake ADD COLUMN nope text;
        /* outer /* nested ALTER TABLE spine.fake ADD COLUMN nope2 text; */ still comment */
        CREATE TABLE spine.sample (
            id uuid PRIMARY KEY,
            "check" text NOT NULL DEFAULT E'it\\'s /* not a comment */',
            tags uuid[] NOT NULL DEFAULT ARRAY[gen_random_uuid(), gen_random_uuid()],
            CONSTRAINT chk_nonempty CHECK ("check" <> $tag$ALTER TABLE spine.sample ADD COLUMN fake text;$tag$)
        );
        ALTER TABLE spine.sample
            ADD COLUMN extra text,
            RENAME COLUMN extra TO renamed_extra;
        ALTER TABLE spine.sample ADD shorthand_col integer;
        ALTER TABLE spine.sample RENAME shorthand_col TO kept_col;
        ALTER TABLE spine.sample ADD temp_col text;
        ALTER TABLE spine.sample DROP temp_col;
        ALTER TABLE spine.sample RENAME TO sample_v2;
        CREATE TABLE spine.ephemeral (id uuid PRIMARY KEY);
        DROP TABLE spine.ephemeral;
        """
        tables = derive_tables_from_sql([("0001_test.sql", sql)])
        self.assertEqual(
            tables,
            {("spine", "sample_v2"): ["id", "check", "tags", "renamed_extra", "kept_col"]},
        )

    def test_real_manifest_catches_planted_mutation(self):
        """Drive the real `db/field_purposes.toml` copy with a planted mutation."""
        real_manifest = load_manifest(MANIFEST_PATH)
        real_cols = derive_columns_from_migrations(MIGRATIONS_DIR)
        mutated = copy.deepcopy(real_manifest)
        del mutated["spine"]["reports"]["content_text"]
        errors = validate_manifest(mutated, real_cols)
        self.assertTrue(
            any("undocumented column spine.reports.content_text" in e for e in errors),
            f"expected undocumented column error on real manifest copy, got: {errors}",
        )


if __name__ == "__main__":
    unittest.main()
