"""Issue #2174 (Floor-2 P0): `spine.send_freeze_episodes` global rows (`tenant_id IS NULL`)
may not be forged by `spine_app` (or any non-superuser, non-owner role).

`0083` added `global_episodes_visible` (`FOR ALL USING (tenant_id IS NULL) WITH CHECK
(tenant_id IS NULL)`) on `spine.send_freeze_episodes`, pinned verbatim by
`db/apply_harness.py` (`FLOOR-TEST`). Because `WITH CHECK (tenant_id IS NULL)` is a write
grant, any `spine_app` session — with or without `app.tenant_id` — could forge permanent
global freeze episodes and write cross-tenant covert messages into the global history.

This Option B slice (`0159_send_freeze_global_rls.sql`) seals the write path strictly
inside `PRODUCT` + `TEST` (leaving `db/apply_harness.py` untouched) via an `ENABLE ALWAYS`
`BEFORE INSERT` trigger (`SECURITY INVOKER`, pinned `SET search_path = pg_catalog, pg_temp`)
that refuses any `tenant_id IS NULL` or `scope = 'global'` insert unless `current_user` is
a superuser or the table owner of `spine.send_freeze_episodes` (`ERRCODE = '42501'`).

FAILURE MODES / KILL TABLE:
  K1  `spine_app` with NO `app.tenant_id` inserts `(scope='global', tenant_id=NULL)` ->
      must raise `InsufficientPrivilege` (42501) and leave zero forged rows. Also verifies
      `spine_app` assuming `spine_console_reader` (0158) cannot insert global rows.
  K2  `spine_app` with a valid `app.tenant_id` inserts `(scope='global', tenant_id=NULL)`,
      `(scope='global', tenant_id=<tenant>)`, or `(scope='tenant', tenant_id=NULL)` ->
      must raise `InsufficientPrivilege` (42501) and leave zero forged rows.
  K3  `spine_app` attempts an indirect global freeze flip via bare SQL
      `UPDATE spine.send_policy ... WHERE policy_key = 'global_send_freeze'` -> the
      0083 AFTER UPDATE trigger writes a global episode as `spine_app` (SECURITY INVOKER)
      and must fail with 42501 from 0159's trigger, rolling back the flip and leaving zero
      forged episodes; Python `set_freeze(..., tenant_id=None)` also refuses early with
      `PermissionError` (0157 defense-in-depth).
  K4  `session_replication_role = replica` + `SET LOCAL ROLE spine_app` -> trigger is
      `ENABLE ALWAYS` (`tgenabled = 'A'`) so replica mode cannot bypass it.
  K5  `spine_app` attempts `UPDATE` or `DELETE` on an existing global episode, or attempts
      to promote its own tenant episode to `(scope='global', tenant_id=NULL)` via `UPDATE`
      -> refused (`a freeze episode is history` / `permission denied`).
  K6  Positive discriminators: `spine_app` (with and without `app.tenant_id`) CAN still
      `SELECT` existing global episodes; `spine_app` CAN still throw and lift its own
      campus freeze (`tenant_id = app.tenant_id`) while cross-tenant reads/writes stay
      isolated; table owner / superuser (`postgres`) CAN still write global episodes.
"""
from __future__ import annotations

import pathlib
import re
import sys
import tomllib
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests.sqltext import strip_comments  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[3]
MIGRATIONS_DIR = REPO / "db" / "migrations"
MIGRATION_STEM = "send_freeze_global_rls"
TRIGGER_NAME = "freeze_episodes_global_requires_owner"
FUNCTION_NAME = "freeze_episodes_global_requires_owner"

# Fictional test campuses (never collide with 0001's Meridian Ridge seed).
TENANT_A = "00000000-0000-4000-8000-0000000000c1"
TENANT_B = "00000000-0000-4000-8000-0000000000c2"


