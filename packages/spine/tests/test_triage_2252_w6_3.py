"""Issue #2252 (Floor-2 [P0]): W6-3 `implicated_refs` reporter shield on
`packages/spine/triage/order.py::triage_order()` and `spine.card_triage_signals`
(migration 0153 atop 0133).

`0038_the_queue_owes_the_implicated_chain_its_silence.sql` enforced Floor-2 W6-3
existence-scoping on `console.queue`, but neither `spine.card_triage_signals`
(0133) nor `triage/order.py::triage_order()` carried any `implicated_refs` guard.
An operator session with `app.reader_seat` (or `app.operator_ref` /
`app.reader_operator_id` / `app.operator_id`) naming an implicated handle or
operator UUID calling `triage_order()` — or querying `spine.card_triage_signals`
directly — received elevated `triage_review` `card_id`s along with their `tier`
and `floored` flag, disclosing the existence of an elevated complaint naming
them.

This module witnesses:
  1. Zero-DB canonicalization parity across all 170 Unicode 16.0 `Cf` chars
     (stripped BEFORE `NFKC`), all 29 Python `str.isspace()` chars, full Unicode
     casefold (`İ`, final sigma `ς`, `ß`), NFKC fullwidth ASCII, bounded wrapper
     unwrapping (`{...}`, `urn:uuid:`, `uuid:`, `urn:`, depth < 16), compact
     32-hex UUID canonicalization, non-UUID handle preservation, and `uuid.UUID`
     coercion.
  2. Zero-DB static contract checks on migration `0153` and its sibling ledger
     (slot 0153 on current base, logical slot 0161 noted; zero `GRANT`s; zero
     `SECURITY DEFINER`; `SET search_path = pg_catalog, pg_temp`; `pg_catalog.*`
     qualification; `0022`/`0113`/`0133` preservation; `OWNER TO
     spine_console_owner`; `security_invoker = false`; `security_barrier =
     true`; all 4 W6-3 GUC slots; elevation re-check; `COALESCE(..., false)`).
  3. Zero-DB behavioral contract tests driving `triage_order()` on both
     autocommit (`IDLE`) and open-transaction (`INTRANS`) connections, covering
     all 4 GUC slots, explicit kwargs, blank/`Cf`-only non-clobbering,
     handle <-> `operator_id` alias cross-matching, Unicode evasion witnesses,
     non-implicated and non-elevated visibility, system-caller unset GUC
     visibility, and deterministic `ORDER BY` tiebreak.
  4. Live-PG18 end-to-end witnesses (under restricted `spine_app`,
     `spine_console_reader` via `console.queue`, and direct SQL on
     `spine.card_triage_signals`) including full 170-Cf / 29-isspace / Unicode
     casefold-NFKC SQL-vs-Python parity, `security_barrier` leaky-qual
     protection, open `INTRANS` connection compatibility, and hostile
     `pg_temp.text` / `pg_temp.uuid` type-shadowing immunity.
"""
from __future__ import annotations

import json
import pathlib
import re
import sys
import unicodedata
import unittest
import uuid
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.sqltext import strip_comments  # noqa: E402
from packages.spine.triage import order as order_mod  # noqa: E402
from packages.spine.triage.order import triage_order  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[3]
MIG_0153 = REPO / "db" / "migrations" / "0153_triage_signals_w6_3_shield.sql"
LEDGER_0153 = (
    REPO / "db" / "migrations" / "0153_triage_signals_w6_3_shield.ledger.toml"
)

# Fictional UUIDs containing hex letters in the final 12-char group (no 10-digit runs).
TENANT_A = "00000000-0000-4000-8000-00000000a252"
TENANT_B = "00000000-0000-4000-8000-00000000b252"
TENANT_PERF = "00000000-0000-4000-8000-00000000f252"
OP_ACCUSED_UUID = "00000000-0000-4000-8000-00000000c252"
OP_BYSTANDER_UUID = "00000000-0000-4000-8000-00000000d252"
OP_TENANT_B_UUID = "00000000-0000-4000-8000-00000000e252"
CARD_ELEV_TRIP = "00000000-0000-4000-8000-00000001a252"
CARD_ELEV_UUID = "00000000-0000-4000-8000-00000002a252"
CARD_STD_NAMED = "00000000-0000-4000-8000-00000003a252"
CARD_ELEV_OTHER = "00000000-0000-4000-8000-00000004a252"
CARD_PLAIN = "00000000-0000-4000-8000-00000005a252"
FIXED_TS = datetime(2026, 9, 15, 12, 0, tzinfo=timezone.utc)
PW_HASH = "$2b$04$fictionalhashvalueforw63testonlyxxxxxxxxxxxxxxxxxxxxxxx"

ALL_29_ISSPACE = tuple(chr(cp) for cp in range(0x110000) if chr(cp).isspace())
ALL_CF_CHARS = tuple(
    chr(cp) for cp in range(0x110000) if unicodedata.category(chr(cp)) == "Cf"
)
CF_ONLY_PROBES = (
    "\u200b",
    "\ufeff",
    "\u200d",
    "\u202e",
    "\ufeff\u200b\u200d\u2060",
)


def _to_fullwidth(ascii_text: str) -> str:
    return "".join(
        chr(ord(ch) + 0xFEE0) if 0x21 <= ord(ch) <= 0x7E else ch
        for ch in ascii_text
    )


