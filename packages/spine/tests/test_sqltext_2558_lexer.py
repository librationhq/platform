"""Issue #2558 (P0): PostgreSQL `scan.l` lexer-parity tests for `sqltext.strip_comments`.

Every test drives `packages.spine.tests.sqltext.strip_comments` (and the
migration-gate regexes in `packages.spine.tests.test_migrations`) with crafted
SQL payloads that PostgreSQL executes while a naive comment stripper either
blinds itself to real DDL or glues adjacent tokens together.
"""
from __future__ import annotations

import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests import sqltext  # noqa: E402
from packages.spine.tests import test_migrations as tm  # noqa: E402
from packages.spine.tests.sqltext import strip_comments  # noqa: E402

_DROP_NN = "ALTER TABLE spine.reports ALTER COLUMN provenance DROP NOT NULL;"
_CREATE_TBL = "CREATE TABLE spine.zz_shadow (id int);"
_ENABLE_ALWAYS = "ALTER TABLE spine.events ENABLE ALWAYS TRIGGER zz_guard;"
_ENABLE_RLS = "ALTER TABLE spine.reports ENABLE ROW LEVEL SECURITY;"


class TestSqltext2558EscapeStrings(unittest.TestCase):
    """C-style escape strings (`E'...'` / `e'...'`) per PostgreSQL `scan.l`."""

    def test_escape_string_backslash_quote_does_not_blind_line_comment(self):
        for prefix in ("E", "e"):
            with self.subTest(prefix=prefix):
                sql = f"SELECT {prefix}'\\'--'; {_DROP_NN}"
                stripped = strip_comments(sql)
                self.assertIn("DROP NOT NULL", stripped)

    def test_escape_string_backslash_quote_does_not_open_block_comment(self):
        for prefix in ("E", "e"):
            with self.subTest(prefix=prefix):
                sql = f"SELECT {prefix}'\\'/*'; {_DROP_NN}\n-- */"
                stripped = strip_comments(sql)
                self.assertIn("DROP NOT NULL", stripped)
                self.assertNotIn("*/", stripped)

    def test_escape_string_escaped_backslash_closes_string_normally(self):
        sql = f"SELECT E'\\\\' -- DROP TABLE decoy\n{_DROP_NN}"
        stripped = strip_comments(sql)
        self.assertNotIn("DROP TABLE decoy", stripped)
        self.assertIn("DROP NOT NULL", stripped)

    def test_escape_string_doubled_single_quote_stays_inside_string(self):
        for literal in ("E'''--'", "E'\\\\''--'", "E'\\\\\\'--'"):
            with self.subTest(literal=literal):
                sql = f"SELECT {literal}; {_DROP_NN}"
                stripped = strip_comments(sql)
                self.assertIn("DROP NOT NULL", stripped)

    def test_escape_string_prefix_requires_identifier_boundary(self):
        # Preceded by identifier-continuation chars: NOT an escape string, so
        # the single backslash is a literal char and the second `'` closes it,
        # leaving `--` as a real SQL line comment.
        for bad_prefix in ("xE", "col_e", "a$E", "\u00e4E", "0E"):
            with self.subTest(bad_prefix=bad_prefix):
                sql = f"SELECT {bad_prefix}'\\'-- DROP TABLE decoy\nSELECT 1;"
                stripped = strip_comments(sql)
                self.assertNotIn("DROP TABLE decoy", stripped)
                self.assertIn("SELECT 1;", stripped)

        # Preceded by start-of-input, punctuation, operator, block comment, or
        # closed dollar-quote: IS an escape string, so `\'` stays inside and
        # DDL survives.
        for leading in ("", "SELECT ", "(", ",", "=", "+", "/*c*/", "$$x$$"):
            with self.subTest(leading=leading):
                sql = f"{leading}E'\\'--'; {_DROP_NN}"
                stripped = strip_comments(sql)
                self.assertIn("DROP NOT NULL", stripped)

    def test_escape_string_newline_continuation_stays_in_escape_mode(self):
        # PostgreSQL `scan.l` `<xe>{quotecontinue}` keeps escape-string mode
        # across newline-containing whitespace and line comments.
        for sep in ("\n", "\r", " -- DROP TABLE decoy\n", "\n\t  "):
            with self.subTest(sep=sep):
                sql = f"SELECT E'a'{sep}'\\'--'; {_DROP_NN}"
                stripped = strip_comments(sql)
                self.assertNotIn("DROP TABLE decoy", stripped)
                self.assertIn("DROP NOT NULL", stripped)

        # Three-segment continuation stays in escape mode through the third segment.
        sql_three = f"SELECT E'a'\n'b'\n'\\'--'; {_DROP_NN}"
        self.assertIn("DROP NOT NULL", strip_comments(sql_three))

        # Without a newline, a following `'...'` is NOT a PG continuation.
        sql_same_line = "SELECT E'a' '\\'-- DROP TABLE decoy\nSELECT 1;"
        stripped_same = strip_comments(sql_same_line)
        self.assertNotIn("DROP TABLE decoy", stripped_same)
        self.assertIn("SELECT 1;", stripped_same)


