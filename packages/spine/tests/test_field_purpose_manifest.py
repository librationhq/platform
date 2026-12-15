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
    ("spine", "legal_holds", "scope"),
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

# Cyrillic, Greek, and Latin-extended visual homoglyphs folded to ASCII Latin
# before checking filler tokens, distinct letters, and repeated-char runs.
_CONFUSABLE_TO_LATIN = str.maketrans({
    # Cyrillic uppercase & lowercase
    "\u0410": "A", "\u0430": "a",  # А / а
    "\u0412": "B", "\u0432": "b",  # В / в
    "\u0421": "C", "\u0441": "c",  # С / с
    "\u0500": "D", "\u0501": "d",  # Ԁ / ԁ
    "\u0415": "E", "\u0435": "e",  # Е / е
    "\u0401": "E", "\u0451": "e",  # Ё / ё
    "\u0404": "E", "\u0454": "e",  # Є / є
    "\u050c": "G", "\u050d": "g",  # Ԍ / ԍ
    "\u041d": "H", "\u043d": "h",  # Н / н
    "\u04ba": "H", "\u04bb": "h",  # Һ / һ
    "\u0406": "I", "\u0456": "i",  # І / і
    "\u0407": "I", "\u0457": "i",  # Ї / ї
    "\u04c0": "I", "\u04cf": "l",  # Ӏ / ӏ
    "\u0408": "J", "\u0458": "j",  # Ј / ј
    "\u041a": "K", "\u043a": "k",  # К / к
    "\u041c": "M", "\u043c": "m",  # М / м
    "\u041e": "O", "\u043e": "o",  # О / о
    "\u04e8": "O", "\u04e9": "o",  # Ө / ө
    "\u0420": "P", "\u0440": "p",  # Р / р
    "\u051a": "Q", "\u051b": "q",  # Ԛ / ԛ
    "\u0405": "S", "\u0455": "s",  # Ѕ / ѕ
    "\u0422": "T", "\u0442": "t",  # Т / т
    "\u0423": "Y", "\u0443": "y",  # У / у
    "\u04ae": "Y", "\u04af": "y",  # Ү / ү
    "\u0474": "V", "\u0475": "v",  # Ѵ / ѵ
    "\u051c": "W", "\u051d": "w",  # Ԝ / ԝ
    "\u0425": "X", "\u0445": "x",  # Х / х
    # Greek uppercase & lowercase
    "\u0391": "A", "\u03b1": "a",  # Α / α
    "\u0392": "B", "\u03b2": "b",  # Β / β
    "\u0395": "E", "\u03b5": "e",  # Ε / ε
    "\u0396": "Z", "\u03b6": "z",  # Ζ / ζ
    "\u0397": "H", "\u03b7": "n",  # Η / η
    "\u0399": "I", "\u03b9": "i",  # Ι / ι
    "\u039a": "K", "\u03ba": "k",  # Κ / κ
    "\u039c": "M", "\u03bc": "m",  # Μ / μ
    "\u039d": "N", "\u03bd": "v",  # Ν / ν
    "\u039f": "O", "\u03bf": "o",  # Ο / ο
    "\u03a1": "P", "\u03c1": "p",  # Ρ / ρ
    "\u03f9": "C", "\u03f2": "c",  # Ϲ / ϲ
    "\u03a4": "T", "\u03c4": "t",  # Τ / τ
    "\u03a5": "Y", "\u03c5": "u",  # Υ / υ
    "\u03a7": "X", "\u03c7": "x",  # Χ / χ
    # Latin lookalikes
    "\u0131": "i",  # dotless i
    "\u017f": "s",  # long s
})


def _letter_script(ch: str) -> str:
    """Coarse Unicode script tag (`LATIN`, `CYRILLIC`, `GREEK`, etc.)."""
    name = unicodedata.name(ch, "")
    return name.split(" ", 1)[0] if name else "UNKNOWN"


def _has_mixed_script_word(text: str) -> bool:
    """True if any alphabetic word mixes Latin with another script (e.g. Cyrillic/Greek)."""
    for word in _ALPHA_WORD_RE.findall(text):
        scripts = {_letter_script(ch) for ch in word if ch.isalpha()}
        if len(scripts) > 1 and "LATIN" in scripts:
            return True
    return False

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


_NON_ABORTING_RAISE_LEVELS = frozenset({
    "debug",
    "log",
    "info",
    "notice",
    "warning",
})


def _is_aborting_raise(tokens: list[tuple[str, str]], idx: int) -> bool:
    """True when `tokens[idx]` starts an aborting PL/pgSQL `RAISE` statement.

    In PostgreSQL, omitted level defaults to `EXCEPTION` (`RAISE '...'`,
    `RAISE USING ...`, `RAISE condition_name`, `RAISE SQLSTATE '...'`, bare
    `RAISE;`). Only `DEBUG`/`LOG`/`INFO`/`NOTICE`/`WARNING` do not abort.
    """
    if not _is_word(tokens[idx], "raise"):
        return False
    if idx > 0 and tokens[idx - 1] == ("SYM", "."):
        return False
    if idx + 1 >= len(tokens):
        return True
    nxt = tokens[idx + 1]
    if nxt in (("SYM", ":"), ("SYM", "=")):
        return False
    if nxt[0] == "WORD" and nxt[1] in _NON_ABORTING_RAISE_LEVELS:
        return False
    return True


def _is_eh_refuse_perform(tokens: list[tuple[str, str]], idx: int) -> bool:
    """True when `tokens[idx]` starts `PERFORM spine.eh_refuse(...)`."""
    return (
        idx + 3 < len(tokens)
        and _is_word(tokens[idx], "perform")
        and _is_ident(tokens[idx + 1]) and tokens[idx + 1][1] == "spine"
        and tokens[idx + 2] == ("SYM", ".")
        and _is_ident(tokens[idx + 3]) and tokens[idx + 3][1] == "eh_refuse"
    )


def _strip_outer_parens(tokens: list[tuple[str, str]]) -> list[tuple[str, str]]:
    while len(tokens) >= 2 and tokens[0] == ("SYM", "(") and tokens[-1] == ("SYM", ")"):
        if _skip_parens(tokens, 0) == len(tokens):
            tokens = tokens[1:-1]
        else:
            break
    return tokens


def _split_top_level_keyword(
    tokens: list[tuple[str, str]], keyword: str,
) -> list[list[tuple[str, str]]]:
    parts: list[list[tuple[str, str]]] = []
    cur: list[tuple[str, str]] = []
    depth = 0
    for tok in tokens:
        if tok == ("SYM", "("):
            depth += 1
            cur.append(tok)
        elif tok == ("SYM", ")"):
            depth = max(0, depth - 1)
            cur.append(tok)
        elif depth == 0 and _is_word(tok, keyword):
            parts.append(cur)
            cur = []
        else:
            cur.append(tok)
    if parts:
        parts.append(cur)
    return parts


def _eval_tg_op_for_delete(cond: list[tuple[str, str]]) -> bool | None:
    """Evaluate a PL/pgSQL boolean condition under `TG_OP = 'DELETE'`.

    Returns `True` if definitely true on DELETE, `False` if definitely false on
    DELETE, or `None` if it depends on runtime row/table state.
    """
    cond = _strip_outer_parens(cond)
    if not cond:
        return None
    or_parts = _split_top_level_keyword(cond, "or")
    if or_parts:
        vals = [_eval_tg_op_for_delete(p) for p in or_parts]
        if any(v is True for v in vals):
            return True
        if all(v is False for v in vals):
            return False
        return None
    and_parts = _split_top_level_keyword(cond, "and")
    if and_parts:
        vals = [_eval_tg_op_for_delete(p) for p in and_parts]
        if any(v is False for v in vals):
            return False
        if all(v is True for v in vals):
            return True
        return None
    if _is_word(cond[0], "not"):
        inner = _eval_tg_op_for_delete(cond[1:])
        return None if inner is None else (not inner)

    # TG_OP = 'X' | 'X' = TG_OP (case-sensitive in PostgreSQL: TG_OP is always 'DELETE')
    if len(cond) == 3 and cond[1] == ("SYM", "="):
        if _is_word(cond[0], "tg_op") and cond[2][0] == "STRING":
            return cond[2][1] == "DELETE"
        if cond[0][0] == "STRING" and _is_word(cond[2], "tg_op"):
            return cond[0][1] == "DELETE"
    # LOWER(TG_OP) = 'delete' | UPPER(TG_OP) = 'DELETE'
    if (
        len(cond) == 6
        and cond[1] == ("SYM", "(")
        and _is_word(cond[2], "tg_op")
        and cond[3] == ("SYM", ")")
        and cond[4] == ("SYM", "=")
        and cond[5][0] == "STRING"
    ):
        if _is_word(cond[0], "lower"):
            return cond[5][1] == "delete"
        if _is_word(cond[0], "upper"):
            return cond[5][1] == "DELETE"
    # TG_OP [NOT] ILIKE 'delete' (literal without LIKE wildcards)
    if _is_word(cond[0], "tg_op"):
        if len(cond) == 3 and _is_word(cond[1], "ilike") and cond[2][0] == "STRING":
            pat = cond[2][1]
            if "%" not in pat and "_" not in pat:
                return pat.upper() == "DELETE"
        if (
            len(cond) == 4
            and _is_word(cond[1], "not")
            and _is_word(cond[2], "ilike")
            and cond[3][0] == "STRING"
        ):
            pat = cond[3][1]
            if "%" not in pat and "_" not in pat:
                return pat.upper() != "DELETE"
    # TG_OP <> 'X' | TG_OP != 'X' (and reversed; case-sensitive)
    if len(cond) == 4 and cond[1:3] in (
        [("SYM", "<"), ("SYM", ">")],
        [("SYM", "!"), ("SYM", "=")],
    ):
        if _is_word(cond[0], "tg_op") and cond[3][0] == "STRING":
            return cond[3][1] != "DELETE"
        if cond[0][0] == "STRING" and _is_word(cond[3], "tg_op"):
            return cond[0][1] != "DELETE"
    # TG_OP IS [NOT] DISTINCT FROM 'X' (case-sensitive)
    if (
        len(cond) == 5
        and _is_word(cond[0], "tg_op")
        and _is_word(cond[1], "is")
        and _is_word(cond[2], "distinct")
        and _is_word(cond[3], "from")
        and cond[4][0] == "STRING"
    ):
        return cond[4][1] != "DELETE"
    if (
        len(cond) == 6
        and _is_word(cond[0], "tg_op")
        and _is_word(cond[1], "is")
        and _is_word(cond[2], "not")
        and _is_word(cond[3], "distinct")
        and _is_word(cond[4], "from")
        and cond[5][0] == "STRING"
    ):
        return cond[5][1] == "DELETE"
    # TG_OP [NOT] IN ('A', 'B', ...) (case-sensitive)
    if _is_word(cond[0], "tg_op"):
        k = 1
        is_not = False
        if k < len(cond) and _is_word(cond[k], "not"):
            is_not = True
            k += 1
        if (
            k + 1 < len(cond)
            and _is_word(cond[k], "in")
            and cond[k + 1] == ("SYM", "(")
            and _skip_parens(cond, k + 1) == len(cond)
        ):
            items = _split_top_level_commas(cond[k + 2:-1])
            if items and all(len(it) == 1 and it[0][0] == "STRING" for it in items):
                in_set = any(it[0][1] == "DELETE" for it in items)
                return (not in_set) if is_not else in_set
            if not is_not and any(
                len(it) == 1 and it[0][0] == "STRING" and it[0][1] == "DELETE"
                for it in items
            ):
                return True
    return None


def _strip_bool_cast(tokens: list[tuple[str, str]]) -> list[tuple[str, str]]:
    """Strip trailing `::boolean` / `::bool` cast from a boolean expression."""
    tokens = _strip_outer_parens(tokens)
    while (
        len(tokens) >= 4
        and tokens[-3] == ("SYM", ":")
        and tokens[-2] == ("SYM", ":")
        and tokens[-1][0] == "WORD"
        and tokens[-1][1] in ("bool", "boolean")
    ):
        tokens = _strip_outer_parens(tokens[:-3])
    return tokens


def _is_valid_type_tail(tokens: list[tuple[str, str]]) -> bool:
    """True if `tokens` looks like a PostgreSQL type specification (`text`,
    `pg_catalog.text`, `character varying`, `numeric(10, 2)`, `text[]`, etc.)."""
    return bool(tokens) and _is_ident(tokens[0])


def _is_bool_type_tail(tokens: list[tuple[str, str]]) -> bool:
    if len(tokens) == 1 and tokens[0][0] == "WORD" and tokens[0][1] in ("bool", "boolean"):
        return True
    if (
        len(tokens) == 3
        and _is_ident(tokens[0]) and tokens[0][1] == "pg_catalog"
        and tokens[1] == ("SYM", ".")
        and tokens[2][0] == "WORD" and tokens[2][1] in ("bool", "boolean")
    ):
        return True
    return False


def _is_sql_null_literal(tokens: list[tuple[str, str]]) -> bool:
    """True when `tokens` is literal `NULL`, `NULL::<type>`, or `CAST(NULL AS <type>)`."""
    tokens = _strip_outer_parens(tokens)
    if not tokens:
        return False
    if len(tokens) == 1 and _is_word(tokens[0], "null"):
        return True
    # Trailing `::<type>` at top-level paren depth
    depth = 0
    last_cast = -1
    for idx in range(len(tokens) - 1):
        if tokens[idx] == ("SYM", "("):
            depth += 1
        elif tokens[idx] == ("SYM", ")"):
            depth = max(0, depth - 1)
        elif depth == 0 and tokens[idx] == ("SYM", ":") and tokens[idx + 1] == ("SYM", ":"):
            last_cast = idx
    if last_cast > 0 and _is_valid_type_tail(tokens[last_cast + 2:]):
        return _is_sql_null_literal(tokens[:last_cast])
    if (
        len(tokens) >= 5
        and _is_word(tokens[0], "cast")
        and tokens[1] == ("SYM", "(")
        and _skip_parens(tokens, 1) == len(tokens)
    ):
        inner = tokens[2:-1]
        depth = 0
        for idx, tok in enumerate(inner):
            if tok == ("SYM", "("):
                depth += 1
            elif tok == ("SYM", ")"):
                depth = max(0, depth - 1)
            elif depth == 0 and _is_word(tok, "as"):
                return _is_sql_null_literal(inner[:idx])
    return False


