"""Floor-2 [P0] W6-3 reporter-shield zero-DB tests for migration 0171 and
`packages/spine/triage/order.py` (issue #2252).

Classified `--no-database` by `road/suite.py` (zero `db_util` imports).
Live PostgreSQL 18 witnesses live in sibling `test_triage_2252_w6_3_pg.py`.
All fixtures use fictional data only (`@example.edu`, synthetic UUIDs).
"""
from __future__ import annotations

from contextlib import contextmanager
import pathlib
import re
import sys
import tomllib
from types import SimpleNamespace
import unicodedata
import unittest
import uuid

from psycopg.pq import TransactionStatus

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import appeal  # noqa: E402
from packages.spine.console import ledger  # noqa: E402
from packages.spine.tests.sqltext import strip_comments  # noqa: E402
from packages.spine.triage import order as order_mod  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[3]
MIG_0171 = REPO / "db" / "migrations" / "0171_triage_signals_w6_3_shield.sql"
LEDGER_0171 = (
    REPO / "db" / "migrations" / "0171_triage_signals_w6_3_shield.ledger.toml"
)

T1 = "00000000-0000-4000-8000-000000002252"
T2 = "00000000-0000-4000-8000-000000002253"
CARD_ID = "11111111-1111-4111-8111-111111112252"
OP_DEAN_ID = "22222222-2222-4222-8222-222222222252"


class _EvilStrSub(str):
    pass


class _EvilUuidSub(uuid.UUID):
    pass


class _StubCursor:
    def __init__(self, conn: _StubConn) -> None:
        self.connection = conn
        self._rows: list[tuple] = []

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql: str, params=None):
        conn = self.connection
        q = " ".join(sql.split())
        conn.executed.append((q, params))
        if q.startswith("SET TRANSACTION "):
            self._rows = []
            return self
        if q == "SELECT spine.current_tenant()":
            self._rows = [(conn.session_tenant,)]
            return self
        if "FROM spine.card_triage_signals" in q:
            self._rows = list(conn.order_rows)
            return self
        raise AssertionError(f"Unexpected SQL in _StubCursor: {q}")

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class _StubConn:
    def __init__(
        self,
        *,
        session_tenant: str | None = T1,
        autocommit: bool = False,
        tx_status: TransactionStatus = TransactionStatus.IDLE,
        order_rows: list[tuple] | None = None,
    ) -> None:
        self.session_tenant = session_tenant
        self.autocommit = autocommit
        self.closed = False
        self.broken = False
        self.info = SimpleNamespace(transaction_status=tx_status)
        self.order_rows = list(order_rows or [])
        self.executed: list[tuple[str, object]] = []

    def cursor(self):
        return _StubCursor(self)

    @contextmanager
    def transaction(self):
        prev = self.info.transaction_status
        self.info.transaction_status = TransactionStatus.INTRANS
        try:
            yield
        finally:
            self.info.transaction_status = prev


