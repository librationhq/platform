"""Machine-readable field-purpose manifest guard — Layer A (zero-DB).

Promise kept (3_Engineering.md §7):
    "We know only what helping requires | one line for the reviewer,
     triggered by a new collected field"

This module imports NO database helpers (`db_util`, `psycopg`), so
`road/suite.py`'s `no_database()` includes it automatically in `road/check-fast`.
Layer B (`packages/spine/tests/test_field_purpose_manifest_live.py`) verifies
the same manifest against live PostgreSQL `pg_catalog` over all non-system
schemas and persisted relation kinds (`r`, `p`, `f`, `m`).
"""
import copy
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

MIN_PURPOSE_LEN = 12

# Invisible filler code points outside Cc/Cf that visually render as blank space.
_INVISIBLE_FILLERS = frozenset({
    "\u115f",  # Hangul Choseong Filler
    "\u1160",  # Hangul Jungseong Filler
    "\u2800",  # Braille Pattern Blank
    "\u3164",  # Hangul Filler
    "\uffa0",  # Halfwidth Hangul Filler
})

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


def is_system_schema(schema: str) -> bool:
    """True for PostgreSQL built-in catalog, toast, and temp schemas."""
    return (
        schema in _SYSTEM_SCHEMAS
        or schema.startswith("pg_toast")
        or schema.startswith("pg_temp")
    )


def tokenize_sql(sql: str, *, strict: bool = True) -> list[tuple[str, str]]:
    """Lex PostgreSQL SQL into typed tokens: WORD, QIDENT, STRING, NUM, SYM.

    Handles `--` line comments (terminated by `\\n` OR `\\r`), nested
    `/* ... */` block comments, `E'...'` escape literals, `'...'` literals,
    `B`/`X`/`N`/`U&` prefixed literals, `$tag$...$tag$` dollar-quoted
    literals, and `"..."` double-quoted identifiers.
    """
    tokens: list[tuple[str, str]] = []
    i = 0
    n = len(sql)
    while i < n:
        ch = sql[i]
        if ch.isspace():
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
                i = end + len(tag)
                continue
        # E'...' escape string literal
        if ch in ("E", "e") and i + 1 < n and sql[i + 1] == "'":
            i += 2
            buf: list[str] = []
            closed = False
            while i < n:
                if sql[i] == "\\" and i + 1 < n:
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
                raise ValueError("unterminated E'...' string literal")
            tokens.append(("STRING", "".join(buf)))
            continue
        # U&'...' Unicode escape literal
        if ch in ("U", "u") and i + 2 < n and sql[i + 1] == "&" and sql[i + 2] == "'":
            i += 3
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
                raise ValueError("unterminated U&'...' string literal")
            tokens.append(("STRING", "".join(buf)))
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
            tokens.append(("STRING", "".join(buf)))
            continue
        # Plain single-quoted string literal
        if ch == "'":
            i += 1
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
                raise ValueError("unterminated string literal")
            tokens.append(("STRING", "".join(buf)))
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
            continue
        # Unquoted identifier / keyword (PostgreSQL folds unquoted names to lower)
        if ch.isalpha() or ch == "_":
            j = i + 1
            while j < n and (sql[j].isalnum() or sql[j] in ("_", "$")):
                j += 1
            tokens.append(("WORD", sql[i:j].lower()))
            i = j
            continue
        # Numeric literal
        if ch.isdigit():
            j = i + 1
            while j < n and (sql[j].isalnum() or sql[j] == "."):
                j += 1
            tokens.append(("NUM", sql[i:j]))
            i = j
            continue
        # Punctuation / operator symbol
        tokens.append(("SYM", ch))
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


