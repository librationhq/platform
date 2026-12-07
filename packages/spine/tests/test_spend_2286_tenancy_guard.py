"""Issue #2286 fail-first witnesses: `understand/spend.py` must enforce
`assert_session_tenant(cur, tenant_id)` before querying `spine.send_policy`
or FORCE-RLS `spine.ai_runs`.

Without the guard:
  1. Under restricted `spine_app` (`NOSUPERUSER NOBYPASSRLS`), an unset or
     mismatched `app.tenant_id` causes FORCE RLS to filter out all
     `spine.ai_runs` rows and `coalesce(sum(...), 0)` silently returns `0.0`
     -> `spend_ceiling_reached()` fails OPEN (`False`) past the $200/mo wall.
  2. Under a `BYPASSRLS` connection bound to Tenant B (or unset), passing
     `tenant_id=TENANT_A` reads Tenant A's spend cross-tenant.
"""
from __future__ import annotations

import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.understand import spend as S  # noqa: E402

FIXED_NOW = datetime(2026, 8, 15, 12, 0, tzinfo=timezone.utc)
MONTH_START, MONTH_NEXT = S._month_window(FIXED_NOW)
TENANT_A = "00000000-0000-4000-8000-000000000001"
TENANT_B = "00000000-0000-4000-8000-000000000002"
UPPER_TENANT = "0000ABCD-0000-4000-8000-00000000000F"


class _SpyCursor:
    def __init__(self, conn: _SpyConn):
        self._conn = conn
        self._row = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql: str, params=None):
        self._conn.queries.append((sql, params))
        if "spine.current_tenant()" in sql:
            if self._conn.current_tenant_error is not None:
                raise self._conn.current_tenant_error
            self._row = (self._conn.session_tenant,)
        elif "FROM spine.send_policy" in sql:
            self._row = self._conn.ceiling_row
        elif "FROM spine.ai_runs" in sql:
            self._row = (self._conn.spend_usd,)
        else:
            raise AssertionError(f"unexpected SQL in spy cursor: {sql!r}")

    def fetchone(self):
        return self._row


class _SpyConn:
    def __init__(
        self,
        *,
        session_tenant: str | None,
        ceiling_row: tuple[str, str, str] | None = ("200", "3.0", "15.0"),
        spend_usd: float = 300.0,
        current_tenant_error: Exception | None = None,
    ):
        self.session_tenant = session_tenant
        self.ceiling_row = ceiling_row
        self.spend_usd = spend_usd
        self.current_tenant_error = current_tenant_error
        self.queries: list[tuple[str, object]] = []

    def cursor(self):
        return _SpyCursor(self)