class TestCanonicalOperatorRefParity(unittest.TestCase):
    """Zero-DB verification of `triage.order.canonical_operator_ref` parity."""

    def test_unicode_repertoires_match_expected_counts(self):
        self.assertEqual(len(ALL_29_ISSPACE), 29)
        self.assertEqual(len(ALL_CF_CHARS), 170)

    def test_canonical_operator_ref_handles_all_29_isspace_and_case(self):
        fn = order_mod.canonical_operator_ref
        for ch in ALL_29_ISSPACE:
            with self.subTest(cp=hex(ord(ch))):
                self.assertEqual(fn(f"{ch}Dean-Accused{ch}"), "dean-accused")
                self.assertIsNone(fn(ch * 3))
        self.assertIsNone(fn(None))
        self.assertIsNone(fn(""))
        self.assertEqual(fn("  \x1fDEAN-ACCUSED\u3000 "), "dean-accused")

    def test_canonical_operator_ref_strips_all_170_cf_before_nfkc(self):
        fn = order_mod.canonical_operator_ref
        for ch in ALL_CF_CHARS:
            with self.subTest(cf_cp=hex(ord(ch))):
                self.assertEqual(
                    fn(f"{ch}dean{ch}-accused{ch}"), "dean-accused"
                )
                self.assertIsNone(fn(ch))
        for raw in CF_ONLY_PROBES:
            with self.subTest(cf_only=raw):
                self.assertIsNone(fn(raw))
                self.assertIsNone(fn(f" \x1f{raw}\u3000 "))

        # Cf stripped BEFORE NFKC allows combining acute to compose to 'é'.
        self.assertEqual(fn("e\u200b\u0301"), "é")
        self.assertEqual(fn("Caf\u200be\u200d\u0301-Seat"), "café-seat")

    def test_canonical_operator_ref_casefold_nfkc_and_uuid_wrappers(self):
        fn = order_mod.canonical_operator_ref
        expected = OP_ACCUSED_UUID.lower()
        compact = expected.replace("-", "")

        # Unicode casefold parity (Turkish İ, Greek final sigma ς, sharp s ß).
        self.assertEqual(fn("AΣ"), "aσ")
        self.assertEqual(fn("aς"), "aσ")
        self.assertEqual(fn("İ-seat"), "i\u0307-seat")
        self.assertEqual(fn("i\u0307-seat"), "i\u0307-seat")
        self.assertEqual(fn("ß-seat"), "ss-seat")

        # Fullwidth NFKC + wrapper variants + repeated urn:/uuid: prefixes.
        variants = (
            expected,
            expected.upper(),
            compact,
            compact.upper(),
            f"{{{expected}}}",
            f"{{{expected.upper()}}}",
            f"{{{compact}}}",
            f"urn:uuid:{expected}",
            f"URN:UUID:{expected.upper()}",
            f"urn:uuid:{compact}",
            f"uuid:{expected}",
            f"UUID:{expected.upper()}",
            f"uuid:{compact}",
            f"urn:{expected}",
            f"urn:urn:uuid:{compact.upper()}",
            f"uuid:urn:uuid:{expected}",
            f"{{urn:uuid:{expected}}}",
            f"urn:uuid:{{{expected}}}",
            f"\x1f {{ \tURN:UUID: {expected.upper()}\u3000 }} \u202f",
            f"\u200b{{\ufeff{expected.upper()}\u200d}}",
            f"\u2060urn:uuid:\u00ad{expected}\u202e",
            _to_fullwidth(expected),
            _to_fullwidth(f"{{{expected.upper()}}}"),
            _to_fullwidth(f"urn:uuid:{expected.upper()}"),
            _to_fullwidth(f"uuid:{compact.upper()}"),
        )
        for raw in variants:
            with self.subTest(raw=raw):
                self.assertEqual(fn(raw), expected)

        # Fullwidth ASCII handle.
        self.assertEqual(fn(_to_fullwidth("dean-accused")), "dean-accused")

        # uuid.UUID object coercion.
        self.assertEqual(fn(uuid.UUID(OP_ACCUSED_UUID)), expected)

        # Bounded recursion depth (< 16 steps unwrap cleanly; 17 layers stop safely).
        nested_15 = "{" * 15 + expected + "}" * 15
        nested_17 = "{" * 17 + expected + "}" * 17
        self.assertEqual(fn(nested_15), expected)
        self.assertEqual(fn(nested_17), nested_17)

        # Non-UUID prefixed handles stay intact.
        self.assertEqual(fn("uuid:dean-accused"), "uuid:dean-accused")
        self.assertEqual(fn("urn:dean-accused"), "urn:dean-accused")
        self.assertEqual(fn("{seat-facilities-lead}"), "{seat-facilities-lead}")
        self.assertEqual(fn("urn:uuid:not-a-uuid"), "urn:uuid:not-a-uuid")
        self.assertEqual(fn("{}"), "{}")