def _parse_sql_const_literal(tokens: list[tuple[str, str]]) -> tuple[str, object] | None:
    """Parse a constant SQL literal (`int`, `float`, `str`, `bool`), stripping
    PG18 deparsed `::<type>` and `CAST(<lit> AS <type>)` casts, or return None."""
    tokens = _strip_outer_parens(tokens)
    if not tokens:
        return None
    # Strip trailing `::<type>` cast at top-level paren depth
    depth = 0
    last_cast = -1
    for idx in range(len(tokens) - 1):
        if tokens[idx] == ("SYM", "("):
            depth += 1
        elif tokens[idx] == ("SYM", ")"):
            depth = max(0, depth - 1)
        elif depth == 0 and tokens[idx] == ("SYM", ":") and tokens[idx + 1] == ("SYM", ":"):
            last_cast = idx
    if last_cast > 0 and _is_valid_type_tail(tokens[last_cast + 2:]):
        inner_lit = _parse_sql_const_literal(tokens[:last_cast])
        if inner_lit is not None and _is_bool_type_tail(tokens[last_cast + 2:]) and inner_lit[0] == "str":
            s = str(inner_lit[1]).strip().lower()
            if s in ("true", "t", "yes", "y", "1", "on"):
                return ("bool", True)
            if s in ("false", "f", "no", "n", "0", "off"):
                return ("bool", False)
        return inner_lit
    # Handle `CAST(<lit> AS <type>)`
    if (
        len(tokens) >= 5
        and _is_word(tokens[0], "cast")
        and tokens[1] == ("SYM", "(")
        and _skip_parens(tokens, 1) == len(tokens)
    ):
        inner = tokens[2:-1]
        depth = 0
        for idx, tok in enumerate(inner):
            if tok == ("SYM", "("):
                depth += 1
            elif tok == ("SYM", ")"):
                depth = max(0, depth - 1)
            elif depth == 0 and _is_word(tok, "as") and _is_valid_type_tail(inner[idx + 1:]):
                inner_lit = _parse_sql_const_literal(inner[:idx])
                if inner_lit is not None and _is_bool_type_tail(inner[idx + 1:]) and inner_lit[0] == "str":
                    s = str(inner_lit[1]).strip().lower()
                    if s in ("true", "t", "yes", "y", "1", "on"):
                        return ("bool", True)
                    if s in ("false", "f", "no", "n", "0", "off"):
                        return ("bool", False)
                return inner_lit
    if len(tokens) == 1:
        kind, val = tokens[0]
        if kind == "WORD" and val in ("true", "false"):
            return ("bool", val == "true")
        if kind == "STRING":
            return ("str", val)
        if kind == "NUM":
            try:
                return ("num", int(val))
            except ValueError:
                try:
                    return ("num", float(val))
                except ValueError:
                    return None
    if len(tokens) == 2 and tokens[0] in (("SYM", "-"), ("SYM", "+")) and tokens[1][0] == "NUM":
        sign = -1 if tokens[0] == ("SYM", "-") else 1
        try:
            return ("num", sign * int(tokens[1][1]))
        except ValueError:
            try:
                return ("num", sign * float(tokens[1][1]))
            except ValueError:
                return None
    return None


def _eval_bool_const_for_delete(
    expr: list[tuple[str, str]], *, allow_tg_op: bool = False,
) -> bool | None:
    """Evaluate constant/tautological SQL boolean expressions for `WHERE`,
    `WHEN`, and `WHILE` guards.

    Returns `True` only when provably unconditionally true (e.g. `true`,
    `NOT false`, `1 = 1`, `OLD IS NOT DISTINCT FROM OLD`), `False` when
    provably always false, or `None` when dependent on runtime row values.
    """
    expr = _strip_bool_cast(expr)
    if not expr:
        return None
    or_parts = _split_top_level_keyword(expr, "or")
    if or_parts:
        vals = [_eval_bool_const_for_delete(p, allow_tg_op=allow_tg_op) for p in or_parts]
        if any(v is True for v in vals):
            return True
        if all(v is False for v in vals):
            return False
        return None
    and_parts = _split_top_level_keyword(expr, "and")
    if and_parts:
        vals = [_eval_bool_const_for_delete(p, allow_tg_op=allow_tg_op) for p in and_parts]
        if any(v is False for v in vals):
            return False
        if all(v is True for v in vals):
            return True
        return None
    if _is_word(expr[0], "not"):
        inner = _eval_bool_const_for_delete(expr[1:], allow_tg_op=allow_tg_op)
        return None if inner is None else (not inner)
    if len(expr) == 1 and expr[0][0] == "WORD":
        if expr[0][1] == "true":
            return True
        if expr[0][1] == "false":
            return False
    # `<X> IS [NOT] NULL` for literal NULL and non-null constant literals
    if len(expr) >= 3 and _is_word(expr[-2], "is") and _is_word(expr[-1], "null"):
        lhs = expr[:-2]
        if _is_sql_null_literal(lhs):
            return True
        if _parse_sql_const_literal(lhs) is not None:
            return False
    if (
        len(expr) >= 4
        and _is_word(expr[-3], "is")
        and _is_word(expr[-2], "not")
        and _is_word(expr[-1], "null")
    ):
        lhs = expr[:-3]
        if _is_sql_null_literal(lhs):
            return False
        if _parse_sql_const_literal(lhs) is not None:
            return True
    # `<X> IS [NOT] TRUE | FALSE`
    if len(expr) >= 3 and _is_word(expr[-2], "is") and expr[-1][0] == "WORD" and expr[-1][1] in ("true", "false"):
        lhs = _eval_bool_const_for_delete(expr[:-2], allow_tg_op=allow_tg_op)
        if lhs is not None:
            return lhs if expr[-1][1] == "true" else (not lhs)
    if (
        len(expr) >= 4
        and _is_word(expr[-3], "is")
        and _is_word(expr[-2], "not")
        and expr[-1][0] == "WORD"
        and expr[-1][1] in ("true", "false")
    ):
        lhs = _eval_bool_const_for_delete(expr[:-3], allow_tg_op=allow_tg_op)
        if lhs is not None:
            return (not lhs) if expr[-1][1] == "true" else lhs

    # Scan for top-level `IS [NOT] DISTINCT FROM`
    depth = 0
    for idx in range(len(expr)):
        if expr[idx] == ("SYM", "("):
            depth += 1
        elif expr[idx] == ("SYM", ")"):
            depth = max(0, depth - 1)
        elif depth == 0 and _is_word(expr[idx], "is"):
            if (
                idx + 3 < len(expr)
                and _is_word(expr[idx + 1], "not")
                and _is_word(expr[idx + 2], "distinct")
                and _is_word(expr[idx + 3], "from")
            ):
                lhs_t = _strip_outer_parens(expr[:idx])
                rhs_t = _strip_outer_parens(expr[idx + 4:])
                if lhs_t and lhs_t == rhs_t:
                    return True
                lc = _parse_sql_const_literal(lhs_t)
                rc = _parse_sql_const_literal(rhs_t)
                if lc is not None and rc is not None and lc[0] == rc[0]:
                    return lc[1] == rc[1]
            elif (
                idx + 2 < len(expr)
                and _is_word(expr[idx + 1], "distinct")
                and _is_word(expr[idx + 2], "from")
            ):
                lhs_t = _strip_outer_parens(expr[:idx])
                rhs_t = _strip_outer_parens(expr[idx + 3:])
                if lhs_t and lhs_t == rhs_t:
                    return False
                lc = _parse_sql_const_literal(lhs_t)
                rc = _parse_sql_const_literal(rhs_t)
                if lc is not None and rc is not None and lc[0] == rc[0]:
                    return lc[1] != rc[1]

    # Top-level binary comparison on constant literals: =, <>, !=, <=, >=, <, >
    depth = 0
    for idx in range(len(expr)):
        if expr[idx] == ("SYM", "("):
            depth += 1
        elif expr[idx] == ("SYM", ")"):
            depth = max(0, depth - 1)
        elif depth == 0 and expr[idx][0] == "SYM":
            op = None
            op_len = 1
            if idx + 1 < len(expr) and expr[idx:idx + 2] in (
                [("SYM", "<"), ("SYM", ">")],
                [("SYM", "!"), ("SYM", "=")],
                [("SYM", "<"), ("SYM", "=")],
                [("SYM", ">"), ("SYM", "=")],
            ):
                op = expr[idx][1] + expr[idx + 1][1]
                op_len = 2
            elif expr[idx][1] in ("=", "<", ">"):
                op = expr[idx][1]
            if op is not None:
                lc = _parse_sql_const_literal(expr[:idx])
                rc = _parse_sql_const_literal(expr[idx + op_len:])
                if lc is not None and rc is not None and lc[0] == rc[0]:
                    if op == "=":
                        return lc[1] == rc[1]
                    if op in ("<>", "!="):
                        return lc[1] != rc[1]
                    if lc[0] == "num":
                        if op == "<":
                            return lc[1] < rc[1]
                        if op == ">":
                            return lc[1] > rc[1]
                        if op == "<=":
                            return lc[1] <= rc[1]
                        if op == ">=":
                            return lc[1] >= rc[1]
                break

    if allow_tg_op:
        return _eval_tg_op_for_delete(expr)
    return None


def _is_nonempty_int_for_loop(header_tokens: list[tuple[str, str]]) -> bool:
    """True for integer-range `FOR <var> IN [REVERSE] <lo>..<hi> [BY <step>]`
    loops guaranteed to execute at least one iteration."""
    # Expect `<ident> IN [REVERSE] ...`
    if len(header_tokens) < 3 or not _is_ident(header_tokens[0]) or not _is_word(header_tokens[1], "in"):
        return False
    idx = 2
    is_reverse = False
    if idx < len(header_tokens) and _is_word(header_tokens[idx], "reverse"):
        is_reverse = True
        idx += 1
    rng = header_tokens[idx:]
    # Strip optional `BY <step>`
    for k, tok in enumerate(rng):
        if _is_word(tok, "by"):
            rng = rng[:k]
            break
    if not rng:
        return False
    # Form 1: single `NUM` token like `"1..1"` (optionally preceded by unary `-`)
    raw = "".join(t[1] for t in rng if t[0] in ("NUM", "SYM"))
    if len(rng) == sum(1 for t in rng if t[0] in ("NUM", "SYM")) and ".." in raw:
        parts = raw.split("..")
        if len(parts) == 2:
            try:
                lo = int(parts[0])
                hi = int(parts[1])
            except ValueError:
                return False
            return (lo >= hi) if is_reverse else (lo <= hi)
    return False


def _combine_outcomes(outcomes: list[str | None]) -> str | None:
    if not outcomes:
        return None
    if all(o in ("raise", "return_null") for o in outcomes):
        return "raise" if any(o == "raise" for o in outcomes) else "return_null"
    if all(o == "allow" for o in outcomes):
        return "allow"
    if all(o == "break" for o in outcomes):
        return "break"
    if any(o in ("allow", "maybe_allow") for o in outcomes):
        return "maybe_allow"
    if any(o in ("break", "maybe_break") for o in outcomes):
        return "maybe_break"
    return None


def _resolve_branch_arms(
    arms: list[tuple[bool | None, str | None]],
    else_outcome: str | None,
    has_else: bool,
) -> str | None:
    """Resolve `IF`/`ELSIF`/`CASE` arm outcomes under `TG_OP = 'DELETE'`."""
    possible: list[str | None] = []
    for cv, arm_out in arms:
        if cv is False:
            continue
        if cv is True:
            if not possible:
                return arm_out
            possible.append(arm_out)
            # Definite arm reached; no later arms or ELSE can execute
            return _combine_outcomes(possible)
        # cv is None: arm may or may not execute
        possible.append(arm_out)
    # Fell past all conditional arms
    if not possible:
        return else_outcome if has_else else None
    possible.append(else_outcome if has_else else None)
    return _combine_outcomes(possible)


def _is_before_delete_null_return(ret_expr: list[tuple[str, str]]) -> bool:
    """True if `RETURN <ret_expr>` evaluates to NULL on `BEFORE DELETE FOR EACH ROW`.

    In PostgreSQL, `NEW` is always NULL during `DELETE`, so `RETURN NEW`,
    `RETURN NULL`, `RETURN NULL::<type>`, `RETURN NEW::<type>`, and
    `RETURN CAST(NULL|NEW AS <type>)` all unconditionally cancel row deletion.
    """
    ret_expr = _strip_outer_parens(ret_expr)
    if not ret_expr:
        return False
    if len(ret_expr) == 1 and (
        _is_word(ret_expr[0], "null") or _is_word(ret_expr[0], "new")
    ):
        return True
    # `<expr>::<type>` cast at top-level paren depth
    depth = 0
    for idx in range(len(ret_expr) - 1):
        if ret_expr[idx] == ("SYM", "("):
            depth += 1
        elif ret_expr[idx] == ("SYM", ")"):
            depth = max(0, depth - 1)
        elif depth == 0 and ret_expr[idx] == ("SYM", ":") and ret_expr[idx + 1] == ("SYM", ":"):
            return _is_before_delete_null_return(ret_expr[:idx])
    # `CAST(<expr> AS <type>)`
    if (
        len(ret_expr) >= 5
        and _is_word(ret_expr[0], "cast")
        and ret_expr[1] == ("SYM", "(")
        and _skip_parens(ret_expr, 1) == len(ret_expr)
    ):
        inner = ret_expr[2:-1]
        depth = 0
        for idx, tok in enumerate(inner):
            if tok == ("SYM", "("):
                depth += 1
            elif tok == ("SYM", ")"):
                depth = max(0, depth - 1)
            elif depth == 0 and _is_word(tok, "as"):
                return _is_before_delete_null_return(inner[:idx])
    return False


def _scan_to_top_level_word(
    tokens: list[tuple[str, str]], pos: int, target: str,
) -> tuple[list[tuple[str, str]], int]:
    """Read tokens starting at `pos` until top-level `WORD(target)`."""
    start = pos
    depth = 0
    n = len(tokens)
    while pos < n:
        if tokens[pos] == ("SYM", "("):
            depth += 1
        elif tokens[pos] == ("SYM", ")"):
            depth = max(0, depth - 1)
        elif depth == 0 and _is_word(tokens[pos], target):
            return tokens[start:pos], pos + 1
        pos += 1
    return tokens[start:pos], pos