class Migration0171ContractTest(unittest.TestCase):
    """Static contract and Invariant 3 checks on migration 0171 + ledger."""

    def test_0171_sql_and_ledger_exist_and_satisfy_w6_3_contract(self):
        self.assertTrue(MIG_0171.is_file(), f"Missing migration {MIG_0171}")
        self.assertTrue(LEDGER_0171.is_file(), f"Missing ledger {LEDGER_0171}")

        raw_sql = MIG_0171.read_text(encoding="utf-8")
        sql = strip_comments(raw_sql)

        # Ledger matches exact L6 weakening shapes.
        ledger_data = tomllib.loads(LEDGER_0171.read_text(encoding="utf-8"))
        self.assertEqual(
            ledger_data.get("weakenings"),
            [
                "CREATE OR REPLACE FUNCTION",
                "CREATE OR REPLACE VIEW",
                "CREATE OR REPLACE VIEW",
            ],
        )
        self.assertEqual(ledger_data.get("always_triggers"), 0)
        self.assertEqual(ledger_data.get("enable_rls"), 0)

        # Migration version recorded cleanly as 0171.
        self.assertIn("VALUES ('0171',", sql)

        # Function posture: pure IMMUTABLE PARALLEL SAFE, SQL, pinned search_path,
        # zero SECURITY DEFINER, zero GRANTs, zero forbidden GUC mentions,
        # zero WITH RECURSIVE (non-recursive outer wrapper peel).
        self.assertIn("CREATE OR REPLACE FUNCTION spine.canonical_operator_ref", sql)
        self.assertIn("LANGUAGE sql IMMUTABLE PARALLEL SAFE", sql)
        self.assertIn("SET search_path = pg_catalog, pg_temp", sql)
        self.assertNotIn("SECURITY DEFINER", sql.upper())
        self.assertNotRegex(sql, re.compile(r"\bGRANT\s", re.IGNORECASE))
        self.assertNotRegex(
            raw_sql,
            re.compile(r"standard_conforming_strings", re.IGNORECASE),
        )
        self.assertNotIn("WITH RECURSIVE", sql.upper())

        # Exact Unicode 16.0 strip regex parity with appeal._SQL_STRIP_SEAT_RE
        # applied both pre-NFKC and post-NFKC, plus PG18 native casefold and
        # non-recursive outer brace/urn/uuid peel.
        self.assertIn(appeal._SQL_STRIP_SEAT_RE, sql)
        self.assertIn('pg_catalog.casefold(', sql)
        self.assertIn('pg_catalog."pg_unicode_fast"', sql)
        self.assertIn("^(?:[{}]|urn:uuid:|uuid:|urn:)+", sql)
        self.assertIn("[{}]+$", sql)

        # spine.card_triage_signals view contract: all 4 GUCs, tenant belt,
        # elevation re-check, fail-closed corrupted implicated_refs,
        # owner + security_invoker=false + security_barrier=true.
        for guc in (
            "app.reader_seat",
            "app.operator_ref",
            "app.reader_operator_id",
            "app.operator_id",
        ):
            self.assertIn(f"'{guc}'", sql)
        self.assertIn(
            "c.tenant_id OPERATOR(pg_catalog.=) spine.current_tenant()", sql
        )
        self.assertIn("imp.ref IS NULL", sql)
        self.assertIn("spine.canonical_operator_ref(imp.ref) IS NULL", sql)
        self.assertIn(
            "ALTER VIEW spine.card_triage_signals OWNER TO spine_console_owner;",
            sql,
        )
        self.assertIn(
            "ALTER VIEW spine.card_triage_signals SET (security_invoker = false);",
            sql,
        )
        self.assertIn(
            "ALTER VIEW spine.card_triage_signals SET (security_barrier = true);",
            sql,
        )

        # console.queue preserves WITH g AS MATERIALIZED, owner, security_invoker=false,
        # and all four assist_state words in its comment.
        self.assertIn("CREATE OR REPLACE VIEW console.queue AS", sql)
        self.assertIn("WITH g AS MATERIALIZED (", sql)
        self.assertIn(
            "ALTER VIEW console.queue OWNER TO spine_console_owner;", sql
        )
        self.assertIn(
            "ALTER VIEW console.queue SET (security_invoker = false);", sql
        )
        for state in ("understood", "declined", "raw_degraded", "not_run"):
            self.assertIn(state, sql)


class TenancyGuardOperatorRecognitionTest(unittest.TestCase):
    """Zero-DB checks on `test_tenancy_guard` OPERATOR(pg_catalog.=) widening."""

    def test_tenancy_guard_recognizes_qualified_equals_without_weakening(self):
        tg_src = (
            REPO / "packages" / "spine" / "tests" / "test_tenancy_guard.py"
        ).read_text(encoding="utf-8")
        self.assertIn(
            '_EQ = r"(?:=|OPERATOR\\s*\\(\\s*pg_catalog\\.=\\s*\\))"',
            tg_src,
        )
        eq = r"(?:=|OPERATOR\s*\(\s*pg_catalog\.=\s*\))"
        tenant_filter = re.compile(rf"tenant_id\s*{eq}\s*%(?:s|\([^)]*\)s)")
        scoping = re.compile(
            rf"(?<!SET )tenant_id\s*{eq}\s*%(?:s|\([^)]*\)s)"
            rf"|tenant_id\s*{eq}\s*spine\.current_tenant\(\)"
            rf"|\w+\.tenant_id\s*{eq}\s*\w+\.tenant_id",
            re.IGNORECASE,
        )
        # Positive: qualified operators accepted across all three scoping shapes.
        self.assertTrue(
            tenant_filter.search("WHERE g.tenant_id OPERATOR(pg_catalog.=) %s")
        )
        self.assertTrue(
            scoping.search("WHERE g.tenant_id OPERATOR(pg_catalog.=) %s")
        )
        self.assertTrue(
            scoping.search(
                "WHERE c.tenant_id OPERATOR(pg_catalog.=) spine.current_tenant()"
            )
        )
        self.assertTrue(
            scoping.search(
                "ON c.tenant_id OPERATOR(pg_catalog.=) g.tenant_id"
            )
        )
        # Negative: UPDATE SET assignment counterexample still rejected.
        self.assertIsNone(
            scoping.search(
                "UPDATE spine.cards SET tenant_id OPERATOR(pg_catalog.=) %s "
                "WHERE card_id = %s"
            )
        )