def _find_migration() -> pathlib.Path:
    matches = sorted(MIGRATIONS_DIR.glob(f"[0-9][0-9][0-9][0-9]_{MIGRATION_STEM}.sql"))
    if len(matches) != 1:
        raise AssertionError(
            f"expected exactly one *_{MIGRATION_STEM}.sql migration, found "
            f"{[p.name for p in matches]}"
        )
    return matches[0]


class TestSendFreeze2174Contract(unittest.TestCase):
    """Zero-DB contract witnesses for the #2174 Option B migration and ledger."""

    def test_migration_and_ledger_exist_and_align(self):
        mig = _find_migration()
        version = mig.name.split("_", 1)[0]
        self.assertEqual(version, "0159")
        ledger = mig.with_suffix(".ledger.toml")
        self.assertTrue(
            ledger.is_file(),
            f"missing migration ledger {ledger.name} required above FROZEN_THROUGH",
        )

        sql_raw = mig.read_text(encoding="utf-8")
        sql = strip_comments(sql_raw)
        self.assertIn("INSERT INTO spine.schema_migrations", sql)
        self.assertIn(f"'{version}'", sql)

        ledger_text = ledger.read_text(encoding="utf-8")
        ledger_data = tomllib.loads(ledger_text)
        self.assertEqual(ledger_data.get("weakenings"), [])
        self.assertEqual(ledger_data.get("always_triggers"), 1)
        self.assertEqual(ledger_data.get("enable_rls", 0), 0)
        # No phantom named="..." probe citations in ledger comments.
        self.assertEqual(
            re.findall(r'named=["\']([^"\']+)["\']', ledger_text),
            [],
            "Option B ledger must not cite non-existent apply_harness named= probes",
        )

    def test_trigger_sql_security_invariants(self):
        mig = _find_migration()
        sql = strip_comments(mig.read_text(encoding="utf-8"))

        # Must be SECURITY INVOKER (db/apply_harness.py forbids SECURITY DEFINER),
        # pinned search_path, explicit pg_catalog lookups, fail-closed COALESCE,
        # ERRCODE 42501, and ENABLE ALWAYS TRIGGER.
        self.assertRegex(
            sql,
            rf"CREATE\s+FUNCTION\s+spine\.{FUNCTION_NAME}\s*\(\s*\)\s+RETURNS\s+trigger",
        )
        self.assertRegex(sql, r"SECURITY\s+INVOKER")
        self.assertNotRegex(sql, r"SECURITY\s+DEFINER")
        self.assertRegex(sql, r"SET\s+search_path\s*=\s*pg_catalog\s*,\s*pg_temp")
        self.assertIn("pg_catalog.pg_roles", sql)
        self.assertIn("pg_catalog.pg_class", sql)
        self.assertIn("pg_catalog.pg_namespace", sql)
        self.assertIn("42501", sql)
        self.assertRegex(
            sql,
            rf"CREATE\s+TRIGGER\s+{TRIGGER_NAME}\s+BEFORE\s+INSERT\s+"
            rf"ON\s+spine\.send_freeze_episodes\s+FOR\s+EACH\s+ROW\s+"
            rf"EXECUTE\s+FUNCTION\s+spine\.{FUNCTION_NAME}\s*\(\s*\)",
        )
        self.assertRegex(
            sql,
            rf"ALTER\s+TABLE\s+spine\.send_freeze_episodes\s+"
            rf"ENABLE\s+ALWAYS\s+TRIGGER\s+{TRIGGER_NAME}",
        )

        # Pitfalls explicitly forbidden:
        # 1. pg_has_role(..., 'spine_app', ...) is TRUE for superusers.
        self.assertNotIn("pg_has_role", sql.lower())
        # 2. SELECT ... INTO trips test_migrations._SELECT_INTO.
        self.assertNotRegex(sql, r"\bSELECT\b[^;]*\bINTO\s+[a-z_\"]")
        # 3. Option B leaves global_episodes_visible policy untouched (no DROP/ALTER POLICY).
        self.assertNotRegex(sql, r"(?:DROP|ALTER)\s+POLICY")

    def test_0083_and_apply_harness_pins_remain_untouched(self):
        mig_0083 = MIGRATIONS_DIR / "0083_the_gravest_switch_learns_who_and_why.sql"
        text_0083 = strip_comments(mig_0083.read_text(encoding="utf-8"))
        self.assertIn(
            "CREATE POLICY global_episodes_visible ON spine.send_freeze_episodes",
            text_0083,
        )
        harness = (REPO / "db" / "apply_harness.py").read_text(encoding="utf-8")
        self.assertIn('GLOBAL_EPISODE_POLICY = ("spine.send_freeze_episodes",', harness)
        self.assertIn('GLOBAL_EPISODE_QUAL = "(tenant_id IS NULL)"', harness)