def _skip_plpgsql_simple_stmt(tokens: list[tuple[str, str]], pos: int) -> int:
    """Advance past the terminating `;` of a simple PL/pgSQL statement."""
    n = len(tokens)
    while pos < n and tokens[pos] != ("SYM", ";"):
        pos += 1
    return pos + 1 if pos < n else n


def _eval_plpgsql_begin_block(
    tokens: list[tuple[str, str]],
    pos: int,
    *,
    is_before_row: bool,
) -> tuple[str | None, int]:
    """Evaluate a `BEGIN ... [EXCEPTION WHEN ... THEN ...] END` block starting
    immediately after `BEGIN`, distinguishing `RAISE` aborts (catchable by
    `EXCEPTION`) from `RETURN NULL`/`RETURN OLD` returns (uncatchable)."""
    n = len(tokens)
    body_out, pos = _eval_plpgsql_block(
        tokens, pos, frozenset({"exception", "end"}),
        is_before_row=is_before_row,
    )
    has_exception = False
    handler_outs: list[str | None] = []
    has_when_others = False
    if pos < n and _is_word(tokens[pos], "exception"):
        has_exception = True
        pos += 1
        while pos < n and _is_word(tokens[pos], "when"):
            when_cond, pos = _scan_to_top_level_word(tokens, pos + 1, "then")
            if any(_is_word(t, "others") for t in when_cond):
                has_when_others = True
            h_out, pos = _eval_plpgsql_block(
                tokens, pos, frozenset({"when", "end"}),
                is_before_row=is_before_row,
            )
            handler_outs.append(h_out)
    if pos < n and _is_word(tokens[pos], "end"):
        pos += 1
        if pos < n and _is_ident(tokens[pos]):
            pos += 1
        if pos < n and tokens[pos] == ("SYM", ";"):
            pos += 1

    if not has_exception or body_out in ("return_null", "allow", "maybe_allow"):
        return body_out, pos
    if body_out == "raise":
        if handler_outs and all(h in ("raise", "return_null") for h in handler_outs):
            if has_when_others and all(h == "return_null" for h in handler_outs):
                return "return_null", pos
            return "raise", pos
        if any(h in ("allow", "maybe_allow") for h in handler_outs):
            return "maybe_allow", pos
        return None, pos
    return None, pos


def _eval_plpgsql_block(
    tokens: list[tuple[str, str]],
    pos: int,
    stop_words: frozenset[str],
    *,
    is_before_row: bool,
) -> tuple[str | None, int]:
    """Evaluate a sequence of PL/pgSQL statements under `TG_OP = 'DELETE'`.

    Returns `(outcome, new_pos)` where `outcome` is:
      - `'raise'`: unconditionally aborts via `RAISE` / `eh_refuse` (catchable
        by an enclosing `EXCEPTION` clause)
      - `'return_null'`: unconditionally suppresses DELETE via `RETURN NULL`/`NEW`
        when `is_before_row=True` (never caught by `EXCEPTION`)
      - `'allow'`: explicitly allows DELETE (`RETURN OLD` / non-null return, or
        any `RETURN` when `is_before_row=False`)
      - `None`: falls through to subsequent statements
    """
    n = len(tokens)
    outcome: str | None = None
    while pos < n:
        if tokens[pos] == ("SYM", ";"):
            pos += 1
            continue
        # Optional PL/pgSQL block label `<<label>>`
        if (
            pos + 4 < n
            and tokens[pos] == ("SYM", "<")
            and tokens[pos + 1] == ("SYM", "<")
            and _is_ident(tokens[pos + 2])
            and tokens[pos + 3] == ("SYM", ">")
            and tokens[pos + 4] == ("SYM", ">")
        ):
            pos += 5
            continue
        if tokens[pos][0] == "WORD" and tokens[pos][1] in stop_words:
            break

        tok = tokens[pos]
        if _is_word(tok, "if"):
            cond, pos = _scan_to_top_level_word(tokens, pos + 1, "then")
            arm_out, pos = _eval_plpgsql_block(
                tokens, pos, frozenset({"elsif", "elseif", "else", "end"}),
                is_before_row=is_before_row,
            )
            arms: list[tuple[bool | None, str | None]] = [
                (_eval_bool_const_for_delete(cond, allow_tg_op=True), arm_out)
            ]
            while pos < n and tokens[pos][0] == "WORD" and tokens[pos][1] in ("elsif", "elseif"):
                cond, pos = _scan_to_top_level_word(tokens, pos + 1, "then")
                arm_out, pos = _eval_plpgsql_block(
                    tokens, pos, frozenset({"elsif", "elseif", "else", "end"}),
                    is_before_row=is_before_row,
                )
                arms.append((_eval_bool_const_for_delete(cond, allow_tg_op=True), arm_out))
            has_else = False
            else_out: str | None = None
            if pos < n and _is_word(tokens[pos], "else"):
                has_else = True
                else_out, pos = _eval_plpgsql_block(
                    tokens, pos + 1, frozenset({"end"}),
                    is_before_row=is_before_row,
                )
            if pos < n and _is_word(tokens[pos], "end"):
                pos += 1
                if pos < n and _is_word(tokens[pos], "if"):
                    pos += 1
                if pos < n and tokens[pos] == ("SYM", ";"):
                    pos += 1
            if outcome is None:
                resolved = _resolve_branch_arms(arms, else_out, has_else)
                if resolved is not None:
                    outcome = resolved
            continue

        if _is_word(tok, "case"):
            pos += 1
            is_searched = pos < n and _is_word(tokens[pos], "when")
            selector_is_tg_op = False
            if not is_searched:
                sel_tokens, pos_after_when = _scan_to_top_level_word(tokens, pos, "when")
                sel_clean = _strip_outer_parens(sel_tokens)
                selector_is_tg_op = len(sel_clean) == 1 and _is_word(sel_clean[0], "tg_op")
                # Back up onto the `WHEN` keyword so the loop below reads it uniformly
                pos = pos_after_when - 1 if pos_after_when > pos else pos
            arms = []
            while pos < n and _is_word(tokens[pos], "when"):
                when_tokens, pos = _scan_to_top_level_word(tokens, pos + 1, "then")
                arm_out, pos = _eval_plpgsql_block(
                    tokens, pos, frozenset({"when", "else", "end"}),
                    is_before_row=is_before_row,
                )
                if is_searched:
                    cv = _eval_bool_const_for_delete(when_tokens, allow_tg_op=True)
                elif selector_is_tg_op:
                    items = _split_top_level_commas(when_tokens)
                    if items and all(len(it) == 1 and it[0][0] == "STRING" for it in items):
                        cv = any(it[0][1] == "DELETE" for it in items)
                    elif any(
                        len(it) == 1 and it[0][0] == "STRING" and it[0][1] == "DELETE"
                        for it in items
                    ):
                        cv = True
                    else:
                        cv = None
                else:
                    cv = None
                arms.append((cv, arm_out))
            has_else = False
            else_out = None
            if pos < n and _is_word(tokens[pos], "else"):
                has_else = True
                else_out, pos = _eval_plpgsql_block(
                    tokens, pos + 1, frozenset({"end"}),
                    is_before_row=is_before_row,
                )
            if pos < n and _is_word(tokens[pos], "end"):
                pos += 1
                if pos < n and _is_word(tokens[pos], "case"):
                    pos += 1
                if pos < n and tokens[pos] == ("SYM", ";"):
                    pos += 1
            if outcome is None:
                resolved = _resolve_branch_arms(arms, else_out, has_else)
                if resolved is not None:
                    outcome = resolved
            continue

        if _is_word(tok, "declare") or _is_word(tok, "begin"):
            if _is_word(tok, "declare"):
                _, pos = _scan_to_top_level_word(tokens, pos + 1, "begin")
            else:
                pos += 1
            sub_out, pos = _eval_plpgsql_begin_block(
                tokens, pos, is_before_row=is_before_row,
            )
            if outcome is None and sub_out is not None:
                outcome = sub_out
            continue

        if tok[0] == "WORD" and tok[1] in ("loop", "while", "for", "foreach"):
            always_enters = False
            if _is_word(tok, "loop"):
                always_enters = True
                pos += 1
            elif _is_word(tok, "while"):
                cond_toks, pos = _scan_to_top_level_word(tokens, pos + 1, "loop")
                always_enters = (
                    _eval_bool_const_for_delete(cond_toks, allow_tg_op=True) is True
                )
            elif _is_word(tok, "for"):
                hdr_toks, pos = _scan_to_top_level_word(tokens, pos + 1, "loop")
                always_enters = _is_nonempty_int_for_loop(hdr_toks)
            else:
                _, pos = _scan_to_top_level_word(tokens, pos + 1, "loop")
            loop_out, pos = _eval_plpgsql_block(
                tokens, pos, frozenset({"end"}),
                is_before_row=is_before_row,
            )
            if pos < n and _is_word(tokens[pos], "end"):
                pos += 1
                if pos < n and _is_word(tokens[pos], "loop"):
                    pos += 1
                if pos < n and _is_ident(tokens[pos]):
                    pos += 1
                if pos < n and tokens[pos] == ("SYM", ";"):
                    pos += 1
            if always_enters and outcome is None and loop_out in (
                "raise", "return_null", "allow",
            ):
                outcome = loop_out
            continue

        if tok[0] == "WORD" and tok[1] in ("exit", "continue"):
            end_stmt = pos + 1
            while end_stmt < n and tokens[end_stmt] != ("SYM", ";"):
                end_stmt += 1
            rest = tokens[pos + 1:end_stmt]
            when_idx = next((idx for idx, t in enumerate(rest) if _is_word(t, "when")), None)
            if when_idx is None:
                if outcome is None:
                    outcome = "break"
            else:
                cv = _eval_bool_const_for_delete(rest[when_idx + 1:], allow_tg_op=True)
                if cv is True and outcome is None:
                    outcome = "break"
                elif cv is None and outcome is None:
                    outcome = "maybe_break"
            pos = end_stmt + 1 if end_stmt < n else n
            continue

        if _is_word(tok, "raise"):
            if _is_aborting_raise(tokens, pos) and outcome is None:
                outcome = "raise"
            pos = _skip_plpgsql_simple_stmt(tokens, pos + 1)
            continue

        if _is_word(tok, "perform"):
            if _is_eh_refuse_perform(tokens, pos) and outcome is None:
                outcome = "raise"
            pos = _skip_plpgsql_simple_stmt(tokens, pos + 1)
            continue

        if _is_word(tok, "return"):
            end_stmt = pos + 1
            while end_stmt < n and tokens[end_stmt] != ("SYM", ";"):
                end_stmt += 1
            is_ret_null = _is_before_delete_null_return(tokens[pos + 1:end_stmt])
            if outcome is None:
                outcome = "return_null" if (is_ret_null and is_before_row) else "allow"
            pos = end_stmt + 1 if end_stmt < n else n
            continue

        # Any other simple statement (assignment, SQL DML, GET DIAGNOSTICS, etc.)
        pos = _skip_plpgsql_simple_stmt(tokens, pos + 1)
    return outcome, pos


def forbids_delete_unconditionally(
    prosrc: str, *, is_before_row: bool = True,
) -> bool:
    """True when an active DELETE trigger function (with no `WHEN` clause)
    unconditionally prevents deletion.

    Tokenizes `prosrc` cleanly (never misinterpreting `--` or `/*` inside SQL
    strings) and recognizes:
    - Aborting `RAISE` statements including default-level `RAISE '...'` and
      `RAISE USING ...` (both `BEFORE` and `AFTER` triggers), respecting
      `EXCEPTION WHEN ... THEN` handlers when a raise is caught,
    - `PERFORM spine.eh_refuse(...)`,
    - `RETURN NULL`, `RETURN NEW` (NULL during `DELETE`), `RETURN NULL::<type>`,
      and `RETURN CAST(NULL|NEW AS <type>)` on `BEFORE DELETE FOR EACH ROW`
      triggers (`is_before_row=True`, never caught by `EXCEPTION` and never on
      `AFTER` or `FOR EACH STATEMENT` triggers),
    - Unconditional DELETE branches across `IF` / `ELSIF` / `ELSEIF` / `ELSE`
      and simple or searched `CASE` statements.
    """
    tokens = tokenize_sql(prosrc, strict=False)
    # Locate the main PL/pgSQL block `BEGIN`
    begin_idx = next(
        (i for i, tok in enumerate(tokens) if _is_word(tok, "begin")),
        None,
    )
    if begin_idx is None:
        return False
    outcome, _ = _eval_plpgsql_begin_block(
        tokens, begin_idx + 1, is_before_row=is_before_row,
    )
    return outcome in ("raise", "return_null")


def rule_forbids_delete_unconditionally(ruledef: str) -> bool:
    """True when a `pg_get_ruledef()` SQL string defines an unconditional
    `ON DELETE DO INSTEAD` rule on a persisted non-view relation (either with
    no `WHERE` clause or with a tautological `WHERE` such as `WHERE true` /
    `WHERE NOT false` / `WHERE 1 = 1`).

    PostgreSQL forbids an unconditional `ON DELETE DO INSTEAD` rule on a base
    relation from deleting its own target table (`infinite recursion`), so any
    unconditional `ON DELETE TO <qname> [WHERE <tautology>] DO INSTEAD ...`
    rule suppresses deletion.
    """
    tokens = tokenize_sql(ruledef, strict=False)
    n = len(tokens)
    for i in range(n - 3):
        if _is_word(tokens[i], "on") and _is_word(tokens[i + 1], "delete") and _is_word(tokens[i + 2], "to"):
            try:
                _schema, _table, k = _read_qname(tokens, i + 3)
            except ValueError:
                return False
            if k < n and _is_word(tokens[k], "where"):
                qual_toks, after_do = _scan_to_top_level_word(tokens, k + 1, "do")
                if after_do > n or not (after_do < n and _is_word(tokens[after_do], "instead")):
                    return False
                return _eval_bool_const_for_delete(qual_toks) is True
            return (
                k + 1 < n
                and _is_word(tokens[k], "do")
                and _is_word(tokens[k + 1], "instead")
            )
    return False