class TestSqltext2558DollarQuotes(unittest.TestCase):
    """Dollar-quote tags (`dolq_start` / `dolq_cont`) per PostgreSQL `scan.l`."""

    def test_non_ascii_dollar_tags_keep_comments_inside_literal(self):
        for tag in ("$\u00e4$", "$\u03bb_1$", "$\U0001f389$"):
            with self.subTest(tag=tag):
                sql_line = f"SELECT {tag}--{tag}; {_DROP_NN}"
                self.assertIn("DROP NOT NULL", strip_comments(sql_line))
                sql_block = f"SELECT {tag}/*{tag}; {_DROP_NN}\n-- */"
                stripped_block = strip_comments(sql_block)
                self.assertIn("DROP NOT NULL", stripped_block)
                self.assertNotIn("*/", stripped_block)

    def test_digit_leading_dollar_tag_is_rejected(self):
        self.assertIsNone(sqltext._DOLLAR.match("$1$"))
        self.assertIsNone(sqltext._DOLLAR.match("$0tag$"))
        self.assertIsNotNone(sqltext._DOLLAR.match("$$"))
        self.assertIsNotNone(sqltext._DOLLAR.match("$tag_1$"))
        self.assertIsNotNone(sqltext._DOLLAR.match("$\u00e4$"))

        # `$1` is a positional parameter, NOT a dollar-quote opener:
        sql_param_comment = f"SELECT $1$-- DROP TABLE decoy\n{_DROP_NN}"
        stripped = strip_comments(sql_param_comment)
        self.assertNotIn("DROP TABLE decoy", stripped)
        self.assertIn("DROP NOT NULL", stripped)

        # `$1` immediately followed by `$$--$$`: `$$` still opens a valid dollar quote.
        sql_param_then_dolq = f"SELECT $1$$--$$; {_DROP_NN}"
        self.assertIn("DROP NOT NULL", strip_comments(sql_param_then_dolq))

    def test_identifier_containing_dollar_signs_is_not_a_dollar_quote(self):
        # In PostgreSQL `scan.l`, `$` is `ident_cont`, so `a$$` and `col1$t$`
        # are unquoted identifiers, never dollar-quote delimiters.
        sql = (
            "SELECT a$$ AS x;\n"
            "SELECT $$ /* $$;\n"
            f"{_DROP_NN}\n"
            "-- */\n"
        )
        stripped = strip_comments(sql)
        self.assertIn("DROP NOT NULL", stripped)
        self.assertNotIn("*/", stripped)

        sql_named = (
            "SELECT col1$t$ AS x;\n"
            "SELECT $t$ /* $t$;\n"
            f"{_DROP_NN}\n"
            "-- */\n"
        )
        stripped_named = strip_comments(sql_named)
        self.assertIn("DROP NOT NULL", stripped_named)
        self.assertNotIn("*/", stripped_named)


