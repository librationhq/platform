"""Machine-readable field-purpose manifest guard (3_Engineering.md §7).

Promise kept:
    "We know only what helping requires | one line for the reviewer,
     triggered by a new collected field"

Two layers enforce 100% bijection between the database schema (every base-table
column across `spine` and `intake_meta`) and `db/field_purposes.toml`:

- Layer A (`FieldPurposeManifestStatic` + `FieldPurposeManifestSelfTest`,
  zero-DB): tokenizes and parses all `db/migrations/*.sql` with a PostgreSQL
  SQL lexer (skipping `--` line comments, nested `/* ... */` block comments,
  and `'...'` / `E'...'` / `$tag$...$tag$` literals) and validates 100%
  bijection plus closed-enum metadata and visible non-trivial purposes.
- Layer B (`FieldPurposeLiveSchema`, live PostgreSQL): queries
  `information_schema.columns` joined with `information_schema.tables` after
  applying all migrations, asserting 100% bijection against both
  `db/field_purposes.toml` and the static parser, plus a rolled-back live
  `ALTER TABLE` mutation self-test.
"""
import copy
import pathlib
import sys
import tomllib
import unicodedata
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.reasons import has_visible_character  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[3]
MIGRATIONS_DIR = REPO / "db" / "migrations"
MANIFEST_PATH = REPO / "db" / "field_purposes.toml"

TARGET_SCHEMAS = frozenset({"spine", "intake_meta"})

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

_TRIVIAL_PURPOSES = frozenset({
    "data",
    "value",
    "field",
    "column",
    "todo",
    "tbd",
    "placeholder",
    "unknown",
    "misc",
    "none",
    "n/a",
})

_TABLE_CONSTRAINT_STARTERS = frozenset({
    "constraint",
    "check",
    "unique",
    "primary",
    "exclude",
    "foreign",
    "like",
})

_ADD_CONSTRAINT_STARTERS = frozenset({
    "constraint",
    "primary",
    "unique",
    "check",
    "foreign",
    "exclude",
})


def tokenize_sql(sql: str) -> list[tuple[str, str]]:
    """Lex PostgreSQL SQL into typed tokens: WORD, QIDENT, STRING, NUM, SYM.

    Handles `--` line comments, nested `/* ... */` block comments,
    `E'...'` escape literals, `'...'` literals, `B'/'X'/'N'/'U&'` prefixed
    literals, `$tag$...$tag$` dollar-quoted literals, and `"..."` quoted
    identifiers.
    """
    tokens: list[tuple[str, str]] = []
    i = 0
    n = len(sql)
    while i < n:
        ch = sql[i]
        if ch.isspace():
            i += 1
            continue
        # Line comment --
        if ch == "-" and i + 1 < n and sql[i + 1] == "-":
            i += 2
            while i < n and sql[i] != "\n":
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
            if depth != 0:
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
                    raise ValueError(f"unterminated dollar-quoted literal {tag}")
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
            if not closed:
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
            if not closed:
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
            if not closed:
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
            if not closed:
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
            if not closed:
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
        raise ValueError(f"expected table identifier at token {idx}: {stmt[idx:idx + 4]}")
    first = stmt[idx][1]
    idx += 1
    if idx + 1 < len(stmt) and stmt[idx] == ("SYM", ".") and _is_ident(stmt[idx + 1]):
        return first, stmt[idx + 1][1], idx + 2
    return "public", first, idx


def derive_tables_from_sql(
    sources: list[tuple[str, str]],
    target_schemas: frozenset[str] = TARGET_SCHEMAS,
) -> dict[tuple[str, str], list[str]]:
    """Replay table DDL across ordered `(name, sql)` sources.

    Returns `{(schema, table): [column, ...]}` for all surviving base tables in
    `target_schemas`.
    """
    tables: dict[tuple[str, str], list[str]] = {}
    for source_name, sql in sources:
        tokens = tokenize_sql(sql)
        for stmt in _split_statements(tokens):
            if not stmt:
                continue
            # CREATE [GLOBAL|LOCAL] [TEMP|TEMPORARY|UNLOGGED] TABLE ...
            if _is_word(stmt[0], "create"):
                i = 1
                is_temp = False
                while (
                    i < len(stmt)
                    and stmt[i][0] == "WORD"
                    and stmt[i][1] in ("global", "local", "temporary", "temp", "unlogged")
                ):
                    if stmt[i][1] in ("temporary", "temp"):
                        is_temp = True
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
                if schema not in target_schemas:
                    continue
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
                    if elem[0][0] == "WORD" and elem[0][1] in _TABLE_CONSTRAINT_STARTERS:
                        if elem[0][1] == "like":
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

            # ALTER TABLE [IF EXISTS] [ONLY] [schema.]table <actions>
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
                if schema not in target_schemas:
                    continue
                key = (schema, table)
                for act in _split_top_level_commas(stmt[i:]):
                    if not act:
                        continue
                    if _is_word(act[0], "add"):
                        k = 1
                        if (
                            k < len(act)
                            and act[k][0] == "WORD"
                            and act[k][1] in _ADD_CONSTRAINT_STARTERS
                        ):
                            continue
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
                        if new_schema in target_schemas:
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
                    if schema not in target_schemas:
                        continue
                    if (schema, table) in tables:
                        del tables[(schema, table)]
                    elif not if_exists:
                        raise ValueError(
                            f"{source_name}: DROP unknown table {schema}.{table}"
                        )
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


def _visible_length(text: str) -> int:
    """Count characters that remain after stripping invisible format/control
    chars and outer whitespace."""
    cleaned = "".join(
        ch for ch in text
        if unicodedata.category(ch) not in ("Cf", "Cc")
    ).strip()
    return len(cleaned)