class SpendTenancyGuardUnitTest(unittest.TestCase):
    """Zero-DB unit tests proving `assert_session_tenant` executes BEFORE
    `_ceiling` (`spine.send_policy`) and BEFORE `spine.ai_runs` in all three
    readers (`spend_this_month_usd`, `spend_ceiling_reached`, `_priced_spend`)."""

    def test_spend_this_month_usd_refuses_unset_tenant_before_any_query(self):
        for ceiling_row in (("200", "3.0", "15.0"), None):
            with self.subTest(ceiling_present=ceiling_row is not None):
                conn = _SpyConn(session_tenant=None, ceiling_row=ceiling_row)
                with self.assertRaises(ValueError) as caught:
                    S.spend_this_month_usd(
                        conn, tenant_id=TENANT_A, now=FIXED_NOW)
                self.assertIn("app.tenant_id", str(caught.exception))
                self.assertEqual(
                    [sql for sql, _ in conn.queries],
                    ["SELECT spine.current_tenant()"],
                    "guard must refuse BEFORE touching send_policy or ai_runs")

    def test_spend_ceiling_reached_refuses_unset_tenant_before_any_query(self):
        for ceiling_row in (("200", "3.0", "15.0"), None):
            with self.subTest(ceiling_present=ceiling_row is not None):
                conn = _SpyConn(session_tenant=None, ceiling_row=ceiling_row)
                with self.assertRaises(ValueError) as caught:
                    S.spend_ceiling_reached(
                        conn, tenant_id=TENANT_A, now=FIXED_NOW)
                self.assertIn("app.tenant_id", str(caught.exception))
                self.assertEqual(
                    [sql for sql, _ in conn.queries],
                    ["SELECT spine.current_tenant()"],
                    "guard must refuse BEFORE touching send_policy or ai_runs")

    def test_priced_spend_refuses_unset_tenant_before_ai_runs_query(self):
        conn = _SpyConn(session_tenant=None)
        with self.assertRaises(ValueError) as caught:
            S._priced_spend(
                conn, TENANT_A, MONTH_START, MONTH_NEXT, 3.0, 15.0)
        self.assertIn("app.tenant_id", str(caught.exception))
        self.assertEqual(
            [sql for sql, _ in conn.queries],
            ["SELECT spine.current_tenant()"],
            "_priced_spend must guard itself before querying spine.ai_runs")

    def test_all_three_refuse_mismatched_tenant_before_any_query(self):
        calls = (
            ("spend_this_month_usd", lambda c: S.spend_this_month_usd(
                c, tenant_id=TENANT_A, now=FIXED_NOW)),
            ("spend_ceiling_reached", lambda c: S.spend_ceiling_reached(
                c, tenant_id=TENANT_A, now=FIXED_NOW)),
            ("_priced_spend", lambda c: S._priced_spend(
                c, TENANT_A, MONTH_START, MONTH_NEXT, 3.0, 15.0)),
        )
        for name, fn in calls:
            for ceiling_row in (("200", "3.0", "15.0"), None):
                with self.subTest(fn=name, ceiling_present=ceiling_row is not None):
                    conn = _SpyConn(
                        session_tenant=TENANT_B, ceiling_row=ceiling_row)
                    with self.assertRaises(ValueError) as caught:
                        fn(conn)
                    self.assertIn("different campus", str(caught.exception))
                    self.assertEqual(
                        [sql for sql, _ in conn.queries],
                        ["SELECT spine.current_tenant()"],
                        f"{name} queried tables despite mismatched tenant")

    def test_all_three_refuse_unreadable_tenant_guc_before_any_query(self):
        calls = (
            ("spend_this_month_usd", lambda c: S.spend_this_month_usd(
                c, tenant_id=TENANT_A, now=FIXED_NOW)),
            ("spend_ceiling_reached", lambda c: S.spend_ceiling_reached(
                c, tenant_id=TENANT_A, now=FIXED_NOW)),
            ("_priced_spend", lambda c: S._priced_spend(
                c, TENANT_A, MONTH_START, MONTH_NEXT, 3.0, 15.0)),
        )
        for name, fn in calls:
            with self.subTest(fn=name):
                conn = _SpyConn(
                    session_tenant=None,
                    current_tenant_error=RuntimeError("bad uuid syntax"))
                with self.assertRaises(ValueError) as caught:
                    fn(conn)
                self.assertIn("app.tenant_id", str(caught.exception))
                self.assertEqual(
                    [sql for sql, _ in conn.queries],
                    ["SELECT spine.current_tenant()"])

    def test_matching_tenant_and_canonical_uuid_return_measured_values(self):
        for passed_id in (UPPER_TENANT, uuid.UUID(UPPER_TENANT)):
            with self.subTest(passed_type=type(passed_id).__name__):
                c1 = _SpyConn(
                    session_tenant=UPPER_TENANT.lower(), spend_usd=300.0)
                self.assertEqual(
                    S.spend_this_month_usd(c1, tenant_id=passed_id, now=FIXED_NOW),
                    300.0)
                self.assertEqual(
                    c1.queries[0][0], "SELECT spine.current_tenant()",
                    "tenancy guard must run BEFORE send_policy and ai_runs")

                c2 = _SpyConn(
                    session_tenant=UPPER_TENANT.lower(), spend_usd=300.0)
                self.assertTrue(
                    S.spend_ceiling_reached(c2, tenant_id=passed_id, now=FIXED_NOW))
                self.assertEqual(
                    c2.queries[0][0], "SELECT spine.current_tenant()")

                c3 = _SpyConn(
                    session_tenant=UPPER_TENANT.lower(), spend_usd=300.0)
                self.assertEqual(
                    S._priced_spend(
                        c3, passed_id, MONTH_START, MONTH_NEXT, 3.0, 15.0),
                    300.0)
                self.assertEqual(
                    c3.queries[0][0], "SELECT spine.current_tenant()")

        # Missing ceiling row with MATCHING tenant still returns 0.0 / False
        c_none_usd = _SpyConn(session_tenant=TENANT_A, ceiling_row=None)
        self.assertEqual(
            S.spend_this_month_usd(c_none_usd, tenant_id=TENANT_A, now=FIXED_NOW),
            0.0)
        self.assertEqual(
            c_none_usd.queries[0][0], "SELECT spine.current_tenant()")

        c_none_ceil = _SpyConn(session_tenant=TENANT_A, ceiling_row=None)
        self.assertFalse(
            S.spend_ceiling_reached(c_none_ceil, tenant_id=TENANT_A, now=FIXED_NOW))
        self.assertEqual(
            c_none_ceil.queries[0][0], "SELECT spine.current_tenant()")

        # Boundary checks: under vs exact wall
        c_under = _SpyConn(session_tenant=TENANT_A, spend_usd=199.99)
        self.assertFalse(
            S.spend_ceiling_reached(c_under, tenant_id=TENANT_A, now=FIXED_NOW))
        c_at = _SpyConn(session_tenant=TENANT_A, spend_usd=200.0)
        self.assertTrue(
            S.spend_ceiling_reached(c_at, tenant_id=TENANT_A, now=FIXED_NOW))