def trigger_when_is_unconditional(trigdef: str) -> bool:
    """True when a `pg_get_triggerdef()` SQL string has NO `WHEN (...)`
    clause, or carries a tautological `WHEN (...)` condition that is always
    true on `DELETE` (e.g. `WHEN (true)`, `WHEN (NOT false)`, `WHEN (1 = 1)`,
    `WHEN (old IS NOT DISTINCT FROM old)`)."""
    tokens = tokenize_sql(trigdef, strict=False)
    n = len(tokens)
    depth = 0
    for i, tok in enumerate(tokens):
        if tok == ("SYM", "("):
            depth += 1
        elif tok == ("SYM", ")"):
            depth = max(0, depth - 1)
        elif (
            depth == 0
            and _is_word(tok, "execute")
            and i + 1 < n
            and tokens[i + 1][0] == "WORD"
            and tokens[i + 1][1] in ("function", "procedure")
        ):
            return True
        elif depth == 0 and _is_word(tok, "when") and i + 1 < n and tokens[i + 1] == ("SYM", "("):
            end = _skip_parens(tokens, i + 1)
            qual = tokens[i + 2:end - 1]
            return _eval_bool_const_for_delete(qual) is True
    return True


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


# PG18 `scan.l` `space`: strictly ASCII `[ \t\n\r\f\v]`. Non-ASCII whitespace
# (e.g. U+00A0 NBSP, U+2000..U+200A, U+3000) encodes as UTF-8 bytes >= 0x80
# and is lexed by PostgreSQL as identifier characters, NEVER as whitespace.
_PG_ASCII_WS = frozenset(" \t\n\r\f\v")


def _skip_ws_and_comments(
    sql: str, idx: int, *, strict: bool,
) -> tuple[int, bool]:
    """Skip ASCII SQL whitespace, `--` line comments, and nested `/* ... */`
    block comments starting at `idx`. Returns `(new_idx, saw_newline)`."""
    n = len(sql)
    saw_nl = False
    while idx < n:
        if sql[idx] in _PG_ASCII_WS:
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
        j + 7 == n or not (_is_pg_dolq_cont(sql[j + 7]) or sql[j + 7] == "$")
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


_ASCII_LOWER = str.maketrans(
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz"
)


def _is_pg_dolq_start(ch: str) -> bool:
    """PG18 `scan.l` `ident_start` / `dolq_start`: `[A-Za-z\\200-\\377_]`."""
    return (ch.isascii() and (ch.isalpha() or ch == "_")) or ord(ch) >= 0x80


def _is_pg_dolq_cont(ch: str) -> bool:
    """PG18 `scan.l` `dolq_cont`: `[A-Za-z\\200-\\377_0-9]`."""
    return (ch.isascii() and (ch.isalnum() or ch == "_")) or ord(ch) >= 0x80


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
        if ch in _PG_ASCII_WS:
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
        # Dollar-quoted string $tag$...$tag$ (PG18 scan.l allows any byte >= 0x80
        # in dolq_start/dolq_cont; never positional $1, $2, ...)
        if ch == "$":
            j = i + 1
            tag: str | None = None
            if j < n and sql[j] == "$":
                tag = "$$"
            elif j < n and _is_pg_dolq_start(sql[j]):
                while j < n and _is_pg_dolq_cont(sql[j]):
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
        # Unquoted identifier / keyword (PG18 scan.l: ident_start/ident_cont allow
        # bytes >= 0x80; PG downcase_identifier folds only ASCII A-Z)
        if _is_pg_dolq_start(ch):
            j = i + 1
            while j < n and (_is_pg_dolq_cont(sql[j]) or sql[j] == "$"):
                j += 1
            tokens.append(("WORD", sql[i:j].translate(_ASCII_LOWER)))
            prev_joinable_str = False
            prev_was_escape_str = False
            saw_newline = False
            i = j
            continue
        # Numeric literal (strictly ASCII digits/letters/dots so trailing
        # non-ASCII identifier bytes like U+00A0 stay separate identifier tokens)
        if ch.isascii() and ch.isdigit():
            j = i + 1
            while j < n and sql[j].isascii() and (sql[j].isalnum() or sql[j] == "."):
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


def _is_create_routine_stmt(cur: list[tuple[str, str]]) -> bool:
    """True if `cur` starts with `CREATE [OR REPLACE] FUNCTION|PROCEDURE`."""
    if len(cur) < 2 or not _is_word(cur[0], "create"):
        return False
    j = 1
    if j + 1 < len(cur) and _is_word(cur[j], "or") and _is_word(cur[j + 1], "replace"):
        j += 2
    return j < len(cur) and cur[j][0] == "WORD" and cur[j][1] in ("function", "procedure")


def _split_statements(tokens: list[tuple[str, str]]) -> list[list[tuple[str, str]]]:
    """Split tokens on top-level `;`, keeping multi-statement `BEGIN ATOMIC ... END`
    function/procedure bodies intact across inner semicolons.

    Only enters `BEGIN ATOMIC` at paren depth 0 inside an active
    `CREATE [OR REPLACE] FUNCTION|PROCEDURE` statement (so `begin atomic` in
    table/view/SELECT/ALTER column lists can never hijack statement splitting),
    guards `AS case`/`AS end`/`.case`/`.end` labels inside `BEGIN ATOMIC`, and
    fails closed if `atomic_depth != 0` at EOF.
    """
    stmts: list[list[tuple[str, str]]] = []
    cur: list[tuple[str, str]] = []
    atomic_depth = 0
    case_depth = 0
    paren_depth = 0
    i = 0
    n = len(tokens)
    while i < n:
        tok = tokens[i]
        if tok == ("SYM", "("):
            paren_depth += 1
            cur.append(tok)
            i += 1
            continue
        if tok == ("SYM", ")"):
            paren_depth = max(0, paren_depth - 1)
            cur.append(tok)
            i += 1
            continue
        if (
            tok == ("WORD", "begin")
            and i + 1 < n
            and tokens[i + 1] == ("WORD", "atomic")
            and paren_depth == 0
            and (atomic_depth > 0 or _is_create_routine_stmt(cur))
        ):
            atomic_depth += 1
            cur.append(tok)
            cur.append(tokens[i + 1])
            i += 2
            continue
        if atomic_depth > 0 and tok == ("WORD", "case"):
            prev = cur[-1] if cur else None
            if prev != ("SYM", ".") and not (prev is not None and _is_word(prev, "as")):
                case_depth += 1
            cur.append(tok)
            i += 1
            continue
        if atomic_depth > 0 and tok == ("WORD", "end"):
            prev = cur[-1] if cur else None
            if prev != ("SYM", ".") and not (prev is not None and _is_word(prev, "as")):
                if case_depth > 0:
                    case_depth -= 1
                else:
                    atomic_depth -= 1
            cur.append(tok)
            i += 1
            continue
        if tok == ("SYM", ";") and atomic_depth == 0:
            if cur:
                stmts.append(cur)
                cur = []
            paren_depth = 0
        else:
            cur.append(tok)
        i += 1
    if atomic_depth != 0:
        raise ValueError("unterminated BEGIN ATOMIC block in SQL")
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
    """Read an optionally schema- or database-qualified name:
    `table`, `schema.table`, or `database.schema.table`.
    Fails closed on 4+ part names or malformed dangling `.` separators."""
    if idx >= len(stmt) or not _is_ident(stmt[idx]):
        raise ValueError(
            f"expected table identifier at token {idx}: {stmt[idx:idx + 4]}"
        )
    parts = [stmt[idx][1]]
    idx += 1
    while idx < len(stmt) and stmt[idx] == ("SYM", "."):
        if idx + 1 >= len(stmt) or not _is_ident(stmt[idx + 1]):
            raise ValueError(
                f"malformed qualified name after '.' at token {idx}: {stmt[idx:idx + 4]}"
            )
        parts.append(stmt[idx + 1][1])
        idx += 2
    if len(parts) == 1:
        return "public", parts[0], idx
    if len(parts) == 2:
        return parts[0], parts[1], idx
    if len(parts) == 3:
        return parts[1], parts[2], idx
    raise ValueError(
        f"unsupported {len(parts)}-part qualified name: {'.'.join(parts)}"
    )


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
            # Optional PG14+ SEARCH {BREADTH|DEPTH} FIRST BY <col>[, ...] SET <col>
            if i < n and _is_word(stmt[i], "search"):
                i += 1
                if i < n and stmt[i][0] == "WORD" and stmt[i][1] in ("breadth", "depth"):
                    i += 1
                if i < n and _is_word(stmt[i], "first"):
                    i += 1
                if i < n and _is_word(stmt[i], "by"):
                    i += 1
                    while i < n and _is_ident(stmt[i]):
                        i += 1
                        if i < n and stmt[i] == ("SYM", ","):
                            i += 1
                            continue
                        break
                if i < n and _is_word(stmt[i], "set"):
                    i += 1
                    if i < n and _is_ident(stmt[i]):
                        i += 1
            # Optional PG14+ CYCLE <col>[, ...] SET <col> [TO <const> DEFAULT <const>] USING <col>
            if i < n and _is_word(stmt[i], "cycle"):
                i += 1
                while i < n and _is_ident(stmt[i]):
                    i += 1
                    if i < n and stmt[i] == ("SYM", ","):
                        i += 1
                        continue
                    break
                if i < n and _is_word(stmt[i], "set"):
                    i += 1
                    if i < n and _is_ident(stmt[i]):
                        i += 1
                if i < n and _is_word(stmt[i], "to"):
                    i += 1
                    while i < n and not _is_word(stmt[i], "default"):
                        if stmt[i] == ("SYM", "("):
                            i = _skip_parens(stmt, i)
                        else:
                            i += 1
                    if i < n and _is_word(stmt[i], "default"):
                        i += 1
                        while i < n and not _is_word(stmt[i], "using"):
                            if stmt[i] == ("SYM", "("):
                                i = _skip_parens(stmt, i)
                            else:
                                i += 1
                if i < n and _is_word(stmt[i], "using"):
                    i += 1
                    if i < n and _is_ident(stmt[i]):
                        i += 1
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
    # REPLICA IDENTITY { DEFAULT | FULL | NOTHING | USING INDEX <index_or_fmt> }
    if _is_word(act[0], "replica") and len(act) >= 3 and _is_word(act[1], "identity"):
        if (
            len(act) == 3
            and act[2][0] == "WORD"
            and act[2][1] in ("default", "full", "nothing")
        ):
            return True
        if (
            len(act) >= 5
            and _is_word(act[2], "using")
            and _is_word(act[3], "index")
        ):
            return _consume_single_ident_or_format(act, 4) == len(act)
        return False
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
        parts = 1
        while parts < 3 and idx < n and tokens[idx] == ("SYM", "."):
            nxt2 = consume_one(idx + 1)
            if nxt2 > idx + 1:
                idx = nxt2
                parts += 1
            else:
                break
    if idx < n and tokens[idx] == ("SYM", "*"):
        idx += 1
    return idx


# Matches every PostgreSQL `format()` unquoted `%s` specifier including
# positional arguments (`%1$s`), flags (`-`/`+`), explicit width (`%10s`), and
# indirect positional width (`%*s`, `%*2$s`, `%1$-*2$s`).
_FORMAT_S_RE = re.compile(r"%(?:\d+\$)?[-+]*(?:\d+|\*(?:\d+\$)?)?s")
# Matches every PostgreSQL `format()` conversion specifier (`%I`, `%L`, `%s`).
_FORMAT_SPEC_RE = re.compile(r"%(?:\d+\$)?[-+]*(?:\d+|\*(?:\d+\$)?)?[ILs]")