def validate_manifest(
    manifest: dict,
    expected_columns: set[tuple[str, str, str]],
) -> list[str]:
    """Validate 100% bijection and entry schema; returns list of errors."""
    errors: list[str] = []
    if not isinstance(manifest, dict):
        return ["manifest root must be a TOML table"]

    manifest_columns: set[tuple[str, str, str]] = set()
    for schema, tables_map in sorted(manifest.items()):
        if schema not in TARGET_SCHEMAS:
            errors.append(
                f"unexpected top-level schema key {schema!r}; "
                f"expected subset of {sorted(TARGET_SCHEMAS)}"
            )
            continue
        if not isinstance(tables_map, dict):
            errors.append(f"schema {schema!r} must map to a table of tables")
            continue
        for table, cols_map in sorted(tables_map.items()):
            if not isinstance(cols_map, dict):
                errors.append(f"{schema}.{table} must map to a table of columns")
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

                purpose = entry.get("purpose")
                if not isinstance(purpose, str):
                    errors.append(f"{fq}: purpose must be a string")
                elif not has_visible_character(purpose):
                    errors.append(f"{fq}: purpose has no visible character")
                elif _visible_length(purpose) < MIN_PURPOSE_LEN:
                    errors.append(
                        f"{fq}: purpose too short (< {MIN_PURPOSE_LEN} visible chars): "
                        f"{purpose!r}"
                    )
                elif purpose.strip().lower() in _TRIVIAL_PURPOSES:
                    errors.append(f"{fq}: purpose is generic filler: {purpose!r}")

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
            "every base-table column must declare purpose, data_class, "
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
        self.assertEqual(set(manifest.keys()), TARGET_SCHEMAS)

    def test_manifest_matches_all_migration_columns_100_percent(self):
        derived = derive_columns_from_migrations(MIGRATIONS_DIR)
        # Non-vacuity guards on the real schema
        self.assertGreater(len(derived), 500)
        self.assertEqual({s for s, _t, _c in derived}, TARGET_SCHEMAS)
        # Historical drops and renames must be reflected accurately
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
    """Layer A kill-table (zero-DB): prove every failure mode is caught."""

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

    def test_catches_phantom_entry_in_manifest(self):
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

    def test_catches_blank_whitespace_invisible_or_short_purpose(self):
        base_cols = {("spine", "reports", "content_text")}
        bad_purposes = [
            "",
            "    \t\n  ",
            "\u200b" * 24,
            "\ufeff\u200d   ",
            "too short",
            "a" + "\u200b" * 20,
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
        if not MANIFEST_PATH.is_file():
            self.fail(f"{MANIFEST_PATH.name} does not exist yet")
        real_manifest = load_manifest(MANIFEST_PATH)
        real_cols = derive_columns_from_migrations(MIGRATIONS_DIR)
        mutated = copy.deepcopy(real_manifest)
        del mutated["spine"]["reports"]["content_text"]
        errors = validate_manifest(mutated, real_cols)
        self.assertTrue(
            any("undocumented column spine.reports.content_text" in e for e in errors),
            f"expected undocumented column error on real manifest copy, got: {errors}",
        )


class FieldPurposeLiveSchema(unittest.TestCase):
    """Layer B (live PostgreSQL): catalog bijection and rolled-back mutation."""

    @classmethod
    def setUpClass(cls):
        import psycopg

        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=False)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    @staticmethod
    def _live_catalog_columns(cur) -> set[tuple[str, str, str]]:
        cur.execute(
            """
            SELECT c.table_schema, c.table_name, c.column_name
            FROM information_schema.columns c
            JOIN information_schema.tables t
              ON t.table_schema = c.table_schema
             AND t.table_name = c.table_name
            WHERE t.table_type = 'BASE TABLE'
              AND c.table_schema IN ('spine', 'intake_meta')
            ORDER BY c.table_schema, c.table_name, c.ordinal_position
            """
        )
        return {(row[0], row[1], row[2]) for row in cur.fetchall()}

    def test_live_catalog_matches_manifest_and_static_parser_100_percent(self):
        with self.conn.cursor() as cur:
            live_cols = self._live_catalog_columns(cur)
        self.conn.rollback()

        static_cols = derive_columns_from_migrations(MIGRATIONS_DIR)
        self.assertEqual(
            static_cols,
            live_cols,
            "static migration parser diverged from live PostgreSQL catalog: "
            f"only_static={sorted(static_cols - live_cols)}, "
            f"only_live={sorted(live_cols - static_cols)}",
        )

        manifest = load_manifest(MANIFEST_PATH)
        errors = validate_manifest(manifest, live_cols)
        self.assertEqual(
            errors,
            [],
            "db/field_purposes.toml drifted from live PostgreSQL catalog:\n"
            + "\n".join(errors[:40]),
        )

    def test_live_catalog_mutation_catches_undocumented_column(self):
        manifest = load_manifest(MANIFEST_PATH)
        try:
            with self.conn.cursor() as cur:
                cur.execute(
                    "ALTER TABLE spine.reports "
                    "ADD COLUMN undocumented_probe text"
                )
                mutated_cols = self._live_catalog_columns(cur)
        finally:
            self.conn.rollback()

        errors = validate_manifest(manifest, mutated_cols)
        self.assertTrue(
            any("undocumented column spine.reports.undocumented_probe" in e for e in errors),
            f"expected live mutation check to catch undocumented_probe, got: {errors}",
        )


if __name__ == "__main__":
    unittest.main()