class TestSqltext2558CommentsAndQuotes(unittest.TestCase):
    """Bare CR line comments, nested block comments, quotes, and fail-safe edges."""

    def test_bare_cr_terminates_line_comment(self):
        sql = f"-- harmless note\r{_DROP_NN}\n"
        stripped = strip_comments(sql)
        self.assertNotIn("harmless note", stripped)
        self.assertIn("DROP NOT NULL", stripped)

        # Bare CR preserves whitespace separation between adjacent tokens.
        glued = "DROP--note\rTABLE spine.reports;"
        self.assertRegex(strip_comments(glued), r"DROP\s+TABLE")

        # CRLF also strips cleanly and preserves DDL.
        crlf = f"-- DROP TABLE decoy\r\n{_DROP_NN}\r\n"
        stripped_crlf = strip_comments(crlf)
        self.assertNotIn("DROP TABLE decoy", stripped_crlf)
        self.assertIn("DROP NOT NULL", stripped_crlf)

    def test_nested_block_comments_and_separator_space(self):
        # Block comment between two keywords must not glue them together.
        self.assertEqual("SELECT 1", strip_comments("SELECT/*c*/1"))
        self.assertRegex(strip_comments("DROP/*c*/TABLE spine.reports;"), r"DROP\s+TABLE")

        # Nested block comments stay closed only when depth reaches zero.
        nested = f"/* outer /* inner */ DROP TABLE decoy */{_DROP_NN}"
        stripped = strip_comments(nested)
        self.assertNotIn("DROP TABLE decoy", stripped)
        self.assertIn("DROP NOT NULL", stripped)

        # Adjacent nested delimiters `/*/**/*/`.
        adj = f"/*/**/*/{_DROP_NN}"
        self.assertIn("DROP NOT NULL", strip_comments(adj))

    def test_double_quoted_identifiers_shield_comment_markers(self):
        for ident in ('"audit--note"', '"audit/*note"', '"audit""--""note"'):
            with self.subTest(ident=ident):
                sql = f"CREATE INDEX {ident} ON spine.t(x); {_DROP_NN}\n-- */"
                stripped = strip_comments(sql)
                self.assertIn("DROP NOT NULL", stripped)
                self.assertNotIn("*/", stripped)

    def test_prefixed_standard_literals_and_uescape(self):
        # `U&'...'`, `U&"..."`, `B'...'`, `X'...'`, `N'...'` use standard quote
        # doubling (never backslash-quote escaping), so `UESCAPE '\'` closes.
        sql = (
            "SELECT U&'d\\0061t--x' UESCAPE '\\', U&\"col--name\", "
            f"B'01', X'FF', N'hi--there'; {_DROP_NN}"
        )
        stripped = strip_comments(sql)
        self.assertIn("DROP NOT NULL", stripped)

    def test_unterminated_constructs_terminate_cleanly(self):
        samples = [
            "SELECT 'unterminated",
            'SELECT "unterminated',
            "SELECT E'unterminated\\",
            "SELECT E'unterminated\\\\",
            "SELECT E'''",
            "SELECT $$unterminated",
            "SELECT $\u00e4$unterminated",
            "SELECT /* unterminated",
            "SELECT /* outer /* inner */ still open",
            "SELECT 1 -- unterminated",
            "SELECT /*/*/",
        ]
        for sample in samples:
            with self.subTest(sample=sample):
                result = strip_comments(sample)
                self.assertIsInstance(result, str)