def _inspect_execute_expr(expr: list[tuple[str, str]], depth: int) -> str | None:
    """Validate an `EXECUTE <expr>` inside a `DO` block or function body.

    Admits ONLY:
    - `EXECUTE <single STRING literal>` (whose tokenized SQL is safe), OR
    - `EXECUTE [pg_catalog.]format(<single STRING literal>, ...)` (whose format
      string tokenizes strictly, contains NO unquoted `%s` specifier, places
      EVERY `%I`/`%L` specifier outside SQL strings/identifiers/comments, and
      whose tokenized SQL is safe).
    Refuses ALL concatenations (`'A' || 'B'`), variables, unquoted `%s`,
    specifiers hidden inside quotes/comments, and opaque builders.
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
                stripped = fmt_str.replace("%%", "")
                if _FORMAT_S_RE.search(stripped):
                    return "format() with unquoted %s specifier"
                spec_matches = list(_FORMAT_SPEC_RE.finditer(stripped))
                for m in spec_matches:
                    if m.group(0).endswith("L"):
                        return "format() with %L specifier is refused"
                    prev_ch = stripped[m.start() - 1] if m.start() > 0 else ""
                    next_ch = stripped[m.end()] if m.end() < len(stripped) else ""
                    if prev_ch and not (prev_ch in _PG_ASCII_WS or prev_ch == "."):
                        return (
                            f"format() specifier {m.group(0)!r} not isolated "
                            f"from preceding character {prev_ch!r}"
                        )
                    if next_ch and not (
                        next_ch in _PG_ASCII_WS or next_ch in (".", ",", ";", "*")
                    ):
                        return (
                            f"format() specifier {m.group(0)!r} not isolated "
                            f"from following character {next_ch!r}"
                        )
                try:
                    inner = tokenize_sql(fmt_str, strict=True)
                except ValueError as exc:
                    return f"malformed SQL in format() string ({exc})"
                top_level_specs = 0
                p = 0
                while p < len(inner):
                    if inner[p] == ("SYM", "%"):
                        if p + 1 < len(inner) and inner[p + 1] == ("SYM", "%"):
                            p += 2
                            continue
                        nxt = _consume_format_placeholder(inner, p)
                        if nxt > p:
                            top_level_specs += 1
                            p = nxt
                            continue
                    p += 1
                if top_level_specs != len(spec_matches):
                    return (
                        "format() specifier hidden inside string, "
                        "quoted identifier, or comment"
                    )
                stmts = _split_statements(inner)
                if not stmts:
                    return "empty format() SQL statement"
                for sub_stmt in stmts:
                    if not (
                        len(sub_stmt) >= 3
                        and _is_word(sub_stmt[0], "alter")
                        and _is_word(sub_stmt[1], "table")
                    ):
                        return (
                            f"format() statement starting with {sub_stmt[0][1]!r} "
                            "is refused; only literal ALTER TABLE safe actions "
                            "are allowed inside EXECUTE format()"
                        )
                    idx = 2
                    if (
                        idx + 1 < len(sub_stmt)
                        and _is_word(sub_stmt[idx], "if")
                        and _is_word(sub_stmt[idx + 1], "exists")
                    ):
                        idx += 2
                    if idx < len(sub_stmt) and _is_word(sub_stmt[idx], "only"):
                        idx += 1
                    rel_end = _consume_relname_or_format(sub_stmt, idx)
                    if rel_end == idx:
                        return "format() ALTER TABLE missing target relation"
                    hit = _alter_actions_mutate_schema(sub_stmt[rel_end:])
                    if hit is not None:
                        return f"{hit} inside format()"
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
        # SET [LOCAL|SESSION] search_path / SCHEMA / ROLE / SESSION AUTHORIZATION inside block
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
                if (
                    k + 1 < n
                    and _is_word(tokens[k], "session")
                    and _is_word(tokens[k + 1], "authorization")
                ):
                    return "SET SESSION AUTHORIZATION inside block"
                if k < n and tokens[k][0] == "WORD" and tokens[k][1] in ("local", "session"):
                    k += 1
                if (
                    k + 1 < n
                    and _is_word(tokens[k], "session")
                    and _is_word(tokens[k + 1], "authorization")
                ):
                    return "SET SESSION AUTHORIZATION inside block"
                if k < n and _is_ident(tokens[k]) and tokens[k][1].lower() in (
                    "search_path", "schema", "role",
                ):
                    return f"SET {tokens[k][1]} inside block"
        # RESET search_path / ALL / ROLE / SESSION AUTHORIZATION inside block
        if _is_word(tok, "reset"):
            prev = tokens[i - 1] if i > 0 else None
            at_stmt_start = (
                prev is None
                or prev == ("SYM", ";")
                or (
                    prev[0] == "WORD"
                    and prev[1] in ("begin", "then", "else", "loop", "do", "atomic")
                )
            )
            if at_stmt_start and i + 1 < n:
                if (
                    i + 2 < n
                    and _is_word(tokens[i + 1], "session")
                    and _is_word(tokens[i + 2], "authorization")
                ):
                    return "RESET SESSION AUTHORIZATION inside block"
                if _is_ident(tokens[i + 1]) and tokens[i + 1][1].lower() in (
                    "search_path", "all", "role",
                ):
                    return f"RESET {tokens[i + 1][1]} inside block"
        # DISCARD ALL inside block
        if _is_word(tok, "discard"):
            prev = tokens[i - 1] if i > 0 else None
            at_stmt_start = (
                prev is None
                or prev == ("SYM", ";")
                or (
                    prev[0] == "WORD"
                    and prev[1] in ("begin", "then", "else", "loop", "do", "atomic")
                )
            )
            if at_stmt_start and i + 1 < n and _is_word(tokens[i + 1], "all"):
                return "DISCARD ALL inside block"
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
            if tokens[i + 1][0] == "WORD" and tokens[i + 1][1] in (
                "role", "user", "database", "system",
            ):
                end_stmt = i + 2
                while end_stmt < n and tokens[end_stmt] != ("SYM", ";"):
                    end_stmt += 1
                for p in range(i + 2, end_stmt - 1):
                    if _is_word(tokens[p], "set") and _is_ident(tokens[p + 1]) and tokens[p + 1][1].lower() in ("search_path", "schema"):
                        return f"ALTER {tokens[i + 1][1].upper()} SET {tokens[p + 1][1]} inside block"
                    if _is_word(tokens[p], "reset") and _is_ident(tokens[p + 1]) and tokens[p + 1][1].lower() in ("search_path", "all"):
                        return f"ALTER {tokens[i + 1][1].upper()} RESET {tokens[p + 1][1]} inside block"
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
        # EXPLAIN inside block (EXPLAIN ANALYZE executes CREATE TABLE AS / SELECT INTO / MATVIEW)
        elif _is_word(tok, "explain"):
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
                return "EXPLAIN inside block"
        # IMPORT FOREIGN SCHEMA inside block
        elif (
            _is_word(tok, "import")
            and i + 2 < n
            and _is_word(tokens[i + 1], "foreign")
            and _is_word(tokens[i + 2], "schema")
        ):
            return "IMPORT FOREIGN SCHEMA inside block"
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

            # Top-level SET [LOCAL|SESSION] search_path / SCHEMA / ROLE / SESSION AUTHORIZATION -> fail closed
            if _is_word(stmt[0], "set"):
                k = 1
                if (
                    k + 1 < len(stmt)
                    and _is_word(stmt[k], "session")
                    and _is_word(stmt[k + 1], "authorization")
                ):
                    raise ValueError(
                        f"{source_name}: top-level SET SESSION AUTHORIZATION is refused"
                    )
                if k < len(stmt) and stmt[k][0] == "WORD" and stmt[k][1] in ("local", "session"):
                    k += 1
                if (
                    k + 1 < len(stmt)
                    and _is_word(stmt[k], "session")
                    and _is_word(stmt[k + 1], "authorization")
                ):
                    raise ValueError(
                        f"{source_name}: top-level SET SESSION AUTHORIZATION is refused"
                    )
                if k < len(stmt) and _is_ident(stmt[k]) and stmt[k][1].lower() in (
                    "search_path", "schema", "role",
                ):
                    raise ValueError(
                        f"{source_name}: top-level SET {stmt[k][1]} is refused; "
                        "qualify every schema explicitly"
                    )
                continue

            # Top-level RESET search_path / ALL / ROLE / SESSION AUTHORIZATION -> fail closed
            if _is_word(stmt[0], "reset") and len(stmt) >= 2:
                if (
                    len(stmt) >= 3
                    and _is_word(stmt[1], "session")
                    and _is_word(stmt[2], "authorization")
                ):
                    raise ValueError(
                        f"{source_name}: top-level RESET SESSION AUTHORIZATION is refused"
                    )
                if _is_ident(stmt[1]) and stmt[1][1].lower() in (
                    "search_path", "all", "role",
                ):
                    raise ValueError(
                        f"{source_name}: top-level RESET {stmt[1][1]} is refused; "
                        "qualify every schema explicitly"
                    )
                continue

            # Top-level DISCARD ALL -> fail closed (resets session search_path / temp state)
            if _is_word(stmt[0], "discard") and len(stmt) >= 2 and _is_word(stmt[1], "all"):
                raise ValueError(
                    f"{source_name}: top-level DISCARD ALL is refused; "
                    "qualify every schema explicitly"
                )

            # Top-level EXPLAIN [...] -> fail closed (EXPLAIN ANALYZE executes
            # CREATE TABLE AS, SELECT ... INTO, CREATE MATERIALIZED VIEW, etc.)
            if _is_word(stmt[0], "explain"):
                raise ValueError(
                    f"{source_name}: EXPLAIN is refused statically because "
                    "EXPLAIN ANALYZE can execute DDL and create relations"
                )

            # Top-level IMPORT FOREIGN SCHEMA -> fail closed (creates persisted
            # relkind='f' foreign tables outside explicit CREATE TABLE DDL)
            if (
                _is_word(stmt[0], "import")
                and len(stmt) >= 3
                and _is_word(stmt[1], "foreign")
                and _is_word(stmt[2], "schema")
            ):
                raise ValueError(
                    f"{source_name}: IMPORT FOREIGN SCHEMA is refused statically; "
                    "persisted foreign tables require explicit manifest coverage"
                )

            # Top-level SELECT ... INTO / WITH ... SELECT ... INTO -> fail closed
            if _has_select_into(stmt):
                raise ValueError(
                    f"{source_name}: SELECT ... INTO is refused because it "
                    "creates a relation outside explicit CREATE TABLE DDL"
                )

            # Top-level DO [LANGUAGE ...] <body> -> fail closed if stringless or DDL / opaque EXECUTE
            if _is_word(stmt[0], "do"):
                str_bodies = [tok[1] for tok in stmt[1:] if tok[0] == "STRING"]
                if not str_bodies:
                    raise ValueError(
                        f"{source_name}: stringless or opaque DO statement is refused statically"
                    )
                for body in str_bodies:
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

            # Top-level ALTER SCHEMA / ALTER TYPE / ALTER ROLE|USER|DATABASE|SYSTEM SET|RESET search_path -> fail closed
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
                if stmt[1][0] == "WORD" and stmt[1][1] in (
                    "role", "user", "database", "system",
                ):
                    for k in range(2, len(stmt) - 1):
                        if _is_word(stmt[k], "set") and _is_ident(stmt[k + 1]) and stmt[k + 1][1].lower() in ("search_path", "schema"):
                            raise ValueError(
                                f"{source_name}: ALTER {stmt[1][1].upper()} SET {stmt[k + 1][1]} "
                                "is refused; qualify every schema explicitly"
                            )
                        if _is_word(stmt[k], "reset") and _is_ident(stmt[k + 1]) and stmt[k + 1][1].lower() in ("search_path", "all"):
                            raise ValueError(
                                f"{source_name}: ALTER {stmt[1][1].upper()} RESET {stmt[k + 1][1]} "
                                "is refused; qualify every schema explicitly"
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
                    fn_kind = stmt[j_fn][1].upper()
                    # Fail closed on SQL-standard `BEGIN ATOMIC ... END` bodies
                    for k in range(j_fn + 1, len(stmt) - 1):
                        if _is_word(stmt[k], "begin") and _is_word(stmt[k + 1], "atomic"):
                            raise ValueError(
                                f"{source_name}: BEGIN ATOMIC {fn_kind} body is refused statically"
                            )
                    # Require explicit `AS '<body_string>'` (refuse stringless `RETURN` or C-lib `AS 'obj', 'sym'`)
                    found_as_body = False
                    for k in range(j_fn + 1, len(stmt)):
                        if _is_word(stmt[k], "as") and k + 1 < len(stmt) and stmt[k + 1][0] == "STRING":
                            if k + 2 < len(stmt) and stmt[k + 2] == ("SYM", ","):
                                raise ValueError(
                                    f"{source_name}: external C-library AS clause in "
                                    f"CREATE {fn_kind} is refused statically"
                                )
                            found_as_body = True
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
                                    f"CREATE {fn_kind} ({hit})"
                                )
                    if not found_as_body:
                        raise ValueError(
                            f"{source_name}: CREATE {fn_kind} without an explicit "
                            "AS <string> body is refused statically"
                        )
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
                    if act[0][0] != "WORD":
                        raise ValueError(
                            f"{source_name}: unexpected ALTER TABLE action token on "
                            f"{schema}.{table}: {act[:4]}"
                        )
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
                        if (
                            k + 1 >= len(act)
                            or not _is_ident(act[k])
                            or not _is_ident(act[k + 1])
                        ):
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
                    schema, table, end_k = _read_qname(part, 0)
                    if end_k < len(part) and not (
                        len(part) == end_k + 1
                        and part[end_k][0] == "WORD"
                        and part[end_k][1] in ("cascade", "restrict")
                    ):
                        raise ValueError(
                            f"{source_name}: unexpected trailing tokens in DROP TABLE "
                            f"{schema}.{table}: {part[end_k:end_k + 4]}"
                        )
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

    # Strip all combining marks (Mn/Me/Mc), apply NFKD compatibility
    # decomposition (folding fullwidth/math-italic confusables like "ＴＢＤ" and
    # "𝑝𝑙𝑎𝑐𝑒ℎ𝑜𝑙𝑑𝑒𝑟" AND decomposing precomposed diacritics like "TōDō plácehölder"),
    # and re-strip combining marks NFKD emitted.
    base_text = "".join(
        ch for ch in purpose
        if unicodedata.category(ch) not in ("Mn", "Me", "Mc")
    )
    normalized = unicodedata.normalize("NFKD", base_text)
    normalized = "".join(
        ch for ch in normalized
        if unicodedata.category(ch) not in ("Mn", "Me", "Mc")
    )
    collapsed = " ".join(normalized.split())
    folded = collapsed.translate(_CONFUSABLE_TO_LATIN)
    errs: list[str] = []
    if _has_mixed_script_word(collapsed):
        errs.append(
            f"{fq}: purpose contains mixed-script confusable word(s): {purpose!r}"
        )
    if any(ch.isalpha() and not ch.isascii() for ch in collapsed):
        errs.append(
            f"{fq}: purpose contains non-ASCII alphabetic characters: {purpose!r}"
        )
    if len(collapsed) < MIN_PURPOSE_LEN:
        errs.append(
            f"{fq}: purpose too short (< {MIN_PURPOSE_LEN} collapsed base chars): "
            f"{purpose!r}"
        )
    distinct_alpha = {ch.lower() for ch in folded if ch.isalpha()}
    if len(distinct_alpha) < 3:
        errs.append(
            f"{fq}: purpose must contain at least 3 distinct alphabetic "
            f"letters: {purpose!r}"
        )
    alpha_words = _ALPHA_WORD_RE.findall(folded)
    if len(alpha_words) < 2:
        errs.append(
            f"{fq}: purpose must contain at least 2 alphabetic words: "
            f"{purpose!r}"
        )
    if _REPEAT_CHAR_RE.search(folded):
        errs.append(
            f"{fq}: purpose contains a repeated-character run (>= 4): "
            f"{purpose!r}"
        )
    norm_tokens = [w.lower() for w in _WORD_RE.findall(folded)]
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

    def test_legal_holds_scope_classified_as_member_contact_and_pinned(self):
        """Round 2 P1-3: `spine.legal_holds.scope` stores raw `person_ref`
        for `kind == 'person'` and must be classified as `member_contact` and
        pinned in `PERMANENT_MEMBER_DATA_COLUMNS`."""
        manifest = load_manifest(MANIFEST_PATH)
        entry = manifest["spine"]["legal_holds"]["scope"]
        self.assertEqual(entry["data_class"], "member_contact")
        self.assertEqual(entry["retention_basis"], "permanent_proof")
        self.assertIn("person_ref", entry["purpose"])
        self.assertIn(("spine", "legal_holds", "scope"), PERMANENT_MEMBER_DATA_COLUMNS)

    def test_manifest_purposes_match_schema_constraints_and_envelope_mode(self):
        """Round 2 P2-4: verify the 7 factual manifest purposes match actual
        migrations' CHECK constraints and `envelope.py` wrap mode."""
        manifest = load_manifest(MANIFEST_PATH)
        pause_cause = manifest["spine"]["retention_pauses"]["cause"]["purpose"]
        for tok in ("hold", "discovery", "restore", "exit"):
            self.assertIn(tok, pause_cause)
        self.assertNotIn("legal_hold", pause_cause)
        self.assertNotIn("open_appeal", pause_cause)

        clock_state = manifest["spine"]["retention_clocks"]["state"]["purpose"]
        for tok in ("running", "paused"):
            self.assertIn(tok, clock_state)
        self.assertNotIn("shredded", clock_state)

        supp_reason = manifest["spine"]["endpoint_suppressions"]["reason"]["purpose"]
        for tok in ("reassigned", "closed", "confirmed_departed", "channel_opt_out"):
            self.assertIn(tok, supp_reason)

        outbox_state = manifest["spine"]["outbox"]["state"]["purpose"]
        for tok in ("pending", "claimed", "executed", "acknowledged", "dead_letter"):
            self.assertIn(tok, outbox_state)
        self.assertNotIn("dead_lettered", outbox_state)

        attempt_state = manifest["spine"]["page_delivery_attempts"]["state"]["purpose"]
        for tok in ("submitting", "unknown", "accepted", "refused"):
            self.assertIn(tok, attempt_state)

        delta_dir = manifest["spine"]["impact_deltas"]["direction"]["purpose"]
        for tok in ("addition", "removal"):
            self.assertIn(tok, delta_dir)
        self.assertNotIn("expand", delta_dir)
        self.assertNotIn("shrink", delta_dir)

        wrapped_dek = manifest["spine"]["dek_registry"]["wrapped_dek"]["purpose"]
        self.assertIn("unwrapped", wrapped_dek.lower())
        self.assertNotIn("KMS-wrapped", wrapped_dek)

        # Round 2b P2-2: 6 remaining CHECK-constraint purpose alignments
        actor_type = manifest["spine"]["events"]["actor_type"]["purpose"]
        for tok in ("human", "ai_run", "system_job"):
            self.assertIn(tok, actor_type)
        self.assertNotIn("member", actor_type)

        eh_mode = manifest["spine"]["emergency_handoff_artifacts"]["mode"]["purpose"]
        for tok in ("fake_auto", "human_relay"):
            self.assertIn(tok, eh_mode)
        self.assertNotIn("live or shadow", eh_mode)

        freeze_action = manifest["spine"]["send_freeze_episodes"]["action"]["purpose"]
        for tok in ("frozen", "unfrozen"):
            self.assertIn(tok, freeze_action)
        self.assertNotIn("'freeze'", freeze_action)
        self.assertNotIn("'lift'", freeze_action)

        ont_kind = manifest["spine"]["ontology_types"]["kind"]["purpose"]
        for tok in ("entity", "edge"):
            self.assertIn(tok, ont_kind)
        self.assertNotIn("'node'", ont_kind)

        vocab_kind = manifest["spine"]["taxonomy_vocab"]["kind"]["purpose"]
        for tok in ("condition", "facet", "impact"):
            self.assertIn(tok, vocab_kind)
        self.assertNotIn("severity", vocab_kind)

        vparam_kind = manifest["spine"]["verification_params"]["kind"]["purpose"]
        for tok in ("floor", "reason", "window"):
            self.assertIn(tok, vparam_kind)
        self.assertNotIn("threshold", vparam_kind)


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
            # Round 2 P2-4: Cyrillic / Greek confusable homoglyph placeholder & mixed-script spoofs
            "\u0422BD \u0440l\u0430\u0441\u0435h\u043eld\u0435r",
            "\u0422\u041eD\u041e fill this purpose later",
            "\u039d/\u0391 for this record",
            "This is a \u0440l\u0430\u0441\u0435h\u043eld\u0435r field",
            "F\u0399\u03a7\u039c\u0395 document this column",
            "\u0430a\u0430a marks a condition",
            # Round 2b P2-1: precomposed diacritics (NFKD), small caps, pure non-Latin homoglyphs
            "T\u014dD\u014d pl\u00e1ceh\u00f6lder",
            "\u1d1b\u0299\u1d05 \u1d18\u029f\u1d00\u1d04\u1d07\u029c\u1d0f\u029f\u1d05\u1d07\u0280",
            "\u0422\u0412\u0414 \u043f\u043b\u0435\u0439\u0441\u0445\u043e\u043b\u0434\u0435\u0440",
            "\u03a4\u0392\u0394 \u03c0\u03bb\u03b1\u03b9\u03c3\u03b9\u03bf",
            "\u13a2\u13f4\u13a0 \u13d5\u13aa\u13a0\u13df\u13ac\u13bb\u13be",
            "\u054f\u0555\u0534\u0555 \u0583\u056c\u0561\u056e\u0565\u0570\u0585\u056c\u0564\u0565\u0580",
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

    def test_fails_closed_on_round2_13_static_sql_bypasses(self):
        """Round 2 P1-1: all 13 Layer A static SQL parser bypasses fail closed."""
        refused_cases = [
            # (a) Non-ASCII non-alpha bytes (ord >= 0x80) in PG18 scan.l dollar-quote tags
            (
                "r2_p1_1a_do_non_ascii_dolq_start",
                "DO $\u00a7$ BEGIN CREATE TABLE spine.dolq_do_1 (secret_phone text); END $\u00a7$;",
            ),
            (
                "r2_p1_1a_do_non_ascii_dolq_cont",
                "DO $a\u00a7$ BEGIN ALTER TABLE spine.reports ADD COLUMN dolq_do_2 text; END $a\u00a7$;",
            ),
            (
                "r2_p1_1a_fn_non_ascii_dolq_start",
                "CREATE FUNCTION spine.dolq_fn_1() RETURNS void LANGUAGE plpgsql AS "
                "$\u00a7$ BEGIN CREATE TABLE spine.dolq_fn_t1 (secret_phone text); END $\u00a7$;",
            ),
            (
                "r2_p1_1a_fn_non_ascii_dolq_cont",
                "CREATE FUNCTION spine.dolq_fn_2() RETURNS void LANGUAGE plpgsql AS "
                "$a\u00a7$ BEGIN ALTER TABLE spine.reports ADD COLUMN dolq_fn_c2 text; END $a\u00a7$;",
            ),
            # (b) EXPLAIN ANALYZE / EXPLAIN (ANALYZE, FORMAT JSON) top-level & inside SQL bodies
            (
                "r2_p1_1b_explain_analyze_ctas",
                "EXPLAIN ANALYZE CREATE TABLE spine.exp_ctas AS SELECT 1 AS secret;",
            ),
            (
                "r2_p1_1b_explain_opts_select_into",
                "EXPLAIN (ANALYZE, FORMAT JSON) SELECT 1 AS secret INTO spine.exp_into;",
            ),
            (
                "r2_p1_1b_explain_analyze_matview",
                "EXPLAIN ANALYZE CREATE MATERIALIZED VIEW spine.exp_mv AS SELECT 1 AS secret;",
            ),
            (
                "r2_p1_1b_explain_inside_language_sql_fn",
                "CREATE FUNCTION spine.exp_sql_fn() RETURNS void LANGUAGE sql AS "
                "$$ EXPLAIN ANALYZE CREATE TABLE spine.exp_fn_t AS SELECT 1 AS secret; $$;",
            ),
            (
                "r2_p1_1b_explain_inside_do_execute",
                "DO $$ BEGIN EXECUTE 'EXPLAIN (ANALYZE, FORMAT JSON) "
                "CREATE TABLE spine.exp_do_t AS SELECT 1 AS secret'; END $$;",
            ),
            # (c) PG14+ WITH RECURSIVE ... SEARCH / CYCLE before SELECT ... INTO
            (
                "r2_p1_1c_with_recursive_search_breadth_into",
                "WITH RECURSIVE t(n) AS (VALUES (1) UNION ALL SELECT n + 1 FROM t WHERE n < 2) "
                "SEARCH BREADTH FIRST BY n SET ord SELECT n INTO spine.search_into FROM t;",
            ),
            (
                "r2_p1_1c_with_recursive_search_depth_into",
                "WITH RECURSIVE t(n) AS (VALUES (1) UNION ALL SELECT n + 1 FROM t WHERE n < 2) "
                "SEARCH DEPTH FIRST BY n SET ord SELECT n INTO spine.search_depth_into FROM t;",
            ),
            (
                "r2_p1_1c_with_recursive_cycle_to_default_into",
                "WITH RECURSIVE t(n) AS (VALUES (1) UNION ALL SELECT n + 1 FROM t WHERE n < 2) "
                "CYCLE n SET is_cycle TO 'Y' DEFAULT 'N' USING path "
                "SELECT n INTO spine.cycle_into FROM t;",
            ),
            (
                "r2_p1_1c_with_recursive_cycle_short_into",
                "WITH RECURSIVE t(n) AS (VALUES (1) UNION ALL SELECT n + 1 FROM t WHERE n < 2) "
                "CYCLE n SET is_cycle USING path SELECT n INTO spine.cycle_short_into FROM t;",
            ),
            (
                "r2_p1_1c_with_recursive_search_into_in_do",
                "DO $$ BEGIN WITH RECURSIVE t(n) AS (VALUES (1)) "
                "SEARCH BREADTH FIRST BY n SET ord SELECT n INTO spine.do_search_into FROM t; END $$;",
            ),
            # (d) Multi-statement BEGIN ATOMIC ... END + stringless DO / function bodies
            (
                "r2_p1_1d_begin_atomic_multi_stmt_masks_drop",
                "CREATE TABLE spine.ba_tbl (id uuid PRIMARY KEY); "
                "ALTER TABLE spine.ba_tbl ADD COLUMN secret_phone text; "
                "CREATE FUNCTION spine.ba_mask() RETURNS void LANGUAGE sql BEGIN ATOMIC "
                "SELECT 1; ALTER TABLE spine.ba_tbl DROP COLUMN secret_phone; END;",
            ),
            (
                "r2_p1_1d_begin_atomic_case_end_masks_drop",
                "CREATE TABLE spine.ba_case (id uuid PRIMARY KEY); "
                "ALTER TABLE spine.ba_case ADD COLUMN secret_phone text; "
                "CREATE FUNCTION spine.ba_case_mask() RETURNS void LANGUAGE sql BEGIN ATOMIC "
                "SELECT CASE WHEN true THEN 1 ELSE 2 END; "
                "ALTER TABLE spine.ba_case DROP COLUMN secret_phone; END;",
            ),
            (
                "r2_p1_1d_begin_atomic_benign_refused",
                "CREATE FUNCTION spine.ba_benign() RETURNS int LANGUAGE sql BEGIN ATOMIC SELECT 1; END;",
            ),
            (
                "r2_p1_1d_function_return_expr_refused",
                "CREATE FUNCTION spine.ret_fn() RETURNS int LANGUAGE sql RETURN 1;",
            ),
            (
                "r2_p1_1d_stringless_do_refused",
                "DO LANGUAGE plpgsql;",
            ),
            # (e) IMPORT FOREIGN SCHEMA
            (
                "r2_p1_1e_import_foreign_schema_top_level",
                "IMPORT FOREIGN SCHEMA remote_pub FROM SERVER remote_srv INTO spine;",
            ),
            (
                "r2_p1_1e_import_foreign_schema_in_do",
                "DO $$ BEGIN IMPORT FOREIGN SCHEMA remote_pub FROM SERVER remote_srv INTO spine; END $$;",
            ),
        ]
        for label, sql in refused_cases:
            with self.subTest(bypass=label):
                with self.assertRaises(ValueError, msg=f"bypass {label} was not refused"):
                    derive_tables_from_sql([("9999_r2_p1_1.sql", sql)])

        # (a) Plain CREATE TABLE with non-ASCII dollar-quote default containing ')'
        dolq_tbl_sql = (
            "CREATE TABLE spine.dolq_hidden "
            "(id text DEFAULT $\u00a7$)$\u00a7$, secret_phone text NOT NULL);"
        )
        self.assertEqual(
            derive_tables_from_sql([("9999_dolq_tbl.sql", dolq_tbl_sql)]),
            {("spine", "dolq_hidden"): ["id", "secret_phone"]},
        )

    def test_forbids_delete_unconditionally_round2_triggers_and_rules(self):
        """Round 2 P1-2: default-level RAISE, RAISE USING, BEFORE ROW RETURN NULL,
        ELSIF/CASE DELETE branches, string-literal comment false-positive cure,
        AFTER DELETE distinction, and ON DELETE DO INSTEAD NOTHING rules."""
        # Default-level RAISE '...' and RAISE USING ... abort on BOTH BEFORE and AFTER
        for body in (
            "BEGIN RAISE 'no delete allowed'; END",
            "BEGIN RAISE USING ERRCODE = '23514', MESSAGE = 'no delete allowed'; END",
            "BEGIN IF TG_OP = 'INSERT' THEN RETURN NEW; "
            "ELSIF TG_OP = 'DELETE' THEN RAISE 'no delete'; END IF; RETURN NEW; END",
            "BEGIN CASE TG_OP WHEN 'INSERT' THEN RETURN NEW; "
            "WHEN 'DELETE' THEN RAISE USING MESSAGE = 'immutable'; END CASE; END",
            "BEGIN CASE WHEN TG_OP = 'UPDATE' THEN RETURN NEW; "
            "WHEN TG_OP = 'DELETE' THEN RAISE 'immutable'; END CASE; END",
        ):
            with self.subTest(raise_body=body):
                self.assertTrue(forbids_delete_unconditionally(body))
                self.assertTrue(forbids_delete_unconditionally(body, is_before_row=False))

        # BEFORE DELETE FOR EACH ROW RETURN NULL suppresses delete, AFTER/STATEMENT does not
        for body in (
            "BEGIN RETURN NULL; END",
            "BEGIN IF TG_OP = 'UPDATE' THEN RETURN NEW; "
            "ELSIF TG_OP = 'DELETE' THEN RETURN NULL; END IF; RETURN NEW; END",
            "BEGIN CASE TG_OP WHEN 'INSERT' THEN RETURN NEW; "
            "WHEN 'DELETE' THEN RETURN NULL; END CASE; END",
        ):
            with self.subTest(return_null_body=body):
                self.assertTrue(forbids_delete_unconditionally(body, is_before_row=True))
                self.assertFalse(forbids_delete_unconditionally(body, is_before_row=False))

        # False-positive cures: '--' / '/*' inside string literals, RAISE NOTICE,
        # AFTER DELETE trigger that only raises on UPDATE and returns NULL, and
        # real 0126 AFTER constraint trigger spine.card_holds_at_constraint().
        for body, is_before_row in (
            (
                "BEGIN IF TG_OP = 'UPDATE' THEN RAISE EXCEPTION 'no update -- see docs'; "
                "END IF; RETURN OLD; END",
                True,
            ),
            (
                "BEGIN IF TG_OP = 'UPDATE' THEN RAISE EXCEPTION 'no update /* see docs */'; "
                "END IF; RETURN OLD; END",
                True,
            ),
            (
                "BEGIN IF TG_OP = 'UPDATE' THEN RAISE EXCEPTION $m$no update -- docs$m$; "
                "END IF; RETURN OLD; END",
                True,
            ),
            ("BEGIN RAISE NOTICE 'deleting row'; RETURN OLD; END", True),
            (
                "BEGIN IF TG_OP = 'UPDATE' THEN RAISE EXCEPTION 'no update'; "
                "END IF; RETURN NULL; END",
                False,
            ),
            (
                "BEGIN IF TG_OP = 'DELETE' THEN PERFORM spine.validate_card_holds(OLD.tenant_id, OLD.card_id); "
                "ELSE PERFORM spine.validate_card_holds(NEW.tenant_id, NEW.card_id); END IF; RETURN NULL; END",
                False,
            ),
        ):
            with self.subTest(allowed_body=body, is_before_row=is_before_row):
                self.assertFalse(
                    forbids_delete_unconditionally(body, is_before_row=is_before_row)
                )

        # pg_rewrite ON DELETE DO INSTEAD NOTHING rules
        self.assertTrue(
            rule_forbids_delete_unconditionally(
                "CREATE RULE no_del AS\n    ON DELETE TO spine.kept DO INSTEAD  NOTHING;"
            )
        )
        self.assertFalse(
            rule_forbids_delete_unconditionally(
                "CREATE RULE cond_del AS\n    ON DELETE TO spine.kept WHERE (old.locked = true) DO INSTEAD  NOTHING;"
            )
        )
        self.assertFalse(
            rule_forbids_delete_unconditionally(
                "CREATE RULE also_del AS\n    ON DELETE TO spine.kept DO ALSO NOTHING;"
            )
        )

    def test_cures_local_attacker_5_blocking_catches(self):
        """Round 2b local attacker catches: P0-1 format() quote/comment breakout,
        P1-1 PG18 non-ASCII unquoted identifiers, P1-2 RETURN NEW / casts /
        DO INSTEAD rules / EXCEPTION handling."""
        # P0-1: EXECUTE format() %I / %L breakout inside strings, comments, dollar-quotes, qidents
        p0_1_cases = [
            (
                "format_pct_I_inside_single_quote",
                "DO $$ BEGIN EXECUTE format("
                "'SELECT ''x %I*/; CREATE TABLE spine.leak (a text) --''', 'y''');"
                " END $$;",
            ),
            (
                "format_pct_L_inside_single_quote",
                "DO $$ BEGIN EXECUTE format("
                "'SELECT ''x %L''', '; CREATE TABLE spine.leak2 (a text); --');"
                " END $$;",
            ),
            (
                "format_pct_L_inside_line_comment",
                "DO $$ BEGIN EXECUTE format("
                "'SELECT 1 -- %L', E'\\nCREATE TABLE spine.leak3 (a text)');"
                " END $$;",
            ),
            (
                "format_pct_L_inside_block_comment",
                "DO $$ BEGIN EXECUTE format("
                "'SELECT 1 /* %L */', '*/ CREATE TABLE spine.leak4 (a text) /*');"
                " END $$;",
            ),
            (
                "format_pct_L_inside_dollar_quote",
                "DO $$ BEGIN EXECUTE format("
                "'SELECT $q$ %L $q$', '$q$; CREATE TABLE spine.leak5 (a text); SELECT $q$');"
                " END $$;",
            ),
            (
                "format_unterminated_quote_with_pct_L",
                "DO $$ BEGIN EXECUTE format("
                "'SELECT ''%L', '; CREATE TABLE spine.leak6 (a text); --');"
                " END $$;",
            ),
        ]
        for label, sql in p0_1_cases:
            with self.subTest(p0_1=label):
                with self.assertRaises(ValueError, msg=f"P0-1 bypass {label} was not refused"):
                    derive_tables_from_sql([("9999_p0_1.sql", sql)])

        # P1-1: PG18 scan.l non-ASCII bytes (>= 0x80) inside unquoted identifiers
        p1_1_add_sql = (
            "CREATE TABLE spine.id_tbl (card_id uuid PRIMARY KEY);\n"
            "ALTER TABLE spine.id_tbl ADD COLUMN IF NOT EXISTS card_id\u00a7secret text;\n"
        )
        self.assertEqual(
            derive_tables_from_sql([("9999_p1_1_add.sql", p1_1_add_sql)]),
            {("spine", "id_tbl"): ["card_id", "card_id\u00a7secret"]},
        )

        p1_1_rename_sql = (
            "CREATE TABLE spine.id_tbl (card_id uuid PRIMARY KEY);\n"
            "ALTER TABLE spine.id_tbl RENAME COLUMN card_id TO card_id\u00a7new;\n"
        )
        self.assertEqual(
            derive_tables_from_sql([("9999_p1_1_ren.sql", p1_1_rename_sql)]),
            {("spine", "id_tbl"): ["card_id\u00a7new"]},
        )

        p1_1_drop_sql = (
            "CREATE TABLE spine.id_tbl (card_id uuid PRIMARY KEY);\n"
            "ALTER TABLE spine.id_tbl DROP COLUMN IF EXISTS card_id\u00a7nonexistent;\n"
        )
        self.assertEqual(
            derive_tables_from_sql([("9999_p1_1_drop.sql", p1_1_drop_sql)]),
            {("spine", "id_tbl"): ["card_id"]},
        )

        # Malformed ADD COLUMN missing type identifier fails closed
        with self.assertRaises(ValueError):
            derive_tables_from_sql([
                (
                    "9999_p1_1_bad_add.sql",
                    "CREATE TABLE spine.id_tbl (id uuid); "
                    "ALTER TABLE spine.id_tbl ADD COLUMN broken_col;",
                )
            ])

        # P1-2(a): BEFORE DELETE FOR EACH ROW RETURN NEW / NULL::type / CAST(NULL AS ...)
        for body in (
            "BEGIN RETURN NEW; END",
            "BEGIN RETURN NULL::record; END",
            "BEGIN RETURN CAST(NULL AS record); END",
            "BEGIN RETURN (NEW)::record; END",
        ):
            with self.subTest(p1_2a=body):
                self.assertTrue(forbids_delete_unconditionally(body, is_before_row=True))
                self.assertFalse(forbids_delete_unconditionally(body, is_before_row=False))

        # P1-2(b): ANY unconditional ON DELETE DO INSTEAD rule on a base table forbids DELETE
        for ruledef in (
            "CREATE RULE r AS\n    ON DELETE TO spine.kept DO INSTEAD SELECT 1 AS delete;",
            "CREATE RULE r AS\n    ON DELETE TO spine.kept DO INSTEAD DELETE FROM spine.other WHERE false;",
        ):
            with self.subTest(p1_2b=ruledef):
                self.assertTrue(rule_forbids_delete_unconditionally(ruledef))

        # P1-2(c): Caught EXCEPTION blocks distinguish RAISE aborts from RETURN NULL
        self.assertFalse(
            forbids_delete_unconditionally(
                "BEGIN RAISE EXCEPTION 'caught'; EXCEPTION WHEN OTHERS THEN RETURN OLD; END",
                is_before_row=True,
            )
        )
        self.assertTrue(
            forbids_delete_unconditionally(
                "BEGIN RAISE EXCEPTION 're-raised'; EXCEPTION WHEN OTHERS THEN RAISE; END",
                is_before_row=True,
            )
        )
        self.assertTrue(
            forbids_delete_unconditionally(
                "BEGIN RETURN NULL; EXCEPTION WHEN OTHERS THEN RETURN OLD; END",
                is_before_row=True,
            )
        )
        self.assertFalse(
            forbids_delete_unconditionally(
                "BEGIN BEGIN RAISE EXCEPTION 'caught'; EXCEPTION WHEN OTHERS THEN RETURN OLD; END; "
                "RAISE EXCEPTION 'unreachable'; END",
                is_before_row=True,
            )
        )

    def test_fails_closed_on_delta_p0_1_format_keyword_synthesis_and_concat(self):
        """Delta Local Attacker P0-1: EXECUTE [pg_catalog.]format() must never
        synthesize unreserved DDL keywords via %I or glue adjacent %I%I into
        reserved keywords (CREATE/TABLE/INTO), nor allow non-ALTER-TABLE shapes."""
        vectors = [
            (
                "do_format_unreserved_alter_add",
                "DO $$ BEGIN EXECUTE format("
                "'%I TABLE spine.reports %I COLUMN fmt_unres_leak text', 'alter', 'add');"
                " END $$;",
            ),
            (
                "do_format_adjacent_concat_create_table",
                "DO $$ BEGIN EXECUTE format("
                "'%I%I %I%I spine.fmt_concat_pwn (secret_phone text)', 'cre', 'ate', 'tab', 'le');"
                " END $$;",
            ),
            (
                "do_format_adjacent_concat_select_into",
                "DO $$ BEGIN EXECUTE format("
                "'SELECT 1 %I%I spine.pwn_into', 'i', 'nto');"
                " END $$;",
            ),
            (
                "do_format_set_search_path",
                "DO $$ BEGIN EXECUTE format("
                "'%I %I = public', 'set', 'search_path');"
                " END $$;",
            ),
            (
                "do_format_select_set_config",
                "DO $$ BEGIN EXECUTE format("
                "'SELECT %I(%L, %L, false)', 'set_config', 'search_path', 'public');"
                " END $$;",
            ),
            (
                "do_format_drop_table",
                "DO $$ BEGIN EXECUTE format("
                "'%I TABLE spine.reports', 'drop');"
                " END $$;",
            ),
            (
                "do_format_explain_analyze_ctas",
                "DO $$ BEGIN EXECUTE format("
                "'%I ANALYZE %I%I %I%I spine.exp_pwn AS SELECT 1 AS secret', "
                "'explain', 'cre', 'ate', 'tab', 'le');"
                " END $$;",
            ),
            (
                "fn_pg_catalog_format_unreserved_alter_add",
                "CREATE FUNCTION spine.fn_fmt_unres() RETURNS void LANGUAGE plpgsql AS $$ "
                "BEGIN EXECUTE pg_catalog.format("
                "'%I TABLE spine.reports %I COLUMN fmt_fn_leak text', 'alter', 'add');"
                " END $$;",
            ),
            (
                "fn_pg_catalog_format_adjacent_concat_create_table",
                "CREATE FUNCTION spine.fn_fmt_concat() RETURNS void LANGUAGE plpgsql AS $$ "
                "BEGIN EXECUTE pg_catalog.format("
                "'%I%I %I%I spine.fmt_fn_pwn (secret_phone text)', 'cre', 'ate', 'tab', 'le');"
                " END $$;",
            ),
        ]
        for label, sql in vectors:
            with self.subTest(delta_p0_1=label):
                with self.assertRaises(ValueError, msg=f"Delta P0-1 vector {label} was not refused"):
                    derive_tables_from_sql([("9999_delta_p0_1.sql", sql)])

    def test_cures_round3_final_5_findings(self):
        """Side-Kick Round 2 -> Round 3 FINAL (4 [P1] / 1 [P2]):
        P1-1: 3-part <db>.<schema>.<table> DDL & 4-part refusal
        P1-2: Non-ASCII whitespace (U+00A0 NBSP, U+2000, U+3000) as PG18 ident chars
        P1-3: _split_statements begin atomic hijack & unterminated EOF fail-closed
        P1-4: LOOP triggers, tautological WHERE/WHEN, RESET/ALTER ROLE search_path
        P2-1: Case-sensitive TG_OP comparisons ('delete' != 'DELETE')."""
        # P1-1: 3-part database-qualified ALTER TABLE & DROP TABLE & CREATE TABLE
        three_part_sql = """
        CREATE TABLE postgres.spine.t3 (id uuid PRIMARY KEY, keep_col text);
        ALTER TABLE postgres.spine.t3 ADD COLUMN secret_col text;
        ALTER TABLE postgres.spine.t3 RENAME COLUMN keep_col TO kept_col;
        CREATE TABLE spine.drop_a (id uuid);
        CREATE TABLE spine.drop_b (id uuid);
        DROP TABLE IF EXISTS spine.drop_a, postgres.spine.drop_b;
        """
        with self.subTest(finding="p1_1_three_part_ddl"):
            self.assertEqual(
                derive_tables_from_sql([("9999_p1_1_3part.sql", three_part_sql)]),
                {("spine", "t3"): ["id", "kept_col", "secret_col"]},
            )
        with self.subTest(finding="p1_1_three_part_drop_col_and_set_schema"):
            sql = (
                "CREATE TABLE spine.t3b (id uuid, drop_me text);\n"
                "ALTER TABLE postgres.spine.t3b DROP COLUMN drop_me;\n"
                "ALTER TABLE postgres.spine.t3b SET SCHEMA other_s;\n"
            )
            self.assertEqual(
                derive_tables_from_sql([("9999_p1_1_3part_b.sql", sql)]),
                {("other_s", "t3b"): ["id"]},
            )
        with self.subTest(finding="p1_1_four_part_refused"):
            with self.assertRaises(ValueError):
                derive_tables_from_sql([
                    ("9999_p1_1_4part.sql", "ALTER TABLE a.b.c.d ADD COLUMN x text;")
                ])

        # P1-2: Non-ASCII whitespace (NBSP U+00A0, U+2000, U+3000) is an identifier char in PG18
        nbsp_sql = (
            "CREATE TABLE spine.reports (card_id uuid PRIMARY KEY);\n"
            "CREATE TABLE IF NOT EXISTS spine.\u00a0reports (id uuid, secret_phone text);\n"
            "ALTER TABLE spine.reports ADD COLUMN IF NOT EXISTS \u00a0card_id text;\n"
            "ALTER TABLE spine.reports ADD COLUMN IF NOT EXISTS \u3000extra text;\n"
        )
        with self.subTest(finding="p1_2_non_ascii_ws_ident"):
            self.assertEqual(
                derive_tables_from_sql([("9999_p1_2_nbsp.sql", nbsp_sql)]),
                {
                    ("spine", "reports"): ["card_id", "\u00a0card_id", "\u3000extra"],
                    ("spine", "\u00a0reports"): ["id", "secret_phone"],
                },
            )
        with self.subTest(finding="p1_2_nbsp_before_format_spec_refused"):
            with self.assertRaises(ValueError):
                derive_tables_from_sql([
                    (
                        "9999_p1_2_fmt_nbsp.sql",
                        "DO $$ BEGIN EXECUTE format("
                        "'ALTER TABLE spine.\u00a0%I ENABLE ALWAYS TRIGGER t', 'reports');"
                        " END $$;",
                    )
                ])

        # P1-3: _split_statements begin atomic hijack outside CREATE FUNCTION/PROCEDURE
        hijack_cases = [
            (
                "create_temp_table_begin_atomic",
                "CREATE TABLE spine.base_t (id uuid);\n"
                "CREATE TEMP TABLE t_swallow (begin atomic);\n"
                "ALTER TABLE spine.base_t ADD COLUMN leaked text;\n",
            ),
            (
                "create_view_begin_atomic",
                "CREATE TABLE spine.base_t (id uuid);\n"
                "CREATE VIEW spine.v_swallow AS SELECT 1 FROM t(begin atomic);\n"
                "ALTER TABLE spine.base_t ADD COLUMN leaked text;\n",
            ),
            (
                "select_begin_atomic",
                "CREATE TABLE spine.base_t (id uuid);\n"
                "SELECT begin atomic FROM spine.base_t;\n"
                "ALTER TABLE spine.base_t ADD COLUMN leaked text;\n",
            ),
            (
                "alter_table_add_begin_atomic",
                "CREATE TABLE spine.base_t (id uuid);\n"
                "ALTER TABLE spine.base_t ADD COLUMN begin atomic;\n"
                "ALTER TABLE spine.base_t ADD COLUMN leaked text;\n",
            ),
        ]
        for label, sql in hijack_cases:
            with self.subTest(finding=f"p1_3_{label}"):
                tables = derive_tables_from_sql([("9999_p1_3.sql", sql)])
                self.assertIn("leaked", tables[("spine", "base_t")])

        with self.subTest(finding="p1_3_unterminated_begin_atomic_refused"):
            with self.assertRaises(ValueError):
                derive_tables_from_sql([
                    (
                        "9999_p1_3_eof.sql",
                        "CREATE FUNCTION spine.unterm() RETURNS void LANGUAGE sql "
                        "BEGIN ATOMIC SELECT 1;",
                    )
                ])

        # P1-4(a): Unconditional LOOP triggers (and labeled LOOP / WHILE true / FOR 1..1)
        for body in (
            "BEGIN LOOP RAISE EXCEPTION 'no delete'; END LOOP; END",
            "BEGIN <<lbl>> LOOP RETURN NULL; END LOOP lbl; END",
            "BEGIN WHILE true LOOP RAISE 'no delete'; END LOOP; END",
            "BEGIN FOR i IN 1..1 LOOP RAISE 'no delete'; END LOOP; END",
            "BEGIN LOOP IF TG_OP = 'DELETE' THEN RAISE 'no delete'; END IF; EXIT; END LOOP; END",
        ):
            with self.subTest(finding="p1_4_loop_forbids", body=body):
                self.assertTrue(forbids_delete_unconditionally(body, is_before_row=True))

        for body in (
            "BEGIN LOOP EXIT; RAISE EXCEPTION 'unreachable'; END LOOP; RETURN OLD; END",
            "BEGIN LOOP EXIT WHEN OLD.allow_del; RAISE EXCEPTION 'cond'; END LOOP; RETURN OLD; END",
            "BEGIN LOOP CONTINUE WHEN OLD.flag; RAISE EXCEPTION 'cond'; END LOOP; RETURN OLD; END",
            "BEGIN WHILE OLD.flag LOOP RAISE EXCEPTION 'cond'; END LOOP; RETURN OLD; END",
        ):
            with self.subTest(finding="p1_4_loop_allows", body=body):
                self.assertFalse(forbids_delete_unconditionally(body, is_before_row=True))

        # P1-4(b): Tautological WHERE rules & WHEN triggers
        for ruledef in (
            "CREATE RULE r AS ON DELETE TO spine.kept WHERE true DO INSTEAD NOTHING;",
            "CREATE RULE r AS ON DELETE TO spine.kept WHERE (true) DO INSTEAD NOTHING;",
            "CREATE RULE r AS ON DELETE TO spine.kept WHERE (NOT false) DO INSTEAD NOTHING;",
            "CREATE RULE r AS ON DELETE TO spine.kept WHERE (1 = 1) DO INSTEAD NOTHING;",
        ):
            with self.subTest(finding="p1_4_tautological_rule", ruledef=ruledef):
                self.assertTrue(rule_forbids_delete_unconditionally(ruledef))

        for trigdef in (
            "CREATE TRIGGER t BEFORE DELETE ON spine.kept FOR EACH ROW WHEN (true) EXECUTE FUNCTION spine.f()",
            "CREATE TRIGGER t BEFORE DELETE ON spine.kept FOR EACH ROW WHEN (NOT false) EXECUTE FUNCTION spine.f()",
            "CREATE TRIGGER t BEFORE DELETE ON spine.kept FOR EACH ROW WHEN (1 = 1) EXECUTE FUNCTION spine.f()",
            "CREATE TRIGGER t BEFORE DELETE ON spine.kept FOR EACH ROW WHEN (old IS NOT DISTINCT FROM old) EXECUTE FUNCTION spine.f()",
        ):
            with self.subTest(finding="p1_4_tautological_when", trigdef=trigdef):
                self.assertTrue(trigger_when_is_unconditional(trigdef))

        for trigdef in (
            "CREATE TRIGGER t BEFORE DELETE ON spine.send_policy FOR EACH ROW WHEN ((old.policy_key = 'freeze'::text)) EXECUTE FUNCTION spine.f()",
            "CREATE TRIGGER t BEFORE DELETE ON spine.kept FOR EACH ROW WHEN (old.locked = true) EXECUTE FUNCTION spine.f()",
            "CREATE TRIGGER t BEFORE DELETE ON spine.kept FOR EACH ROW WHEN (old.id = old.id) EXECUTE FUNCTION spine.f()",
        ):
            with self.subTest(finding="p1_4_conditional_when", trigdef=trigdef):
                self.assertFalse(trigger_when_is_unconditional(trigdef))

        # P1-4(c): RESET search_path / RESET ALL / ALTER ROLE|USER|DATABASE SET search_path
        search_path_cases = [
            ("reset_search_path", "RESET search_path;"),
            ("reset_all", "RESET ALL;"),
            ("alter_role_set_search_path", "ALTER ROLE postgres SET search_path = public;"),
            ("alter_user_set_search_path", "ALTER USER CURRENT_USER SET search_path TO public;"),
            ("alter_database_set_search_path", "ALTER DATABASE postgres SET search_path = public;"),
            ("alter_role_reset_search_path", "ALTER ROLE ALL RESET search_path;"),
            ("do_reset_search_path", "DO $$ BEGIN RESET search_path; END $$;"),
            ("do_reset_all", "DO $$ BEGIN RESET ALL; END $$;"),
            ("do_alter_role_set_sp", "DO $$ BEGIN ALTER ROLE postgres SET search_path = public; END $$;"),
        ]
        for label, sql in search_path_cases:
            with self.subTest(finding=f"p1_4_{label}"):
                with self.assertRaises(ValueError, msg=f"P1-4 search_path vector {label} was not refused"):
                    derive_tables_from_sql([("9999_p1_4_sp.sql", sql)])

        # P2-1: Case-sensitive TG_OP comparisons ('delete' != 'DELETE')
        for body in (
            "BEGIN IF TG_OP = 'delete' THEN RAISE EXCEPTION 'never runs'; END IF; RETURN OLD; END",
            "BEGIN IF TG_OP IN ('delete', 'update') THEN RAISE EXCEPTION 'never runs'; END IF; RETURN OLD; END",
            "BEGIN CASE TG_OP WHEN 'delete' THEN RAISE EXCEPTION 'never runs'; ELSE RETURN OLD; END CASE; END",
        ):
            with self.subTest(finding="p2_1_case_sensitive_false", body=body):
                self.assertFalse(forbids_delete_unconditionally(body, is_before_row=True))

        for body in (
            "BEGIN IF LOWER(TG_OP) = 'delete' THEN RAISE EXCEPTION 'forbids'; END IF; RETURN OLD; END",
            "BEGIN IF TG_OP ILIKE 'delete' THEN RAISE EXCEPTION 'forbids'; END IF; RETURN OLD; END",
        ):
            with self.subTest(finding="p2_1_case_insensitive_explicit_true", body=body):
                self.assertTrue(forbids_delete_unconditionally(body, is_before_row=True))

    def test_cures_round3b_local_attacker_3_p1_defects(self):
        """Local Attacker f65ae361 on 6580388d:
        P1-1: IF/ELSIF/CASE WHEN constant bools + maybe_allow / maybe_break propagation
        P1-2: PG18 deparsed ::<type>/CAST casts, IS [NOT] NULL tautologies, EXECUTE FUNCTION|PROCEDURE
        P1-3: SET ROLE / SET SESSION AUTHORIZATION / RESET ROLE|SESSION AUTHORIZATION / DISCARD ALL."""
        # P1-1: 7 FN cases (tautological IF / ELSIF / CASE WHEN)
        for body in (
            "BEGIN IF true THEN RAISE EXCEPTION 'no del'; END IF; RETURN OLD; END",
            "BEGIN IF NOT false THEN RAISE EXCEPTION 'no del'; END IF; RETURN OLD; END",
            "BEGIN IF 1 = 1 THEN RAISE EXCEPTION 'no del'; END IF; RETURN OLD; END",
            "BEGIN IF false THEN RETURN OLD; ELSE RAISE EXCEPTION 'no del'; END IF; END",
            "BEGIN IF false THEN RETURN OLD; ELSIF true THEN RAISE EXCEPTION 'no del'; END IF; RETURN OLD; END",
            "BEGIN CASE WHEN true THEN RAISE EXCEPTION 'no del'; END CASE; RETURN OLD; END",
            "BEGIN CASE WHEN 1 = 1 THEN RETURN NULL; END CASE; END",
        ):
            with self.subTest(p1_1_fn=body):
                self.assertTrue(forbids_delete_unconditionally(body, is_before_row=True))

        # P1-1: 4 FP cases (conditional early RETURN OLD or EXIT before trailing RAISE)
        for body in (
            "BEGIN IF OLD.allow_del THEN RETURN OLD; END IF; RAISE EXCEPTION 'blocked'; END",
            "BEGIN IF OLD.allow_del THEN RAISE EXCEPTION 'a'; ELSE RETURN OLD; END IF; RAISE EXCEPTION 'b'; END",
            "BEGIN LOOP IF OLD.allow_del THEN EXIT; END IF; RAISE EXCEPTION 'blocked'; END LOOP; RETURN OLD; END",
            "BEGIN CASE WHEN OLD.allow_del THEN RETURN OLD; END CASE; RAISE EXCEPTION 'blocked'; END",
        ):
            with self.subTest(p1_1_fp=body):
                self.assertFalse(forbids_delete_unconditionally(body, is_before_row=True))

        # P1-2: 4 FN cases (PG18 deparsed ::<type>/CAST casts & IS [NOT] NULL tautologies)
        for trigdef in (
            "CREATE TRIGGER t BEFORE DELETE ON spine.kept FOR EACH ROW WHEN (('a'::text = 'a'::text)) EXECUTE FUNCTION spine.f()",
            "CREATE TRIGGER t BEFORE DELETE ON spine.kept FOR EACH ROW WHEN ((1::int4 = 1::bigint)) EXECUTE FUNCTION spine.f()",
            "CREATE TRIGGER t BEFORE DELETE ON spine.kept FOR EACH ROW WHEN ((CAST('x' AS character varying) = 'x'::pg_catalog.text)) EXECUTE FUNCTION spine.f()",
            "CREATE TRIGGER t BEFORE DELETE ON spine.kept FOR EACH ROW WHEN ((NULL IS NULL)) EXECUTE FUNCTION spine.f()",
            "CREATE TRIGGER t BEFORE DELETE ON spine.kept FOR EACH ROW WHEN (('a'::text IS NOT NULL)) EXECUTE FUNCTION spine.f()",
        ):
            with self.subTest(p1_2_fn=trigdef):
                self.assertTrue(trigger_when_is_unconditional(trigdef))

        # P1-2: 2 FP cases (trigger or table named `execute` with conditional WHEN)
        for trigdef in (
            "CREATE TRIGGER execute BEFORE DELETE ON spine.kept FOR EACH ROW WHEN ((old.locked = true)) EXECUTE FUNCTION spine.f()",
            "CREATE TRIGGER t BEFORE DELETE ON spine.execute FOR EACH ROW WHEN ((old.id IS NOT NULL)) EXECUTE FUNCTION spine.f()",
        ):
            with self.subTest(p1_2_fp=trigdef):
                self.assertFalse(trigger_when_is_unconditional(trigdef))

        # P1-3: SET ROLE, SET SESSION AUTHORIZATION, RESET ROLE, RESET SESSION AUTHORIZATION, DISCARD ALL
        p1_3_cases = [
            ("set_role", "SET ROLE other_role;"),
            ("set_local_role", "SET LOCAL ROLE other_role;"),
            ("set_session_auth", "SET SESSION AUTHORIZATION 'postgres';"),
            ("reset_role", "RESET ROLE;"),
            ("reset_session_auth", "RESET SESSION AUTHORIZATION;"),
            ("discard_all", "DISCARD ALL;"),
            ("do_set_role", "DO $$ BEGIN SET ROLE other_role; END $$;"),
            ("do_set_session_auth", "DO $$ BEGIN SET SESSION AUTHORIZATION 'postgres'; END $$;"),
            ("do_reset_role", "DO $$ BEGIN RESET ROLE; END $$;"),
            ("do_reset_session_auth", "DO $$ BEGIN RESET SESSION AUTHORIZATION; END $$;"),
            ("do_discard_all", "DO $$ BEGIN DISCARD ALL; END $$;"),
        ]
        for label, sql in p1_3_cases:
            with self.subTest(p1_3=label):
                with self.assertRaises(ValueError, msg=f"P1-3 vector {label} was not refused"):
                    derive_tables_from_sql([("9999_p1_3_role.sql", sql)])


if __name__ == "__main__":
    unittest.main()