class CanonicalOperatorRefParityTest(unittest.TestCase):
    """Zero-DB Unicode 16.0 canonicalization parity between order.py,
    console/ledger.py, and appeal._SQL_STRIP_SEAT_RE."""

    def test_canonical_operator_ref_exists_and_matches_all_170_cf_and_29_isspace(self):
        fn = order_mod.canonical_operator_ref
        self.assertIsNone(fn(None))
        self.assertIsNone(fn(""))
        self.assertIsNone(fn("   \t\r\n  "))

        cf_chars = [
            chr(cp)
            for cp in range(0x110000)
            if unicodedata.category(chr(cp)) == "Cf"
        ]
        self.assertEqual(len(cf_chars), 170)
        for ch in cf_chars:
            self.assertEqual(fn(f"{ch}Dean{ch}-Rivera{ch}"), "dean-rivera")
            self.assertEqual(
                fn(f"{ch}{OP_DEAN_ID.upper()}{ch}"), OP_DEAN_ID
            )
            self.assertIsNone(fn(ch * 3))

        ws_chars = [chr(cp) for cp in range(0x110000) if chr(cp).isspace()]
        self.assertEqual(len(ws_chars), 29)
        for ch in ws_chars:
            self.assertEqual(fn(f"{ch}Dean-Rivera{ch}"), "dean-rivera")
            self.assertIsNone(fn(ch * 2))

    def test_canonical_operator_ref_strips_extra_fillers_and_post_nfkc_spaces(self):
        fn = order_mod.canonical_operator_ref
        for extra in (
            "\u2800",     # Braille Pattern Blank
            "\u3164",     # Hangul Filler
            "\uFFA0",     # Halfwidth Hangul Filler
            "\u034F",     # Combining Grapheme Joiner
            "\uFE0F",     # Variation Selector-16
            "\x1b",       # ESC
            "\x7f",       # DEL
            "\U00013441", # Egyptian Hieroglyph Blank
            "\U000E0100", # Variation Selector Supplement
        ):
            with self.subTest(cp=hex(ord(extra))):
                self.assertEqual(fn(f"dean{extra}-rivera"), "dean-rivera")
                self.assertIsNone(fn(extra * 2))

        # NFKC + casefold + post-NFKC space stripping (U+00A8 -> space + U+0308).
        self.assertEqual(fn("Ｄｅａｎ－Ｒｉｖｅｒａ"), "dean-rivera")
        self.assertEqual(fn("ﬁre-desk"), "fire-desk")
        self.assertEqual(fn("STRASSE-SEAT"), fn("straße-seat"))
        self.assertEqual(fn("a\u00a8b"), "a\u0308b")

    def test_canonical_operator_ref_deep_asymmetric_wrappers_and_interior_braces(self):
        fn = order_mod.canonical_operator_ref
        compact = OP_DEAN_ID.replace("-", "").upper()
        for variant in (
            OP_DEAN_ID.upper(),
            compact,
            f"{{{OP_DEAN_ID}}}",
            f"urn:uuid:{OP_DEAN_ID.upper()}",
            f"uuid:{compact}",
            f"urn:{OP_DEAN_ID}",
            "{" * 25 + f"urn:uuid:uuid:urn:{{{OP_DEAN_ID.upper()}" + "}" * 3,
            "{" * 20 + compact,  # asymmetric leading braces, depth > 16
            uuid.UUID(OP_DEAN_ID),
        ):
            with self.subTest(variant=repr(variant)):
                self.assertEqual(fn(variant), OP_DEAN_ID)

        # Non-UUID handles keep their braces / urn: prefixes intact.
        self.assertEqual(fn("{dean-rivera}"), "{dean-rivera}")
        self.assertEqual(fn("urn:ops-desk"), "urn:ops-desk")
        # Interior braces must never collapse into a UUID match.
        interior = OP_DEAN_ID[:8] + "{}" + OP_DEAN_ID[8:]
        self.assertEqual(fn(interior), interior)
        self.assertNotEqual(fn(interior), OP_DEAN_ID)

    def test_sql_strip_seat_re_matches_python_stripped_non_cn_set_exactly(self):
        raw_re = appeal._SQL_STRIP_SEAT_RE[2:-1]
        decoded = re.sub(
            r"\\U([0-9A-Fa-f]{8})|\\u([0-9A-Fa-f]{4})",
            lambda m: chr(int(m.group(1) or m.group(2), 16)),
            raw_re,
        )
        pat = re.compile(decoded)
        mismatches = []
        for cp in range(1, 0x110000):
            if 0xD800 <= cp <= 0xDFFF:
                continue
            ch = chr(cp)
            if unicodedata.category(ch) == "Cn":
                continue
            if ledger._is_stripped_seat_char(ch) != bool(pat.fullmatch(ch)):
                mismatches.append(hex(cp))
        self.assertEqual(mismatches, [])