class TestSqltext2558GateIntegration(unittest.TestCase):
    """End-to-end migration-gate integration using `test_migrations`'s own regexes."""

    _BYPASS_WRAPPERS = (
        ("escape_line_upper", lambda ddl: f"SELECT E'\\'--'; {ddl}"),
        ("escape_line_lower", lambda ddl: f"SELECT e'\\'--'; {ddl}"),
        ("escape_block_upper", lambda ddl: f"SELECT E'\\'/*'; {ddl}\n-- */"),
        ("escape_multiline_cont", lambda ddl: f"SELECT E'a'\n'\\'--'; {ddl}"),
        ("non_ascii_dollar_line", lambda ddl: f"SELECT $\u00e4$--$\u00e4$; {ddl}"),
        ("non_ascii_dollar_block", lambda ddl: f"SELECT $\u00e4$/*$\u00e4$; {ddl}\n-- */"),
        ("ident_dollar_desync", lambda ddl: f"SELECT a$$ AS x;\nSELECT $$ /* $$;\n{ddl}\n-- */"),
        ("bare_cr_line_comment", lambda ddl: f"-- harmless header\r{ddl}\n"),
    )

    def test_l6_weakening_catches_all_2558_bypasses(self):
        for name, wrap in self._BYPASS_WRAPPERS:
            with self.subTest(bypass=name):
                cleaned = strip_comments(wrap(_DROP_NN))
                found = [" ".join(m.split()).upper()
                         for m in tm._WEAKENING.findall(cleaned)]
                self.assertIn("DROP NOT NULL", found)

        glued = strip_comments("DROP/*c*/TABLE spine.reports;")
        found_glued = [" ".join(m.split()).upper()
                       for m in tm._WEAKENING.findall(glued)]
        self.assertIn("DROP TABLE", found_glued)

    def test_f3_any_create_catches_all_2558_bypasses(self):
        for name, wrap in self._BYPASS_WRAPPERS:
            with self.subTest(bypass=name):
                cleaned = strip_comments(wrap(_CREATE_TBL))
                self.assertEqual(1, len(tm._ANY_CREATE.findall(cleaned)))

        glued = strip_comments("CREATE/*c*/TABLE spine.zz_shadow (id int);")
        self.assertEqual(1, len(tm._ANY_CREATE.findall(glued)))

    def test_rls_and_always_anchors_catch_all_2558_bypasses(self):
        for name, wrap in self._BYPASS_WRAPPERS:
            with self.subTest(bypass=name):
                cleaned_always = strip_comments(wrap(_ENABLE_ALWAYS))
                self.assertEqual(1, len(tm._ALWAYS.findall(cleaned_always)))
                cleaned_rls = strip_comments(wrap(_ENABLE_RLS))
                self.assertEqual(1, len(tm._ENABLE_RLS.findall(cleaned_rls)))

        glued_always = strip_comments(
            "ALTER TABLE spine.events ENABLE/*c*/ALWAYS/*c*/TRIGGER zz_guard;")
        self.assertEqual(1, len(tm._ALWAYS.findall(glued_always)))
        glued_rls = strip_comments(
            "ALTER TABLE spine.reports ENABLE/*c*/ROW/*c*/LEVEL/*c*/SECURITY;")
        self.assertEqual(1, len(tm._ENABLE_RLS.findall(glued_rls)))

    def test_real_comments_are_still_stripped_from_all_gates(self):
        commented = (
            f"-- {_DROP_NN}\n"
            f"/* {_CREATE_TBL} /* {_ENABLE_ALWAYS} */ {_ENABLE_RLS} */\n"
            f"-- {_DROP_NN}\r"
            "SELECT 1;\n"
        )
        cleaned = strip_comments(commented)
        self.assertEqual([], tm._WEAKENING.findall(cleaned))
        self.assertEqual([], tm._ANY_CREATE.findall(cleaned))
        self.assertEqual([], tm._ALWAYS.findall(cleaned))
        self.assertEqual([], tm._ENABLE_RLS.findall(cleaned))


class TestSqltext2558LinearTime(unittest.TestCase):
    """Sanity probes ensuring O(N) single-pass scanning on large inputs."""

    def test_large_adversarial_inputs_scan_cleanly(self):
        n = 200_000
        # Unclosed dollar-tag candidate followed by long identifier run.
        unclosed_dollar = "$" + ("a" * n)
        self.assertEqual(unclosed_dollar, strip_comments(unclosed_dollar))

        # Repeated escape strings, nested block comments, bare-CR comments,
        # and non-ASCII dollar quotes.
        escape_bulk = "SELECT E'\\'--';\n" * 10_000
        self.assertEqual(escape_bulk, strip_comments(escape_bulk))

        nested_bulk = "/*a/*b*/c*/" * 10_000 + "SELECT 1;"
        self.assertTrue(strip_comments(nested_bulk).endswith("SELECT 1;"))

        cr_bulk = "-- note\r" * 20_000 + _DROP_NN
        self.assertIn("DROP NOT NULL", strip_comments(cr_bulk))

        non_ascii_bulk = "SELECT $\u00e4$--$\u00e4$;" * 10_000 + _DROP_NN
        self.assertIn("DROP NOT NULL", strip_comments(non_ascii_bulk))


if __name__ == "__main__":
    unittest.main()