def _has_select_into(stmt: list[tuple[str, str]]) -> bool:
    """True if a top-level statement is `SELECT ... INTO` (or `WITH ... SELECT ... INTO`)."""
    if not stmt:
        return False
    i = 0
    # Skip leading WITH [RECURSIVE] cte AS (...) [, ...]
    if _is_word(stmt[0], "with"):
        i = 1
        if i < len(stmt) and _is_word(stmt[i], "recursive"):
            i += 1
        depth = 0
        while i < len(stmt):
            if stmt[i] == ("SYM", "("):
                depth += 1
            elif stmt[i] == ("SYM", ")"):
                depth -= 1
            elif depth == 0 and stmt[i][0] == "WORD" and stmt[i][1] in (
                "select", "insert", "update", "delete", "values", "merge",
            ):
                break
            i += 1
    if i >= len(stmt):
        return False
    # Handle parenthesized SELECT, e.g., (SELECT ...)
    while i < len(stmt) and stmt[i] == ("SYM", "("):
        i += 1
    if i >= len(stmt) or not _is_word(stmt[i], "select"):
        return False
    depth = 0
    for tok in stmt[i + 1:]:
        if tok == ("SYM", "("):
            depth += 1
        elif tok == ("SYM", ")"):
            depth = max(0, depth - 1)
        elif depth == 0 and _is_word(tok, "into"):
            return True
    return False


def _alter_actions_mutate_schema(action_tokens: list[tuple[str, str]]) -> str | None:
    """Inspect tokens after `ALTER TABLE <target>` for schema-mutating actions."""
    for act in _split_top_level_commas(action_tokens):
        if not act:
            continue
        if _is_word(act[0], "add") and not _is_add_constraint_action(act):
            return "ALTER TABLE ... ADD COLUMN"
        if _is_word(act[0], "drop") and not (len(act) > 1 and _is_word(act[1], "constraint")):
            return "ALTER TABLE ... DROP COLUMN"
        if _is_word(act[0], "rename") and not (len(act) > 1 and _is_word(act[1], "constraint")):
            return "ALTER TABLE ... RENAME"
        if _is_word(act[0], "set") and len(act) > 1 and _is_word(act[1], "schema"):
            return "ALTER TABLE ... SET SCHEMA"
    return None


def _find_ddl_in_do_tokens(
    tokens: list[tuple[str, str]],
    *,
    depth: int = 0,
) -> str | None:
    """Scan a `DO` block's token stream (and nested SQL strings) for table DDL.

    Admits non-DDL `DO` blocks (such as `0034`'s `ALTER TABLE ... ENABLE ALWAYS
    TRIGGER`, `0109`'s verification scan, and `0126`'s preflight checks), while
    refusing any `CREATE [UNLOGGED|FOREIGN] TABLE`, `CREATE MATERIALIZED VIEW`,
    `DROP TABLE/FOREIGN TABLE/MATERIALIZED VIEW/SCHEMA`, `SELECT ... INTO`, or
    `ALTER TABLE ... ADD|DROP|RENAME|SET SCHEMA`.
    """
    n = len(tokens)
    i = 0
    while i < n:
        tok = tokens[i]
        # CREATE [GLOBAL|LOCAL] [TEMP|TEMPORARY|UNLOGGED|FOREIGN] TABLE / MATERIALIZED VIEW
        if _is_word(tok, "create"):
            j = i + 1
            is_temp = False
            while j < n and tokens[j][0] == "WORD" and tokens[j][1] in (
                "global", "local", "temporary", "temp", "unlogged", "foreign",
            ):
                if tokens[j][1] in ("temporary", "temp"):
                    is_temp = True
                j += 1
            if j < n and _is_word(tokens[j], "table") and not is_temp:
                return "CREATE TABLE inside DO block"
            if j + 1 < n and _is_word(tokens[j], "materialized") and _is_word(tokens[j + 1], "view"):
                return "CREATE MATERIALIZED VIEW inside DO block"
        # DROP TABLE / FOREIGN TABLE / MATERIALIZED VIEW / SCHEMA
        elif _is_word(tok, "drop") and i + 1 < n:
            if _is_word(tokens[i + 1], "table"):
                return "DROP TABLE inside DO block"
            if _is_word(tokens[i + 1], "schema"):
                return "DROP SCHEMA inside DO block"
            if (
                i + 2 < n
                and _is_word(tokens[i + 1], "foreign")
                and _is_word(tokens[i + 2], "table")
            ):
                return "DROP FOREIGN TABLE inside DO block"
            if (
                i + 2 < n
                and _is_word(tokens[i + 1], "materialized")
                and _is_word(tokens[i + 2], "view")
            ):
                return "DROP MATERIALIZED VIEW inside DO block"
        # ALTER [FOREIGN] TABLE / MATERIALIZED VIEW
        elif _is_word(tok, "alter") and i + 1 < n:
            j = i + 1
            if _is_word(tokens[j], "foreign") and j + 1 < n and _is_word(tokens[j + 1], "table"):
                j += 2
            elif _is_word(tokens[j], "table"):
                j += 1
            elif _is_word(tokens[j], "materialized") and j + 1 < n and _is_word(tokens[j + 1], "view"):
                j += 2
            else:
                j = -1
            if j != -1:
                if j + 1 < n and _is_word(tokens[j], "if") and _is_word(tokens[j + 1], "exists"):
                    j += 2
                if j < n and _is_word(tokens[j], "only"):
                    j += 1
                # Skip target relation name (may include format specifiers like spine.%I)
                end_stmt = j
                while end_stmt < n and tokens[end_stmt] != ("SYM", ";"):
                    end_stmt += 1
                # Advance past schema.table or format placeholders until first action keyword
                k = j
                while k < end_stmt and not (
                    tokens[k][0] == "WORD"
                    and tokens[k][1] in (
                        "add", "drop", "rename", "set", "reset", "alter",
                        "enable", "disable", "force", "no", "owner",
                        "validate", "cluster", "replica", "attach", "detach",
                    )
                ):
                    k += 1
                hit = _alter_actions_mutate_schema(tokens[k:end_stmt])
                if hit is not None:
                    return f"{hit} inside DO block"
        # SELECT ... INTO inside DO block
        elif _is_word(tok, "select"):
            end_stmt = i + 1
            while end_stmt < n and tokens[end_stmt] != ("SYM", ";"):
                end_stmt += 1
            if _has_select_into(tokens[i:end_stmt]):
                return "SELECT ... INTO inside DO block"
        # Recursively inspect nested SQL strings (e.g. EXECUTE '...' / EXECUTE format('...'))
        elif tok[0] == "STRING" and depth < 3:
            inner_tokens = tokenize_sql(tok[1], strict=False)
            hit = _find_ddl_in_do_tokens(inner_tokens, depth=depth + 1)
            if hit is not None:
                return f"dynamic {hit}"
        i += 1
    return None