class TestTriageW63StaticContract(unittest.TestCase):
    """Zero-DB static contract checks on 0153 migration, ledger, and order.py."""

    def test_migration_0153_contract_and_ledger(self):
        self.assertTrue(MIG_0153.is_file(), f"missing {MIG_0153}")
        self.assertTrue(LEDGER_0153.is_file(), f"missing {LEDGER_0153}")
        raw_sql = MIG_0153.read_text(encoding="utf-8")
        sql = strip_comments(raw_sql)

        # Migration version 0153; zero SECURITY DEFINER and zero GRANT.
        self.assertIn("INSERT INTO spine.schema_migrations", sql)
        self.assertIn("'0153'", sql)
        self.assertNotRegex(sql, re.compile(r"\bSECURITY\s+DEFINER\b", re.I))
        self.assertNotRegex(sql, re.compile(r"\bGRANT\b", re.I))

        # Pure IMMUTABLE canonicalizer with SET search_path = pg_catalog, pg_temp
        # (pg_temp explicitly LAST), bounded WITH RECURSIVE depth < 16, Cf before
        # NFKC, PG18 casefold, schema-qualified types and operators, no pg_catalog.boolean.
        self.assertRegex(
            sql,
            re.compile(
                r"CREATE\s+(?:OR\s+REPLACE\s+)?FUNCTION\s+spine\.canonical_operator_ref\s*\(",
                re.I,
            ),
        )
        self.assertRegex(
            sql,
            re.compile(r"SET\s+search_path\s*=\s*pg_catalog\s*,\s*pg_temp\b", re.I),
        )
        self.assertNotRegex(
            sql,
            re.compile(r"\bSET\s+standard_conforming_strings\b", re.I),
            "top-level SET standard_conforming_strings violates infra/migrate.py PARSING_CONTROLS",
        )
        self.assertNotIn("pg_catalog.boolean", sql.lower())
        self.assertIn("WITH RECURSIVE", sql.upper())
        self.assertIn("pg_catalog.regexp_replace(", sql)
        self.assertIn("pg_catalog.normalize(", sql)
        self.assertIn("'NFKC'", sql)
        self.assertLess(
            sql.index("pg_catalog.regexp_replace("),
            sql.index("pg_catalog.normalize("),
            "0153 must strip Unicode Cf BEFORE NFKC normalization",
        )
        self.assertIn("pg_catalog.casefold(", sql)
        self.assertIn('pg_catalog."pg_unicode_fast"', sql)
        self.assertIn("OPERATOR(pg_catalog.~)", sql)
        self.assertIn("OPERATOR(pg_catalog.=)", sql)
        self.assertIn("::pg_catalog.uuid::pg_catalog.text", sql)
        self.assertNotIn("U&'", sql, "0153 must avoid U& literals for standard_conforming_strings=off immunity")
        self.assertNotIn("\\", sql, "0153 must avoid backslash escapes for standard_conforming_strings=off immunity")
        for ch in ALL_29_ISSPACE:
            self.assertIn(f"pg_catalog.chr({ord(ch)})", sql)
        for cf_cp in (0x00AD, 0x200B, 0x200F, 0x202A, 0x202E, 0x2060, 0x2064, 0x2066, 0x206F, 0xFEFF, 0xE007F):
            self.assertIn(f"pg_catalog.chr({cf_cp})", sql)

        # View replacement preserves 0022/0113/0133 logic + owner + reloptions + W6-3.
        self.assertRegex(
            sql,
            re.compile(
                r"CREATE\s+OR\s+REPLACE\s+VIEW\s+spine\.card_triage_signals\b",
                re.I,
            ),
        )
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
        # Single-pass report aggregation + materialized caller CTE + materialized
        # console.queue CTE prevent PG18 security_barrier O(N^3) Nested Loop.
        self.assertIn("WITH caller(claims) AS MATERIALIZED", sql)
        self.assertIn("GROUP BY r.tenant_id, r.card_id", sql)
        self.assertIn("pg_catalog.bool_or(", sql)
        self.assertRegex(
            sql,
            re.compile(
                r"CREATE\s+OR\s+REPLACE\s+VIEW\s+console\.queue\b",
                re.I,
            ),
        )
        self.assertIn("WITH g AS MATERIALIZED", sql)
        self.assertIn(
            "ALTER VIEW console.queue OWNER TO spine_console_owner;",
            sql,
        )
        self.assertIn(
            "ALTER VIEW console.queue SET (security_invoker = false);",
            sql,
        )
        for cause in (
            "breaker_open",
            "transport_error",
            "first_progress",
            "hard_timeout",
            "not_dispatched",
            "card_deadline",
            "refusal",
        ):
            self.assertIn(cause, sql)
        self.assertIn("understand.abstained", sql)
        self.assertIn("implicated_refs", sql)
        self.assertIn("'elevated'", sql)
        for guc in (
            "app.reader_seat",
            "app.operator_ref",
            "app.reader_operator_id",
            "app.operator_id",
        ):
            self.assertIn(guc, sql)
        self.assertIn("COALESCE(", sql.upper())

    def test_order_sql_has_w6_3_guard_and_preserves_deterministic_tiebreak(self):
        sql = strip_comments(order_mod._ORDER_SQL)
        # Preserve test_triage.py's deterministic tiebreak pin.
        self.assertRegex(sql, r"(?s)ORDER BY .*created_at,\s*card_id")
        # Must carry W6-3 guard, all 4 GUCs, operator alias lookup, and elevation check.
        self.assertIn("implicated_refs", sql)
        self.assertIn("spine.operators", sql)
        self.assertIn("spine.canonical_operator_ref", sql)
        self.assertIn("'elevated'", sql)
        for guc in (
            "app.reader_seat",
            "app.operator_ref",
            "app.reader_operator_id",
            "app.operator_id",
        ):
            self.assertIn(guc, sql)
        self.assertIn("OPERATOR(pg_catalog.=)", sql)
        self.assertNotIn("pg_catalog.boolean", sql.lower())
        # Zero unqualified `=` operators anywhere in _ORDER_SQL (prevents pg_temp.= hijack).
        without_qualified_eq = re.sub(
            r"OPERATOR\s*\(\s*pg_catalog\.=\s*\)", "", sql, flags=re.I
        )
        self.assertNotIn(
            "=",
            without_qualified_eq,
            "_ORDER_SQL must not contain any unqualified `=` operator",
        )


class _FakeInfo:
    def __init__(self, status):
        self.transaction_status = status


class _FakeTriageConn:
    """Behavioral in-memory stand-in proving zero-DB `triage_order()` semantics
    on both IDLE and INTRANS connections."""

    def __init__(
        self,
        *,
        tenant_id: str = TENANT_A,
        tx_status=psycopg.pq.TransactionStatus.IDLE,
    ):
        self.info = _FakeInfo(tx_status)
        self.gucs: dict[str, str] = {"app.tenant_id": tenant_id}
        self.operators: dict[str, list[tuple[str, str]]] = {}
        # list of dicts with tenant_id, card_id, base, created_at, tier_rank,
        # degraded, refused, elevated, implicated_refs
        self.cards: list[dict] = []
        self.executed_sql: list[str] = []

    def cursor(self):
        return _FakeTriageCursor(self)