class TriageOrderW63UnitTest(unittest.TestCase):
    """Zero-DB unit tests for hardened `triage_order()` SQL and kwargs."""

    def test_order_sql_has_w6_3_alias_expansion_and_zero_unqualified_equals(self):
        sql = strip_comments(order_mod._ORDER_SQL)
        # Every equality operator in _ORDER_SQL must be schema-qualified.
        bare_eq = re.findall(r"(?<!pg_catalog\.)(?<![<>!:~])=(?!=)", sql)
        self.assertEqual(
            bare_eq,
            [],
            f"Unqualified '=' found in _ORDER_SQL (vulnerable to pg_temp.=): {sql}",
        )
        for guc in (
            "app.reader_seat",
            "app.operator_ref",
            "app.reader_operator_id",
            "app.operator_id",
        ):
            self.assertIn(f"'{guc}'", sql)
        self.assertIn("FROM spine.operators", sql)
        self.assertIn("FROM spine.card_triage_signals", sql)
        self.assertIn("spine.canonical_operator_ref", sql)
        self.assertIn("imp.ref IS NULL", sql)
        self.assertIn("spine.canonical_operator_ref(imp.ref) IS NULL", sql)
        self.assertRegex(sql, r"(?s)ORDER BY .*created_at,\s*card_id")

    def test_triage_order_accepts_explicit_identity_kwargs_and_validates_types(self):
        conn = _StubConn(
            session_tenant=T1,
            autocommit=False,
            order_rows=[(CARD_ID, 2, True, False)],
        )
        rows = order_mod.triage_order(
            conn,
            tenant_id=T1.upper(),
            limit=15,
            reader_seat="  Dean\u200b-Rivera ",
            operator_ref="ops\u2800-backup",
            operator_id=uuid.UUID(OP_DEAN_ID),
        )
        self.assertEqual(
            rows,
            [{"card_id": CARD_ID, "tier": "lep_low_confidence", "floored": True}],
        )
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
        order_calls = [
            params for q, params in conn.executed if "card_triage_signals" in q
        ]
        self.assertEqual(len(order_calls), 1)
        params = order_calls[0]
        self.assertEqual(params[0], T1)
        self.assertIs(type(params[0]), str)
        self.assertEqual(params[1], 15)
        self.assertIs(type(params[1]), int)
        self.assertEqual(params[2], "dean-rivera")
        self.assertEqual(params[3], "ops-backup")
        self.assertEqual(params[4], OP_DEAN_ID)

        # Blank / invisible-only kwargs canonicalize cleanly to None (no NUL bytes).
        conn_blank = _StubConn(session_tenant=T1, autocommit=False, order_rows=[])
        order_mod.triage_order(
            conn_blank,
            tenant_id=T1,
            reader_seat="  \u200b\x00  ",
            operator_ref="\u2800",
            operator_id="",
        )
        blank_params = [
            params
            for q, params in conn_blank.executed
            if "card_triage_signals" in q
        ][0]
        self.assertEqual(blank_params[2:5], (None, None, None))

        # Adversarial subclasses & wrong types refused with ValueError, zero tx leak.
        for kw in (
            {"reader_seat": _EvilStrSub("dean-rivera")},
            {"reader_seat": 123},
            {"operator_ref": _EvilStrSub("dean-rivera")},
            {"operator_ref": ["dean-rivera"]},
            {"operator_id": _EvilStrSub(OP_DEAN_ID)},
            {"operator_id": _EvilUuidSub(OP_DEAN_ID)},
            {"operator_id": 42},
        ):
            with self.subTest(kw=kw):
                c_bad = _StubConn(session_tenant=T1, autocommit=False)
                with self.assertRaises(ValueError):
                    order_mod.triage_order(c_bad, tenant_id=T1, **kw)
                self.assertEqual(
                    c_bad.info.transaction_status, TransactionStatus.IDLE
                )
                self.assertFalse(
                    any("card_triage_signals" in q for q, _ in c_bad.executed)
                )


if __name__ == "__main__":
    unittest.main()