def derive_tables_from_sql(
    sources: list[tuple[str, str]],
) -> dict[tuple[str, str], list[str]]:
    """Replay table DDL across ordered `(name, sql)` sources.

    Tracks EVERY non-system schema (excluding only `pg_catalog`,
    `information_schema`, `pg_toast*`, `pg_temp*`; unqualified names default
    to `public`). Fails closed on unmodeled persisted relations or opaque DDL
    (`CREATE MATERIALIZED VIEW`, `CREATE FOREIGN TABLE`, `SELECT ... INTO`,
    top-level `SET search_path`/`SET SCHEMA`, and schema-mutating `DO` blocks).
    """
    tables: dict[tuple[str, str], list[str]] = {}
    for source_name, sql in sources:
        tokens = tokenize_sql(sql)
        for stmt in _split_statements(tokens):
            if not stmt:
                continue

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

            # Top-level DO [LANGUAGE ...] <body> -> fail closed if schema-mutating DDL
            if _is_word(stmt[0], "do"):
                for tok in stmt[1:]:
                    if tok[0] == "STRING":
                        hit = _find_ddl_in_do_tokens(tokenize_sql(tok[1], strict=False))
                        if hit is not None:
                            raise ValueError(
                                f"{source_name}: refused opaque DDL ({hit})"
                            )
                continue

            # CREATE ...
            if _is_word(stmt[0], "create"):
                i = 1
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
    """Validate that `purpose` is a concrete, visible, non-filler explanation."""
    if not isinstance(purpose, str):
        return [f"{fq}: purpose must be a string"]
    if any(
        unicodedata.category(ch) in ("Cc", "Cf") or ch in _INVISIBLE_FILLERS
        for ch in purpose
    ):
        return [
            f"{fq}: purpose contains forbidden control, format, or "
            "invisible filler characters"
        ]
    if not has_visible_character(purpose):
        return [f"{fq}: purpose has no visible character"]

    collapsed = " ".join(purpose.split())
    errs: list[str] = []
    if len(collapsed) < MIN_PURPOSE_LEN:
        errs.append(
            f"{fq}: purpose too short (< {MIN_PURPOSE_LEN} collapsed chars): "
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
        # P0-1: new schema, unqualified public table, SET SCHEMA, and DROP SCHEMA
        sql = """
        CREATE SCHEMA analytics_extra;
        CREATE TABLE analytics_extra.leaked (member_note text NOT NULL);
        CREATE TABLE bare_public_table (id uuid PRIMARY KEY);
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
                ("public", "bare_public_table"): ["id"],
            },
        )
        cols = {(s, t, c) for (s, t), clist in tables.items() for c in clist}
        manifest = self._synthetic_manifest({("public", "bare_public_table", "id")})
        errors = validate_manifest(manifest, cols)
        self.assertTrue(
            any("undocumented column analytics_extra.leaked.member_note" in e for e in errors),
            f"expected new-schema column error, got: {errors}",
        )
        self.assertTrue(
            any("undocumented column analytics_extra.moved_tbl.keep_col" in e for e in errors),
            f"expected SET SCHEMA column error, got: {errors}",
        )

    def test_fails_closed_on_materialized_view_foreign_table_and_select_into(self):
        # P0-2 + P1-2: persisted relation forms outside explicit CREATE TABLE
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
        # P1-2(a): CR-terminated `--` comment must not swallow the following ALTER TABLE
        cr_sql = (
            "CREATE TABLE spine.cr_tbl (id uuid PRIMARY KEY);\n"
            "-- harmless comment\rALTER TABLE spine.cr_tbl ADD COLUMN sneaked text;\n"
        )
        self.assertEqual(
            derive_tables_from_sql([("0001_cr.sql", cr_sql)]),
            {("spine", "cr_tbl"): ["id", "sneaked"]},
        )

        # P1-2(b): top-level SET search_path and SET SCHEMA fail closed
        for bad_set in (
            "SET search_path = spine, public;",
            "SET LOCAL search_path TO spine;",
            "SET SESSION SCHEMA 'spine';",
            "SET SCHEMA 'public';",
        ):
            with self.subTest(sql=bad_set):
                with self.assertRaises(ValueError):
                    derive_tables_from_sql([("9999_set.sql", bad_set)])

        # P1-2(c): schema-mutating DO blocks fail closed (direct and EXECUTE)
        for bad_do in (
            "DO $$ BEGIN CREATE TABLE public.hidden (id int); END $$;",
            "DO LANGUAGE plpgsql $$ BEGIN ALTER TABLE spine.reports ADD COLUMN sneaky text; END $$;",
            "DO $$ BEGIN EXECUTE 'ALTER TABLE spine.reports ADD COLUMN dyn_col text'; END $$;",
            "DO $$ BEGIN EXECUTE format('CREATE MATERIALIZED VIEW %I.mv AS SELECT 1', 'public'); END $$;",
            "DO $$ BEGIN DROP TABLE spine.reports; END $$;",
        ):
            with self.subTest(sql=bad_do):
                with self.assertRaises(ValueError):
                    derive_tables_from_sql([("9999_do.sql", bad_do)])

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

        # P1-2(d): ALTER TABLE ... * descendant marker
        star_sql = (
            "CREATE TABLE spine.star_tbl (id uuid PRIMARY KEY);\n"
            "ALTER TABLE spine.star_tbl * ADD COLUMN star_col text;\n"
        )
        self.assertEqual(
            derive_tables_from_sql([("0001_star.sql", star_sql)]),
            {("spine", "star_tbl"): ["id", "star_col"]},
        )

        # P1-2(e): unquoted column named `exclude` vs real `EXCLUDE USING` constraint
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

        # P1-3: empty table entry and empty schema entry must fail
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

    def test_catches_blank_invisible_short_filler_and_degenerate_purposes(self):
        base_cols = {("spine", "reports", "content_text")}
        bad_purposes = [
            "",
            "    \t\n  ",
            "\u200b" * 24,
            "\ufeff\u200d   ",
            "too short",
            "a" + "\u200b" * 20,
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