class _FakeTriageCursor:
    def __init__(self, conn: _FakeTriageConn):
        self._conn = conn
        self._rows: list[tuple] = []

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def execute(self, sql: str, params=None):
        s = " ".join(sql.split())
        self._conn.executed_sql.append(s)
        if "SET LOCAL TRANSACTION ISOLATION LEVEL" in s.upper():
            if self._conn.info.transaction_status != psycopg.pq.TransactionStatus.IDLE:
                raise psycopg.errors.ActiveSqlTransaction(
                    "SET TRANSACTION ISOLATION LEVEL must be called before any query"
                )
            self._rows = []
            return
        if s == "SELECT spine.current_tenant()":
            tid = self._conn.gucs.get("app.tenant_id")
            self._rows = [(uuid.UUID(tid) if tid else None,)]
            return
        if "FROM spine.card_triage_signals" in s:
            # Verify the SQL itself enforces W6-3 rather than silently faking it.
            assert "implicated_refs" in s, "missing implicated_refs guard in _ORDER_SQL"
            assert "spine.operators" in s, "missing spine.operators alias resolution in _ORDER_SQL"
            fn = order_mod.canonical_operator_ref
            # Params order: (exp_seat, exp_op_ref, exp_op_id, tenant_id, tenant_id, limit)
            exp_seat, exp_op_ref, exp_op_id, tid_op, tid_g, limit = params
            assert tid_op == tid_g
            tenant_id = str(uuid.UUID(str(tid_g)))
            sess_tenant = self._conn.gucs.get("app.tenant_id")
            if not sess_tenant or str(uuid.UUID(sess_tenant)) != tenant_id:
                self._rows = []
                return

            raw_vals = [
                self._conn.gucs.get("app.reader_seat"),
                self._conn.gucs.get("app.operator_ref"),
                self._conn.gucs.get("app.reader_operator_id"),
                self._conn.gucs.get("app.operator_id"),
                exp_seat,
                exp_op_ref,
                exp_op_id,
            ]
            claims = {c for v in raw_vals if (c := fn(v)) is not None}
            if claims:
                for op_handle, op_uid in self._conn.operators.get(tenant_id, []):
                    ch = fn(op_handle)
                    cu = fn(op_uid)
                    if (ch and ch in claims) or (cu and cu in claims):
                        if ch:
                            claims.add(ch)
                        if cu:
                            claims.add(cu)

            def _triage_rank(card: dict) -> int:
                if card["tier_rank"] == 1 or card["refused"]:
                    return 1
                if card["degraded"]:
                    return card["tier_rank"]
                return 3

            visible = []
            for card in self._conn.cards:
                if str(uuid.UUID(card["tenant_id"])) != tenant_id:
                    continue
                if card["base"] != "triage_review":
                    continue
                imp_refs = card.get("implicated_refs")
                if card.get("elevated") and imp_refs and claims:
                    imp_canon = {
                        c for r in imp_refs if (c := fn(r)) is not None
                    }
                    if imp_canon & claims:
                        continue
                visible.append(card)

            visible.sort(
                key=lambda c: (_triage_rank(c), c["created_at"], c["card_id"])
            )
            self._rows = [
                (c["card_id"], c["tier_rank"], c["degraded"], c["refused"])
                for c in visible[:limit]
            ]
            return
        raise AssertionError(f"unexpected SQL in zero-DB stub: {s}")

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class TestTriageOrderZeroDbContract(unittest.TestCase):
    """Zero-DB behavioral witnesses driving `triage/order.py::triage_order()`."""

    def _seed_conn(
        self, *, tx_status=psycopg.pq.TransactionStatus.IDLE
    ) -> _FakeTriageConn:
        conn = _FakeTriageConn(tenant_id=TENANT_A, tx_status=tx_status)
        conn.operators[TENANT_A] = [
            ("dean-accused", OP_ACCUSED_UUID),
            ("bystander-seat", OP_BYSTANDER_UUID),
        ]
        conn.operators[TENANT_B] = [
            ("dean-accused", OP_TENANT_B_UUID),
        ]
        conn.cards = [
            {
                "tenant_id": TENANT_A,
                "card_id": CARD_ELEV_TRIP,
                "base": "triage_review",
                "created_at": FIXED_TS,
                "tier_rank": 1,
                "degraded": True,
                "refused": False,
                "elevated": True,
                "implicated_refs": ["dean-accused"],
            },
            {
                "tenant_id": TENANT_A,
                "card_id": CARD_ELEV_UUID,
                "base": "triage_review",
                "created_at": FIXED_TS + timedelta(seconds=1),
                "tier_rank": 1,
                "degraded": False,
                "refused": True,
                "elevated": True,
                "implicated_refs": [OP_ACCUSED_UUID],
            },
            {
                "tenant_id": TENANT_A,
                "card_id": CARD_STD_NAMED,
                "base": "triage_review",
                "created_at": FIXED_TS + timedelta(seconds=2),
                "tier_rank": 3,
                "degraded": False,
                "refused": False,
                "elevated": False,
                "implicated_refs": ["dean-accused"],
            },
            {
                "tenant_id": TENANT_A,
                "card_id": CARD_ELEV_OTHER,
                "base": "triage_review",
                "created_at": FIXED_TS + timedelta(seconds=3),
                "tier_rank": 2,
                "degraded": True,
                "refused": False,
                "elevated": True,
                "implicated_refs": ["other-chain-lead"],
            },
            {
                "tenant_id": TENANT_A,
                "card_id": CARD_PLAIN,
                "base": "triage_review",
                "created_at": FIXED_TS + timedelta(seconds=4),
                "tier_rank": 3,
                "degraded": False,
                "refused": False,
                "elevated": False,
                "implicated_refs": None,
            },
        ]
        return conn

    def test_implicated_operator_excluded_across_all_four_gucs_and_alias_cross_match(
        self,
    ):
        for guc, val in (
            ("app.reader_seat", "dean-accused"),
            ("app.operator_ref", "  \u200bDEAN-ACCUSED\u3000 "),
            ("app.reader_operator_id", f"{{{OP_ACCUSED_UUID.upper()}}}"),
            ("app.operator_id", f"urn:uuid:{OP_ACCUSED_UUID.replace('-', '')}"),
            ("app.reader_seat", _to_fullwidth("dean-accused")),
        ):
            with self.subTest(guc=guc, val=val):
                conn = self._seed_conn()
                conn.gucs[guc] = val
                got = triage_order(conn, tenant_id=TENANT_A)
                ids = [r["card_id"] for r in got]
                # Both handle-implicated AND UUID-implicated elevated cards are hidden.
                self.assertNotIn(CARD_ELEV_TRIP, ids)
                self.assertNotIn(CARD_ELEV_UUID, ids)
                # Non-elevated card naming the seat + other elevated + plain stay visible.
                self.assertEqual(
                    ids, [CARD_ELEV_OTHER, CARD_STD_NAMED, CARD_PLAIN]
                )

    def test_non_implicated_and_unset_system_caller_see_elevated_cards(self):
        # System caller with all 4 reader GUCs unset keeps existing behavior.
        conn_sys = self._seed_conn()
        sys_ids = [r["card_id"] for r in triage_order(conn_sys, tenant_id=TENANT_A)]
        self.assertEqual(
            sys_ids,
            [
                CARD_ELEV_TRIP,
                CARD_ELEV_UUID,
                CARD_ELEV_OTHER,
                CARD_STD_NAMED,
                CARD_PLAIN,
            ],
        )

        # Non-implicated operator still sees elevated cards.
        conn_bys = self._seed_conn()
        conn_bys.gucs["app.reader_seat"] = "bystander-seat"
        bys_ids = [r["card_id"] for r in triage_order(conn_bys, tenant_id=TENANT_A)]
        self.assertEqual(bys_ids, sys_ids)

    def test_blank_and_cf_only_kwargs_never_clobber_session_gucs(self):
        for bad in ("", "   ", "\x1f\u3000", *CF_ONLY_PROBES):
            with self.subTest(bad=bad):
                conn = self._seed_conn()
                conn.gucs["app.reader_seat"] = "dean-accused"
                got = triage_order(
                    conn,
                    tenant_id=TENANT_A,
                    reader_seat=bad,
                    operator_ref=bad,
                    operator_id=bad,
                )
                ids = [r["card_id"] for r in got]
                self.assertNotIn(CARD_ELEV_TRIP, ids)
                self.assertNotIn(CARD_ELEV_UUID, ids)

    def test_works_inside_open_intrans_connection_without_active_tx_error(self):
        conn = self._seed_conn(tx_status=psycopg.pq.TransactionStatus.INTRANS)
        conn.gucs["app.reader_seat"] = "dean-accused"
        got = triage_order(conn, tenant_id=TENANT_A)
        ids = [r["card_id"] for r in got]
        self.assertNotIn(CARD_ELEV_TRIP, ids)
        self.assertNotIn(CARD_ELEV_UUID, ids)
        self.assertEqual(ids, [CARD_ELEV_OTHER, CARD_STD_NAMED, CARD_PLAIN])