class SpendTenancyGuardLivePgTest(unittest.TestCase):
    """Live PG18 witnesses proving both failure modes of #2286 are closed:
      - FORCE RLS under `spine_app` (`NOSUPERUSER NOBYPASSRLS`) never fails
        open to $0.00 / False on unset or mismatched `app.tenant_id`.
      - `BYPASSRLS` owner connection never leaks Tenant A's spend when bound
        to Tenant B or unset.
      - Both `autocommit=True` (IDLE) and open `INTRANS` transactions work."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.owner = psycopg.connect(db_util.DSN, autocommit=True)
        cls.tenant_a = str(uuid.uuid4())
        cls.tenant_b = str(uuid.uuid4())
        with cls.owner.cursor() as cur:
            for tid, slug, label in (
                (cls.tenant_a, f"spend-a-{cls.tenant_a[:8]}", "Spend Campus A (synthetic)"),
                (cls.tenant_b, f"spend-b-{cls.tenant_b[:8]}", "Spend Campus B (synthetic)"),
            ):
                cur.execute(
                    "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                    "synthetic) VALUES (%s, %s, %s, true)",
                    (tid, slug, label))
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (cls.tenant_a,))
            cur.execute(
                "INSERT INTO spine.cards (tenant_id) VALUES (%s) "
                "RETURNING card_id", (cls.tenant_a,))
            card_id = str(cur.fetchone()[0])
            # 20 MTok out @ seeded $15/MTok = $300.00 (> $200/mo ceiling).
            cur.execute(
                "INSERT INTO spine.ai_runs (tenant_id, card_id, step, "
                "model_id, model_version, prompt_hash, input_refs, output, "
                "tokens_in, tokens_out, created_at) VALUES "
                "(%s, %s, 'u1', 'fictional-model', 'v1', %s, '[]', '{}', "
                "0, 20000000, %s)",
                (cls.tenant_a, card_id, b"\x00", FIXED_NOW))

    @classmethod
    def tearDownClass(cls):
        cls.owner.close()
        db_util.stop_db()

    def test_force_rls_spine_app_unset_or_mismatched_refuses_never_fails_open(self):
        with psycopg.connect(db_util.DSN, autocommit=True) as app_conn:
            with app_conn.cursor() as cur:
                cur.execute("SET ROLE spine_app")
                cur.execute(
                    "SELECT current_user, rolsuper, rolbypassrls "
                    "FROM pg_roles WHERE rolname = current_user")
                role, is_super, is_bypass = cur.fetchone()
                self.assertEqual(role, "spine_app")
                self.assertFalse(is_super)
                self.assertFalse(is_bypass)
                # Direct measurement of the FORCE-RLS hole: raw aggregate
                # returns 0 with unset GUC and 20_000_000 with TENANT_A.
                cur.execute("SELECT set_config('app.tenant_id', '', false)")
                cur.execute(
                    "SELECT coalesce(sum(tokens_out), 0) FROM spine.ai_runs "
                    "WHERE tenant_id = %s", (self.tenant_a,))
                self.assertEqual(
                    cur.fetchone()[0], 0,
                    "FORCE RLS did not hide ai_runs when app.tenant_id is unset")

            # Unset app.tenant_id -> ALL THREE refuse loudly (never 0.0 / False)
            with self.assertRaises(ValueError) as e_usd:
                S.spend_this_month_usd(
                    app_conn, tenant_id=self.tenant_a, now=FIXED_NOW)
            self.assertIn("app.tenant_id", str(e_usd.exception))
            with self.assertRaises(ValueError) as e_ceil:
                S.spend_ceiling_reached(
                    app_conn, tenant_id=self.tenant_a, now=FIXED_NOW)
            self.assertIn("app.tenant_id", str(e_ceil.exception))
            with self.assertRaises(ValueError) as e_priv:
                S._priced_spend(
                    app_conn, self.tenant_a, MONTH_START, MONTH_NEXT, 3.0, 15.0)
            self.assertIn("app.tenant_id", str(e_priv.exception))

            # Mismatched app.tenant_id = TENANT_B -> ALL THREE refuse loudly
            with app_conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (self.tenant_b,))
            for fn in (
                lambda: S.spend_this_month_usd(
                    app_conn, tenant_id=self.tenant_a, now=FIXED_NOW),
                lambda: S.spend_ceiling_reached(
                    app_conn, tenant_id=self.tenant_a, now=FIXED_NOW),
                lambda: S._priced_spend(
                    app_conn, self.tenant_a, MONTH_START, MONTH_NEXT, 3.0, 15.0),
            ):
                with self.assertRaises(ValueError) as caught:
                    fn()
                self.assertIn("different campus", str(caught.exception))

            # Matching TENANT_B (zero spend) -> 0.0 and False
            self.assertAlmostEqual(
                S.spend_this_month_usd(
                    app_conn, tenant_id=self.tenant_b, now=FIXED_NOW),
                0.0, places=6)
            self.assertFalse(
                S.spend_ceiling_reached(
                    app_conn, tenant_id=self.tenant_b, now=FIXED_NOW))

            # Matching TENANT_A -> $300.00 and True
            with app_conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (self.tenant_a,))
            self.assertAlmostEqual(
                S.spend_this_month_usd(
                    app_conn, tenant_id=self.tenant_a, now=FIXED_NOW),
                300.0, places=6)
            self.assertTrue(
                S.spend_ceiling_reached(
                    app_conn, tenant_id=self.tenant_a, now=FIXED_NOW))
            self.assertAlmostEqual(
                S._priced_spend(
                    app_conn, self.tenant_a, MONTH_START, MONTH_NEXT, 3.0, 15.0),
                300.0, places=6)

    def test_bypassrls_owner_refuses_cross_tenant_or_unset_never_leaks(self):
        with self.owner.cursor() as cur:
            cur.execute(
                "SELECT rolsuper FROM pg_roles WHERE rolname = current_user")
            self.assertTrue(
                cur.fetchone()[0],
                "owner connection must bypass RLS to witness the BYPASSRLS leg")

            # Bound to TENANT_B -> requesting TENANT_A must refuse on ALL THREE
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (self.tenant_b,))
        for fn in (
            lambda: S.spend_this_month_usd(
                self.owner, tenant_id=self.tenant_a, now=FIXED_NOW),
            lambda: S.spend_ceiling_reached(
                self.owner, tenant_id=self.tenant_a, now=FIXED_NOW),
            lambda: S._priced_spend(
                self.owner, self.tenant_a, MONTH_START, MONTH_NEXT, 3.0, 15.0),
        ):
            with self.assertRaises(ValueError) as caught:
                fn()
            self.assertIn("different campus", str(caught.exception))

        # Unset app.tenant_id -> requesting TENANT_A must refuse on ALL THREE
        with self.owner.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', '', false)")
        for fn in (
            lambda: S.spend_this_month_usd(
                self.owner, tenant_id=self.tenant_a, now=FIXED_NOW),
            lambda: S.spend_ceiling_reached(
                self.owner, tenant_id=self.tenant_a, now=FIXED_NOW),
            lambda: S._priced_spend(
                self.owner, self.tenant_a, MONTH_START, MONTH_NEXT, 3.0, 15.0),
        ):
            with self.assertRaises(ValueError) as caught:
                fn()
            self.assertIn("app.tenant_id", str(caught.exception))

        # Bound to TENANT_A -> returns $300.00 and True
        with self.owner.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (self.tenant_a,))
        self.assertAlmostEqual(
            S.spend_this_month_usd(
                self.owner, tenant_id=self.tenant_a, now=FIXED_NOW),
            300.0, places=6)
        self.assertTrue(
            S.spend_ceiling_reached(
                self.owner, tenant_id=self.tenant_a, now=FIXED_NOW))

    def test_works_cleanly_in_open_intrans_transactions_and_when_ceiling_absent(self):
        # Open INTRANS under restricted spine_app
        with psycopg.connect(db_util.DSN, autocommit=False) as tx_conn:
            try:
                with tx_conn.cursor() as cur:
                    cur.execute("SET LOCAL ROLE spine_app")
                    cur.execute(
                        "SELECT set_config('app.tenant_id', %s, true)",
                        (self.tenant_a,))
                self.assertEqual(
                    tx_conn.info.transaction_status, TransactionStatus.INTRANS)
                self.assertAlmostEqual(
                    S.spend_this_month_usd(
                        tx_conn, tenant_id=self.tenant_a, now=FIXED_NOW),
                    300.0, places=6)
                self.assertTrue(
                    S.spend_ceiling_reached(
                        tx_conn, tenant_id=self.tenant_a, now=FIXED_NOW))
                self.assertAlmostEqual(
                    S._priced_spend(
                        tx_conn, self.tenant_a, MONTH_START, MONTH_NEXT,
                        3.0, 15.0),
                    300.0, places=6)
                self.assertEqual(
                    tx_conn.info.transaction_status, TransactionStatus.INTRANS)
            finally:
                tx_conn.rollback()

        # Rolled-back missing ceiling row: unset tenant MUST still raise
        # ValueError (guard runs BEFORE _ceiling), matching tenant returns 0.0/False
        with psycopg.connect(db_util.DSN, autocommit=False) as tx_owner:
            try:
                with tx_owner.cursor() as cur:
                    cur.execute(
                        "DELETE FROM spine.send_policy "
                        "WHERE policy_key = 'ai_spend_ceiling'")
                    cur.execute("SELECT set_config('app.tenant_id', '', true)")
                with self.assertRaises(ValueError) as e_usd:
                    S.spend_this_month_usd(
                        tx_owner, tenant_id=self.tenant_a, now=FIXED_NOW)
                self.assertIn("app.tenant_id", str(e_usd.exception))
                with self.assertRaises(ValueError) as e_ceil:
                    S.spend_ceiling_reached(
                        tx_owner, tenant_id=self.tenant_a, now=FIXED_NOW)
                self.assertIn("app.tenant_id", str(e_ceil.exception))

                with tx_owner.cursor() as cur:
                    cur.execute(
                        "SELECT set_config('app.tenant_id', %s, true)",
                        (self.tenant_a,))
                self.assertEqual(
                    S.spend_this_month_usd(
                        tx_owner, tenant_id=self.tenant_a, now=FIXED_NOW),
                    0.0)
                self.assertFalse(
                    S.spend_ceiling_reached(
                        tx_owner, tenant_id=self.tenant_a, now=FIXED_NOW))
            finally:
                tx_owner.rollback()


if __name__ == "__main__":
    unittest.main()