class TestSendFreeze2174LivePG(unittest.TestCase):
    """Live PG18 witnesses driving `spine.send_freeze_episodes` under `spine_app`
    (NOSUPERUSER NOBYPASSRLS) and `postgres` (table owner / superuser)."""

    @classmethod
    def setUpClass(cls):
        import psycopg
        from packages.spine.tests import db_util

        cls.psycopg = psycopg
        cls.db_util = db_util
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            for tid, slug, name in (
                (TENANT_A, "fictional-2174-alpha", "Fictional Alpha College"),
                (TENANT_B, "fictional-2174-beta", "Fictional Beta College"),
            ):
                cur.execute(
                    "INSERT INTO spine.tenants (tenant_id, slug, display_name) "
                    "VALUES (%s, %s, %s) ON CONFLICT (tenant_id) DO NOTHING",
                    (tid, slug, name),
                )

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        cls.db_util.stop_db()

    def _seat_global(self, frozen: bool) -> None:
        from packages.spine.notify.freeze import set_freeze

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT COALESCE((SELECT (value->>'frozen')::boolean "
                "FROM spine.send_policy WHERE policy_key = 'global_send_freeze'), true)"
            )
            if cur.fetchone()[0] is frozen:
                return
        set_freeze(
            self.conn,
            actor_ref="fictional-owner-seat",
            reason="seat global switch for 2174 witness",
            frozen=frozen,
            tenant_id=None,
        )

    def test_K1_spine_app_no_tenant_insert_null_is_refused(self):
        with self.psycopg.connect(self.db_util.DSN) as conn:
            with conn.cursor() as cur:
                cur.execute("SET LOCAL ROLE spine_app")
                cur.execute("SELECT set_config('app.tenant_id', '', true)")
                with self.assertRaises(self.psycopg.errors.InsufficientPrivilege) as ctx:
                    with conn.transaction():
                        cur.execute(
                            "INSERT INTO spine.send_freeze_episodes "
                            "(scope, tenant_id, action, actor_ref, reason) VALUES "
                            "('global', NULL, 'frozen', 'fictional-forger', "
                            "'forged global freeze without tenant')"
                        )
                self.assertEqual(ctx.exception.sqlstate, "42501")
                self.assertIn("global send_freeze_episodes rows", str(ctx.exception))

                # 0158 interaction: spine_app assuming spine_console_reader is also refused.
                with conn.transaction(force_rollback=True):
                    cur.execute("SET LOCAL ROLE spine_console_reader")
                    with self.assertRaises(self.psycopg.errors.InsufficientPrivilege) as ctx:
                        with conn.transaction():
                            cur.execute(
                                "INSERT INTO spine.send_freeze_episodes "
                                "(scope, tenant_id, action, actor_ref, reason) VALUES "
                                "('global', NULL, 'frozen', 'fictional-forger', "
                                "'forged global freeze via console reader')"
                            )
                self.assertEqual(ctx.exception.sqlstate, "42501")
                self.assertIn("send_freeze_episodes", str(ctx.exception))
            conn.rollback()

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.send_freeze_episodes "
                "WHERE actor_ref = 'fictional-forger'"
            )
            self.assertEqual(cur.fetchone()[0], 0)

    def test_K2_spine_app_tenant_bound_insert_global_is_refused(self):
        with self.psycopg.connect(self.db_util.DSN) as conn:
            with conn.cursor() as cur:
                cur.execute("SET LOCAL ROLE spine_app")
                cur.execute("SELECT set_config('app.tenant_id', %s, true)", (TENANT_A,))
                # Case 2a: tenant_id IS NULL with valid app.tenant_id set
                with self.assertRaises(self.psycopg.errors.InsufficientPrivilege) as ctx:
                    with conn.transaction():
                        cur.execute(
                            "INSERT INTO spine.send_freeze_episodes "
                            "(scope, tenant_id, action, actor_ref, reason) VALUES "
                            "('global', NULL, 'frozen', 'fictional-forger-tenant', "
                            "'forged global freeze with tenant context')"
                        )
                self.assertEqual(ctx.exception.sqlstate, "42501")
                self.assertIn("global send_freeze_episodes rows", str(ctx.exception))

                # Case 2b: scope = 'global' carrying a tenant_id is also refused by trigger
                with self.assertRaises(self.psycopg.errors.InsufficientPrivilege) as ctx:
                    with conn.transaction():
                        cur.execute(
                            "INSERT INTO spine.send_freeze_episodes "
                            "(scope, tenant_id, action, actor_ref, reason) VALUES "
                            "('global', %s, 'frozen', 'fictional-forger-scope', "
                            "'forged global scope with tenant id')",
                            (TENANT_A,),
                        )
                self.assertEqual(ctx.exception.sqlstate, "42501")
                self.assertIn("global send_freeze_episodes rows", str(ctx.exception))

                # Case 2c: scope = 'tenant' with tenant_id IS NULL is also refused by trigger
                with self.assertRaises(self.psycopg.errors.InsufficientPrivilege) as ctx:
                    with conn.transaction():
                        cur.execute(
                            "INSERT INTO spine.send_freeze_episodes "
                            "(scope, tenant_id, action, actor_ref, reason) VALUES "
                            "('tenant', NULL, 'frozen', 'fictional-forger-null', "
                            "'forged null tenant with tenant scope')"
                        )
                self.assertEqual(ctx.exception.sqlstate, "42501")
                self.assertIn("global send_freeze_episodes rows", str(ctx.exception))
            conn.rollback()

    def test_K3_spine_app_indirect_global_send_policy_flip_is_refused(self):
        from packages.spine.notify.freeze import set_freeze

        self._seat_global(False)

        # K3a (DB-level indirect path): bare SQL UPDATE on spine.send_policy under
        # spine_app fires 0083's AFTER UPDATE trigger as SECURITY INVOKER, which inserts
        # a global episode and must be refused by 0159's trigger with SQLSTATE 42501,
        # rolling back the send_policy update atomically.
        with self.psycopg.connect(self.db_util.DSN) as conn:
            with conn.cursor() as cur:
                cur.execute("SET LOCAL ROLE spine_app")
                cur.execute("SELECT set_config('app.tenant_id', %s, true)", (TENANT_A,))
                cur.execute(
                    "SELECT set_config('app.freeze_actor', %s, true), "
                    "set_config('app.freeze_reason', %s, true)",
                    ("fictional-rogue-campus", "attempted global freeze via send_policy"),
                )
                with self.assertRaises(self.psycopg.errors.InsufficientPrivilege) as ctx:
                    cur.execute(
                        "UPDATE spine.send_policy SET value = %s "
                        "WHERE policy_key = 'global_send_freeze'",
                        ('{"frozen": true}',),
                    )
                self.assertEqual(ctx.exception.sqlstate, "42501")
                self.assertIn("global send_freeze_episodes rows", str(ctx.exception))
            conn.rollback()

        # K3b (Python defense-in-depth from 0157): set_freeze(tenant_id=None) under
        # spine_app refuses early with PermissionError before touching SQL.
        with self.psycopg.connect(self.db_util.DSN) as conn:
            with conn.cursor() as cur:
                cur.execute("SET LOCAL ROLE spine_app")
                cur.execute("SELECT set_config('app.tenant_id', %s, true)", (TENANT_A,))
            with self.assertRaises(PermissionError):
                set_freeze(
                    conn,
                    actor_ref="fictional-rogue-campus",
                    reason="attempted global freeze via set_freeze",
                    frozen=True,
                    tenant_id=None,
                )
            conn.rollback()

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT (value->>'frozen')::boolean FROM spine.send_policy "
                "WHERE policy_key = 'global_send_freeze'"
            )
            self.assertIs(cur.fetchone()[0], False)
            cur.execute(
                "SELECT count(*) FROM spine.send_freeze_episodes "
                "WHERE actor_ref = 'fictional-rogue-campus'"
            )
            self.assertEqual(cur.fetchone()[0], 0)

    def test_K4_trigger_is_enable_always_and_survives_replica_mode(self):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT t.tgenabled, p.prosecdef, p.proconfig "
                "FROM pg_catalog.pg_trigger t "
                "JOIN pg_catalog.pg_class c ON c.oid = t.tgrelid "
                "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
                "JOIN pg_catalog.pg_proc p ON p.oid = t.tgfoid "
                "WHERE n.nspname = 'spine' AND c.relname = 'send_freeze_episodes' "
                "AND t.tgname = %s",
                (TRIGGER_NAME,),
            )
            row = cur.fetchone()
        self.assertIsNotNone(row, f"trigger {TRIGGER_NAME} not found on catalog")
        tgenabled, prosecdef, proconfig = row
        self.assertEqual(tgenabled, "A", "trigger must be ENABLE ALWAYS ('A')")
        self.assertIs(prosecdef, False, "trigger function must be SECURITY INVOKER")
        self.assertIn("search_path=pg_catalog, pg_temp", proconfig or [])

        # Live replica-mode probe: superuser flips replication role to replica,
        # then assumes spine_app — ENABLE ALWAYS trigger must STILL refuse.
        with self.psycopg.connect(self.db_util.DSN) as conn:
            with conn.cursor() as cur:
                cur.execute("SET LOCAL session_replication_role = replica")
                cur.execute("SET LOCAL ROLE spine_app")
                cur.execute("SELECT set_config('app.tenant_id', '', true)")
                with self.assertRaises(self.psycopg.errors.InsufficientPrivilege) as ctx:
                    cur.execute(
                        "INSERT INTO spine.send_freeze_episodes "
                        "(scope, tenant_id, action, actor_ref, reason) VALUES "
                        "('global', NULL, 'frozen', 'fictional-replica-bypass', "
                        "'attempted replica bypass')"
                    )
                self.assertEqual(ctx.exception.sqlstate, "42501")
                self.assertIn("global send_freeze_episodes rows", str(ctx.exception))
            conn.rollback()

    def test_K5_and_K6_global_select_update_delete_and_owner_and_campus_paths(self):
        from packages.spine.notify.freeze import set_freeze

        # Positive: owner/superuser throws and lifts global freeze -> episodes written.
        self._seat_global(False)
        set_freeze(
            self.conn,
            actor_ref="fictional-platform-ops",
            reason="2174 witness: global throw",
            frozen=True,
            tenant_id=None,
        )
        set_freeze(
            self.conn,
            actor_ref="fictional-platform-ops",
            reason="2174 witness: global lift",
            frozen=False,
            tenant_id=None,
        )

        # Positive: owner/superuser direct global INSERT works (rolled back).
        with self.psycopg.connect(self.db_util.DSN) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.send_freeze_episodes "
                    "(scope, tenant_id, action, actor_ref, reason) VALUES "
                    "('global', NULL, 'frozen', 'fictional-owner-direct', "
                    "'owner direct witness')"
                )
            conn.rollback()

        # Positive: spine_app CAN SELECT existing global episodes both with and
        # without app.tenant_id; UPDATE and DELETE on global episodes stay refused.
        for tenant_ctx in ("", TENANT_A):
            with self.psycopg.connect(self.db_util.DSN) as conn:
                with conn.cursor() as cur:
                    cur.execute("SET LOCAL ROLE spine_app")
                    cur.execute("SELECT set_config('app.tenant_id', %s, true)", (tenant_ctx,))
                    cur.execute(
                        "SELECT action FROM spine.send_freeze_episodes "
                        "WHERE scope = 'global' AND actor_ref = 'fictional-platform-ops' "
                        "ORDER BY at, episode_seq"
                    )
                    actions = [r[0] for r in cur.fetchall()]
                    self.assertIn("frozen", actions)
                    self.assertIn("unfrozen", actions)

                    with self.assertRaises(self.psycopg.errors.RaiseException) as ctx:
                        with conn.transaction():
                            cur.execute(
                                "UPDATE spine.send_freeze_episodes SET reason = 'tampered' "
                                "WHERE scope = 'global' AND actor_ref = 'fictional-platform-ops'"
                            )
                    self.assertIn("a freeze episode is history", str(ctx.exception))

                    with self.assertRaises(self.psycopg.errors.InsufficientPrivilege):
                        with conn.transaction():
                            cur.execute(
                                "DELETE FROM spine.send_freeze_episodes "
                                "WHERE scope = 'global' AND actor_ref = 'fictional-platform-ops'"
                            )
                conn.rollback()

        # Positive: spine_app CAN throw & lift its OWN campus freeze, cannot promote its
        # own tenant episode to global via UPDATE, and cross-tenant isolation remains enforced.
        with self.psycopg.connect(self.db_util.DSN) as conn:
            with conn.cursor() as cur:
                cur.execute("SET LOCAL ROLE spine_app")
                cur.execute("SELECT set_config('app.tenant_id', %s, true)", (TENANT_A,))
            set_freeze(
                conn,
                actor_ref="fictional-campus-lead",
                reason="2174 campus throw",
                frozen=True,
                tenant_id=TENANT_A,
            )
            set_freeze(
                conn,
                actor_ref="fictional-campus-lead",
                reason="2174 campus lift",
                frozen=False,
                tenant_id=TENANT_A,
            )
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT action, tenant_id::text FROM spine.send_freeze_episodes "
                    "WHERE scope = 'tenant' AND actor_ref = 'fictional-campus-lead' "
                    "ORDER BY at, episode_seq"
                )
                self.assertEqual(
                    cur.fetchall(),
                    [("frozen", TENANT_A), ("unfrozen", TENANT_A)],
                )

                # K5b: spine_app cannot INSERT a tenant row then UPDATE tenant_id = NULL
                # to forge a global freeze episode (0083's ENABLE ALWAYS history trigger).
                with self.assertRaises(self.psycopg.errors.RaiseException) as ctx:
                    with conn.transaction():
                        cur.execute(
                            "UPDATE spine.send_freeze_episodes "
                            "SET scope = 'global', tenant_id = NULL "
                            "WHERE scope = 'tenant' AND actor_ref = 'fictional-campus-lead'"
                        )
                self.assertIn("a freeze episode is history", str(ctx.exception))

                # Switch context to TENANT_B: cannot see TENANT_A's episodes and cannot
                # insert an episode for TENANT_A.
                cur.execute("SELECT set_config('app.tenant_id', %s, true)", (TENANT_B,))
                cur.execute(
                    "SELECT count(*) FROM spine.send_freeze_episodes "
                    "WHERE scope = 'tenant' AND actor_ref = 'fictional-campus-lead'"
                )
                self.assertEqual(cur.fetchone()[0], 0)
                with self.assertRaises(self.psycopg.errors.InsufficientPrivilege) as ctx:
                    with conn.transaction():
                        cur.execute(
                            "INSERT INTO spine.send_freeze_episodes "
                            "(scope, tenant_id, action, actor_ref, reason) VALUES "
                            "('tenant', %s, 'frozen', 'fictional-cross-tenant', "
                            "'cross-tenant write attempt')",
                            (TENANT_A,),
                        )
                self.assertIn("row-level security policy", str(ctx.exception))
            conn.rollback()


if __name__ == "__main__":
    unittest.main()