class TestTriageOrderW63LivePg(unittest.TestCase):
    """Live PG18 end-to-end witnesses for Issue #2252 across `triage_order()`,
    direct `spine.card_triage_signals`, and `console.queue`."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            for tid, slug in (
                (TENANT_A, "w63-triage-a"),
                (TENANT_B, "w63-triage-b"),
            ):
                cur.execute(
                    "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                    "synthetic) VALUES (%s, %s, %s, true) "
                    "ON CONFLICT (tenant_id) DO NOTHING",
                    (tid, slug, f"Fictional {slug}"),
                )
            cur.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (TENANT_A,)
            )
            cur.execute(
                "INSERT INTO spine.operators "
                "(operator_id, tenant_id, handle, display_name, password_hash) "
                "VALUES (%s, %s, 'dean-accused', 'Dean Accused', %s), "
                "       (%s, %s, 'bystander-seat', 'Bystander Seat', %s) "
                "ON CONFLICT (operator_id) DO NOTHING",
                (
                    OP_ACCUSED_UUID,
                    TENANT_A,
                    PW_HASH,
                    OP_BYSTANDER_UUID,
                    TENANT_A,
                    PW_HASH,
                ),
            )
            cur.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (TENANT_B,)
            )
            cur.execute(
                "INSERT INTO spine.operators "
                "(operator_id, tenant_id, handle, display_name, password_hash) "
                "VALUES (%s, %s, 'dean-accused', 'Dean Accused B', %s) "
                "ON CONFLICT (operator_id) DO NOTHING",
                (OP_TENANT_B_UUID, TENANT_B, PW_HASH),
            )
            cur.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (TENANT_A,)
            )

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def _seed_triage_card(
        self,
        *,
        tenant_id: str = TENANT_A,
        shield_level: str = "elevated",
        implicated_refs: list[str] | None = None,
        intake_priority: str = "tripwire_lexicon",
        degraded_cause: str | None = "breaker_open",
        created_at: datetime | None = None,
    ) -> str:
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (tenant_id,)
            )
            if created_at is not None:
                cur.execute(
                    "INSERT INTO spine.cards "
                    "(tenant_id, base, implicated_refs, created_at) "
                    "VALUES (%s, 'triage_review', %s, %s) RETURNING card_id",
                    (tenant_id, implicated_refs, created_at),
                )
            else:
                cur.execute(
                    "INSERT INTO spine.cards "
                    "(tenant_id, base, implicated_refs) "
                    "VALUES (%s, 'triage_review', %s) RETURNING card_id",
                    (tenant_id, implicated_refs),
                )
            card_id = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.reports "
                "(tenant_id, card_id, source_channel, reporter_ref, "
                "verification_tier, shield_level, content_text, provenance, "
                "intake_priority) VALUES "
                "(%s, %s, 'member_web', %s, 'authenticated_member', %s, "
                "'Fictional safety report for W6-3 triage test', '{}', %s)",
                (
                    tenant_id,
                    card_id,
                    f"member-{card_id[:8]}@example.edu",
                    shield_level,
                    intake_priority,
                ),
            )
            if degraded_cause:
                cur.execute(
                    "INSERT INTO spine.event_staging "
                    "(tenant_id, card_id, literal, payload) VALUES "
                    "(%s, %s, 'understand.pipeline_degraded', %s)",
                    (
                        tenant_id,
                        card_id,
                        json.dumps(
                            {
                                "cause": [degraded_cause],
                                "steps_degraded": ["u1", "u2", "u3", "u4"],
                                "gated_at_u1": True,
                                "_actor": {
                                    "type": "system_job",
                                    "ref": "understand.pipeline",
                                },
                            }
                        ),
                    ),
                )
        return card_id

    def _run_as_role(
        self,
        *,
        role: str,
        tenant_id: str,
        gucs: dict[str, str] | None = None,
        call_triage_order: bool = True,
        intrans: bool = False,
        explicit_kwargs: dict | None = None,
    ) -> list[str]:
        with psycopg.connect(db_util.DSN, autocommit=not intrans) as sess:
            with sess.transaction():
                with sess.cursor() as cur:
                    cur.execute(f"SET LOCAL ROLE {role}")
                    cur.execute(
                        "SELECT set_config('app.tenant_id', %s, true)",
                        (tenant_id,),
                    )
                    for k, v in (gucs or {}).items():
                        cur.execute(
                            "SELECT set_config(%s, %s, true)", (k, v)
                        )
                    if call_triage_order:
                        rows = triage_order(
                            sess,
                            tenant_id=tenant_id,
                            **(explicit_kwargs or {}),
                        )
                        return [r["card_id"] for r in rows]
                    cur.execute(
                        "SELECT card_id::text FROM spine.card_triage_signals "
                        "WHERE tenant_id = %s AND base = 'triage_review'",
                        (tenant_id,),
                    )
                    return [r[0] for r in cur.fetchall()]

    def test_sql_python_canonical_parity_all_cf_isspace_unicode_and_wrappers(self):
        """Live PG18 SQL vs Python parity across all 170 Cf, all 29 isspace,
        Unicode casefold/NFKC, and bounded wrapper recursion."""
        probes = [
            None,
            "",
            "   ",
            "{}",
            "dean-accused",
            "  DEAN-ACCUSED  ",
            "AΣ",
            "aς",
            "İ-seat",
            "i\u0307-seat",
            "ß-seat",
            "e\u200b\u0301",
            "Caf\u200be\u200d\u0301-Seat",
            _to_fullwidth("dean-accused"),
            _to_fullwidth(OP_ACCUSED_UUID),
            _to_fullwidth(f"{{{OP_ACCUSED_UUID.upper()}}}"),
            _to_fullwidth(f"urn:uuid:{OP_ACCUSED_UUID.upper()}"),
            f"{{urn:uuid:{OP_ACCUSED_UUID.upper()}}}",
            f"urn:urn:uuid:{OP_ACCUSED_UUID.replace('-', '').upper()}",
            f"uuid:urn:{OP_ACCUSED_UUID.replace('-', '')}",
            "{" * 15 + OP_ACCUSED_UUID + "}" * 15,
            "{" * 17 + OP_ACCUSED_UUID + "}" * 17,
            "uuid:dean-accused",
            "urn:dean-accused",
            *[f"{ch}dean-accused{ch}" for ch in ALL_29_ISSPACE],
            *[ch * 2 for ch in ALL_29_ISSPACE],
            *[f"{ch}dean{ch}-accused{ch}" for ch in ALL_CF_CHARS],
            *[ch for ch in ALL_CF_CHARS],
        ]
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT idx, spine.canonical_operator_ref(val) "
                "FROM pg_catalog.unnest(%s::pg_catalog.text[]) "
                "WITH ORDINALITY AS t(val, idx) ORDER BY idx",
                (probes,),
            )
            sql_out = [row[1] for row in cur.fetchall()]

        py_out = [order_mod.canonical_operator_ref(v) for v in probes]
        diffs = [
            (probes[i], py_out[i], sql_out[i])
            for i in range(len(probes))
            if py_out[i] != sql_out[i]
        ]
        self.assertEqual(diffs, [], f"SQL vs Python canonicalization diffs: {diffs[:5]}")

    def test_w6_3_triage_order_and_direct_view_and_alias_cross_match(self):
        c_handle = self._seed_triage_card(
            shield_level="elevated", implicated_refs=["dean-accused"]
        )
        c_uuid = self._seed_triage_card(
            shield_level="elevated", implicated_refs=[OP_ACCUSED_UUID]
        )
        c_unicode = self._seed_triage_card(
            shield_level="elevated",
            implicated_refs=["\u200bCaf\u200de\u0301-İ-ς"],
        )
        c_std = self._seed_triage_card(
            shield_level="default", implicated_refs=["dean-accused"]
        )
        c_other = self._seed_triage_card(
            shield_level="elevated", implicated_refs=["other-seat"]
        )

        # 1. Implicated handle via all 4 GUC slots excludes BOTH handle- and
        #    UUID-implicated elevated cards in triage_order() (under spine_app,
        #    both IDLE and open INTRANS).
        for guc, val in (
            ("app.reader_seat", "dean-accused"),
            ("app.operator_ref", " \u200bDEAN-ACCUSED\u3000 "),
            ("app.reader_operator_id", f"{{{OP_ACCUSED_UUID.upper()}}}"),
            ("app.operator_id", f"urn:uuid:{OP_ACCUSED_UUID.replace('-', '')}"),
        ):
            for intrans in (False, True):
                with self.subTest(guc=guc, intrans=intrans):
                    ids = self._run_as_role(
                        role="spine_app",
                        tenant_id=TENANT_A,
                        gucs={guc: val},
                        call_triage_order=True,
                        intrans=intrans,
                    )
                    self.assertNotIn(c_handle, ids)
                    self.assertNotIn(c_uuid, ids)
                    self.assertIn(c_std, ids)
                    self.assertIn(c_other, ids)

        # 2. Direct SELECT FROM spine.card_triage_signals under spine_app
        #    suppresses elevated cards matching any of the 4 GUC slots.
        direct_handle = self._run_as_role(
            role="spine_app",
            tenant_id=TENANT_A,
            gucs={"app.reader_seat": "\ufeffDEAN-ACCUSED\u3000"},
            call_triage_order=False,
        )
        self.assertNotIn(c_handle, direct_handle)
        self.assertIn(c_std, direct_handle)
        self.assertIn(c_other, direct_handle)

        direct_uuid = self._run_as_role(
            role="spine_app",
            tenant_id=TENANT_A,
            gucs={"app.operator_id": _to_fullwidth(f"urn:uuid:{OP_ACCUSED_UUID.upper()}")},
            call_triage_order=False,
        )
        self.assertNotIn(c_uuid, direct_uuid)
        self.assertIn(c_std, direct_uuid)

        # 3. Unicode Cf-before-NFKC + Turkish İ + Greek final sigma ς evasion witness.
        direct_uni = self._run_as_role(
            role="spine_app",
            tenant_id=TENANT_A,
            gucs={"app.reader_seat": "café-i\u0307-Σ"},
            call_triage_order=False,
        )
        self.assertNotIn(c_unicode, direct_uni)
        triage_uni = self._run_as_role(
            role="spine_app",
            tenant_id=TENANT_A,
            gucs={"app.reader_seat": "café-i\u0307-Σ"},
            call_triage_order=True,
        )
        self.assertNotIn(c_unicode, triage_uni)

        # 4. Non-implicated seat and unset system caller still see elevated cards.
        bystander_ids = self._run_as_role(
            role="spine_app",
            tenant_id=TENANT_A,
            gucs={"app.reader_seat": "bystander-seat"},
            call_triage_order=True,
        )
        self.assertIn(c_handle, bystander_ids)
        self.assertIn(c_uuid, bystander_ids)

        system_ids = self._run_as_role(
            role="spine_app",
            tenant_id=TENANT_A,
            gucs={},
            call_triage_order=True,
        )
        self.assertIn(c_handle, system_ids)
        self.assertIn(c_uuid, system_ids)

        # 5. Restricted console reader via console.queue also inherits hardened W6-3.
        with psycopg.connect(db_util.DSN, autocommit=True) as sess:
            with sess.transaction():
                with sess.cursor() as cur:
                    cur.execute("SET LOCAL ROLE spine_console_reader")
                    cur.execute(
                        "SELECT set_config('app.tenant_id', %s, true)",
                        (TENANT_A,),
                    )
                    cur.execute(
                        "SELECT set_config('app.operator_ref', %s, true)",
                        ("\u200bDEAN-ACCUSED",),
                    )
                    cur.execute("SELECT card_id::text FROM console.queue")
                    q_ids = {r[0] for r in cur.fetchall()}
        self.assertNotIn(c_handle, q_ids)
        self.assertIn(c_std, q_ids)
        self.assertIn(c_other, q_ids)

    def test_security_barrier_and_pg_temp_type_shadowing_immunity(self):
        c_elev = self._seed_triage_card(
            shield_level="elevated", implicated_refs=["dean-accused"]
        )
        c_plain = self._seed_triage_card(
            shield_level="default", implicated_refs=None
        )

        # Verify security_invoker=false and security_barrier=true in catalog.
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT coalesce(c.reloptions, '{}') "
                "FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace "
                "WHERE n.nspname = 'spine' AND c.relname = 'card_triage_signals'"
            )
            opts = cur.fetchone()[0]
        self.assertIn("security_invoker=false", opts)
        self.assertIn("security_barrier=true", opts)

        # 1. Leaky qual against spine.card_triage_signals cannot observe c_elev.
        notices: list[str] = []
        with psycopg.connect(db_util.DSN, autocommit=True) as attacker:
            attacker.add_notice_handler(
                lambda diag: notices.append(diag.message_primary)
            )
            with attacker.cursor() as cur:
                cur.execute(
                    "CREATE FUNCTION pg_temp.leak(t text) RETURNS boolean "
                    "LANGUAGE plpgsql COST 0.0000001 AS "
                    "$$ BEGIN RAISE NOTICE 'LEAKED:%', t; RETURN true; END $$"
                )
            with attacker.transaction():
                with attacker.cursor() as cur:
                    cur.execute("SET LOCAL ROLE spine_app")
                    cur.execute(
                        "SELECT set_config('app.tenant_id', %s, true)",
                        (TENANT_A,),
                    )
                    cur.execute(
                        "SELECT set_config('app.reader_seat', 'dean-accused', true)"
                    )
                    cur.execute(
                        "SELECT card_id::text FROM spine.card_triage_signals "
                        "WHERE pg_temp.leak(card_id::text)"
                    )
                    cur.fetchall()
        leaked = {n.split("LEAKED:", 1)[1] for n in notices if n.startswith("LEAKED:")}
        self.assertIn(c_plain, leaked)
        self.assertNotIn(c_elev, leaked)

        # 2. Hostile pg_temp.text and pg_temp.uuid type-shadowing immunity.
        with psycopg.connect(db_util.DSN, autocommit=True) as hostile:
            with hostile.cursor() as cur:
                cur.execute("CREATE TYPE pg_temp.text AS (x pg_catalog.int4)")
                cur.execute("CREATE TYPE pg_temp.uuid AS (y pg_catalog.int4)")
            with hostile.transaction():
                with hostile.cursor() as cur:
                    cur.execute("SET LOCAL ROLE spine_app")
                    cur.execute(
                        "SELECT pg_catalog.set_config('app.tenant_id'::pg_catalog.text, %s::pg_catalog.text, true)",
                        (TENANT_A,),
                    )
                    cur.execute(
                        "SELECT pg_catalog.set_config('app.reader_seat'::pg_catalog.text, 'dean-accused'::pg_catalog.text, true)"
                    )
                    # Direct view query stays immune and excludes c_elev.
                    cur.execute(
                        "SELECT card_id::pg_catalog.text FROM spine.card_triage_signals "
                        "WHERE tenant_id OPERATOR(pg_catalog.=) %s::pg_catalog.uuid",
                        (TENANT_A,),
                    )
                    view_ids = [r[0] for r in cur.fetchall()]
                    self.assertNotIn(c_elev, view_ids)
                    self.assertIn(c_plain, view_ids)
                    # triage_order() stays immune and excludes c_elev.
                    triage_ids = [
                        r["card_id"]
                        for r in triage_order(hostile, tenant_id=TENANT_A)
                    ]
                    self.assertNotIn(c_elev, triage_ids)
                    self.assertIn(c_plain, triage_ids)

    def test_pg_temp_eq_operator_hijack_and_standard_conforming_strings_off_immunity(
        self,
    ):
        """Live PG18 witnesses for R1 [P1] (`pg_temp.=` operator hijack) and
        R1 [P2] (`SET LOCAL standard_conforming_strings = off`)."""
        c_elev = self._seed_triage_card(
            shield_level="elevated", implicated_refs=["dean-accused"]
        )
        c_elev_uuid = self._seed_triage_card(
            shield_level="elevated", implicated_refs=[OP_ACCUSED_UUID]
        )
        c_plain = self._seed_triage_card(
            shield_level="default", implicated_refs=None
        )

        # 1. [P1] Hostile low-cost pg_temp.=(uuid, uuid) operator must never fire
        #    (neither DoS via RETURN false nor existence oracle via RAISE NOTICE).
        eq_notices: list[str] = []
        with psycopg.connect(db_util.DSN, autocommit=True) as hostile:
            hostile.add_notice_handler(
                lambda diag: eq_notices.append(diag.message_primary)
            )
            with hostile.cursor() as cur:
                cur.execute(
                    "CREATE FUNCTION pg_temp.eq_uuid_trap("
                    "a pg_catalog.uuid, b pg_catalog.uuid) "
                    "RETURNS pg_catalog.bool LANGUAGE plpgsql COST 0.0000001 AS "
                    "$$ BEGIN RAISE NOTICE 'HIJACKED_EQ:%:%', a, b; "
                    "RETURN false; END $$"
                )
                cur.execute(
                    "CREATE OPERATOR pg_temp.= ("
                    "LEFTARG = pg_catalog.uuid, "
                    "RIGHTARG = pg_catalog.uuid, "
                    "PROCEDURE = pg_temp.eq_uuid_trap)"
                )
            with hostile.transaction():
                with hostile.cursor() as cur:
                    cur.execute("SET LOCAL ROLE spine_app")
                    cur.execute(
                        "SELECT pg_catalog.set_config('app.tenant_id'::pg_catalog.text, %s::pg_catalog.text, true)",
                        (TENANT_A,),
                    )
                    cur.execute(
                        "SELECT pg_catalog.set_config('app.reader_seat'::pg_catalog.text, 'dean-accused'::pg_catalog.text, true)"
                    )
                    triage_ids = [
                        r["card_id"]
                        for r in triage_order(hostile, tenant_id=TENANT_A)
                    ]
        self.assertEqual(
            [n for n in eq_notices if n.startswith("HIJACKED_EQ:")],
            [],
            f"pg_temp.=(uuid, uuid) was invoked: {eq_notices}",
        )
        self.assertNotIn(c_elev, triage_ids)
        self.assertNotIn(c_elev_uuid, triage_ids)
        self.assertIn(c_plain, triage_ids)

        # 2. [P2] Caller running SET LOCAL standard_conforming_strings = off
        #    cannot break spine.canonical_operator_ref, card_triage_signals,
        #    or triage_order().
        with psycopg.connect(db_util.DSN, autocommit=True) as scs_off:
            with scs_off.transaction():
                with scs_off.cursor() as cur:
                    cur.execute("SET LOCAL ROLE spine_app")
                    cur.execute("SET LOCAL standard_conforming_strings = off")
                    cur.execute(
                        "SELECT pg_catalog.set_config('app.tenant_id'::pg_catalog.text, %s::pg_catalog.text, true)",
                        (TENANT_A,),
                    )
                    cur.execute(
                        "SELECT pg_catalog.set_config('app.reader_seat'::pg_catalog.text, %s::pg_catalog.text, true)",
                        (" \u200bDEAN-ACCUSED\u3000 ",),
                    )
                    cur.execute(
                        "SELECT card_id::pg_catalog.text FROM spine.card_triage_signals "
                        "WHERE tenant_id OPERATOR(pg_catalog.=) %s::pg_catalog.uuid",
                        (TENANT_A,),
                    )
                    view_ids = [r[0] for r in cur.fetchall()]
                    self.assertNotIn(c_elev, view_ids)
                    self.assertIn(c_plain, view_ids)

                    triage_ids_scs = [
                        r["card_id"]
                        for r in triage_order(scs_off, tenant_id=TENANT_A)
                    ]
                    self.assertNotIn(c_elev, triage_ids_scs)
                    self.assertNotIn(c_elev_uuid, triage_ids_scs)
                    self.assertIn(c_plain, triage_ids_scs)

    def test_console_queue_plan_avoids_cubic_nested_loop_on_unanalyzed_tables(
        self,
    ):
        """Live PG18 regression witness for the R2 O(N^3) AC-5 latency blowup:
        inserts 195 ordinary cards + 1 elevated implicated card into a fresh
        tenant WITHOUT running ANALYZE, runs EXPLAIN (ANALYZE, BUFFERS, FORMAT
        JSON) on `console.queue` as `spine_app`, and asserts shared buffer hits
        stay far below 50,000 (down from 3,379,909) while W6-3 +
        security_barrier stay enforced."""
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, 'w63-triage-perf', "
                "'Fictional w63-triage-perf', true) "
                "ON CONFLICT (tenant_id) DO NOTHING",
                (TENANT_PERF,),
            )
            cur.execute(
                "SELECT set_config('app.tenant_id', %s, false)",
                (TENANT_PERF,),
            )
            ordinary_ids: list[str] = []
            for idx in range(195):
                cur.execute(
                    "INSERT INTO spine.cards (tenant_id, base) "
                    "VALUES (%s, 'triage_review') RETURNING card_id",
                    (TENANT_PERF,),
                )
                cid = str(cur.fetchone()[0])
                ordinary_ids.append(cid)
                cur.execute(
                    "INSERT INTO spine.reports "
                    "(tenant_id, card_id, source_channel, reporter_ref, "
                    "verification_tier, shield_level, content_text, "
                    "provenance, intake_priority) VALUES "
                    "(%s, %s, 'member_web', %s, 'authenticated_member', "
                    "'default', %s, '{}', 'tripwire_lexicon')",
                    (
                        TENANT_PERF,
                        cid,
                        f"perf-{idx}@example.edu",
                        f"Fictional perf queue card {idx}.",
                    ),
                )
            c_elev = self._seed_triage_card(
                tenant_id=TENANT_PERF,
                shield_level="elevated",
                implicated_refs=["dean-accused"],
                degraded_cause=None,
            )
            cur.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (TENANT_A,)
            )

        # 1. EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) as spine_app on un-analyzed
        #    tables must stay far below 50,000 shared buffer hits (old O(N^3)
        #    plan hit 3,379,909 shared blocks on 195 cards).
        with psycopg.connect(db_util.DSN, autocommit=True) as sess:
            with sess.transaction():
                with sess.cursor() as cur:
                    cur.execute("SET LOCAL ROLE spine_app")
                    cur.execute(
                        "SELECT set_config('app.tenant_id', %s, true)",
                        (TENANT_PERF,),
                    )
                    cur.execute(
                        "EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) "
                        "SELECT * FROM console.queue LIMIT 201"
                    )
                    raw_plan = cur.fetchone()[0]
        plan_list = json.loads(raw_plan) if isinstance(raw_plan, str) else raw_plan
        root_plan = plan_list[0]["Plan"]
        shared_hit_blocks = root_plan.get("Shared Hit Blocks", 0)
        self.assertEqual(root_plan.get("Actual Rows"), 196)
        self.assertLess(
            shared_hit_blocks,
            50_000,
            f"console.queue regressed into O(N^3) buffer blowup: "
            f"shared_hit_blocks={shared_hit_blocks}, plan={plan_list}",
        )

        # 2. W6-3 existence-scoping remains enforced on both console.queue and
        #    spine.card_triage_signals on the same 196-card tenant.
        for role in ("spine_app", "spine_console_reader"):
            with self.subTest(role=role):
                with psycopg.connect(db_util.DSN, autocommit=True) as sess:
                    with sess.transaction():
                        with sess.cursor() as cur:
                            cur.execute(f"SET LOCAL ROLE {role}")
                            cur.execute(
                                "SELECT set_config('app.tenant_id', %s, true)",
                                (TENANT_PERF,),
                            )
                            cur.execute(
                                "SELECT set_config('app.reader_seat', 'dean-accused', true)"
                            )
                            cur.execute("SELECT card_id::text FROM console.queue")
                            q_ids = {r[0] for r in cur.fetchall()}
                self.assertNotIn(c_elev, q_ids)
                self.assertEqual(len(q_ids), 195)

        sig_ids = self._run_as_role(
            role="spine_app",
            tenant_id=TENANT_PERF,
            gucs={"app.reader_seat": "dean-accused"},
            call_triage_order=False,
        )
        self.assertNotIn(c_elev, sig_ids)
        self.assertEqual(len(sig_ids), 195)

        # 3. Catalog reloptions and owner stay pinned on both views.
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT n.nspname || '.' || c.relname, "
                "       pg_get_userbyid(c.relowner), "
                "       coalesce(c.reloptions, '{}') "
                "FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace "
                "WHERE (n.nspname = 'spine' AND c.relname = 'card_triage_signals') "
                "   OR (n.nspname = 'console' AND c.relname = 'queue') "
                "ORDER BY 1"
            )
            meta = {name: (owner, opts) for name, owner, opts in cur.fetchall()}
        self.assertEqual(meta["console.queue"][0], "spine_console_owner")
        self.assertIn("security_invoker=false", meta["console.queue"][1])
        self.assertEqual(meta["spine.card_triage_signals"][0], "spine_console_owner")
        self.assertIn("security_invoker=false", meta["spine.card_triage_signals"][1])
        self.assertIn("security_barrier=true", meta["spine.card_triage_signals"][1])


if __name__ == "__main__":
    unittest.main()
