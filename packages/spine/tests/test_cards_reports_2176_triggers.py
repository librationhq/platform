"""Issue #2176: DB-level monotonicity and shield triggers on spine.reports and spine.cards.

Before migration 0153, `spine.reports` had zero triggers and `spine.cards` had
zero `BEFORE UPDATE` triggers while `spine_app` held blanket `UPDATE` across
`spine.*` (0116). That left three Floor-2 [P0] gaps open under `spine_app`:
  1. Downgrading `spine.reports.shield_level` from `'elevated'` back to
     `'default'` (or rewriting report text/metadata/card_id), stripping W6-3
     reporter shielding.
  2. Erasing (`NULL`, `'{}'`) or shrinking `spine.cards.implicated_refs`,
     stripping W6-3 existence-scoping in `console.queue`.
  3. Corrupting emergency overlay, resolve/protect tracks, terminal base
     phases, `prior_terminal`, or card identity/birth-clock columns outside
     the statespec's lawful transitions.

This module provides:
  - `TestMigration0153Contract`: zero-DB static contract tests over `0153` and
    its sibling `.ledger.toml` (fail-first witness before `0153` exists).
  - `TestCardsReportsMonotonicTriggersLive`: live PG18 behavioural witnesses
    driving `spine_app` (including under `session_replication_role = replica`)
    and `postgres` against real rows, verifying every illegal mutation is
    refused by constraint name and every legitimate transition succeeds.
"""
from __future__ import annotations

import pathlib
import re
import sys
import tomllib
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.statespec.model import (  # noqa: E402
    INITIAL, actions, enabled,
)
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.sqltext import strip_comments  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[3]
MIG_SQL = REPO / "db/migrations/0153_cards_reports_monotonic_triggers.sql"
MIG_LEDGER = REPO / "db/migrations/0153_cards_reports_monotonic_triggers.ledger.toml"

_ENABLE_ALWAYS = re.compile(
    r"ALTER\s+TABLE\s+(?:IF\s+EXISTS\s+)?([A-Za-z_0-9.]+)\s+"
    r"ENABLE\s+ALWAYS\s+TRIGGER\s+([A-Za-z_0-9]+)",
    re.IGNORECASE,
)
_ENABLE_RLS = re.compile(r"ENABLE\s+ROW\s+LEVEL\s+SECURITY", re.IGNORECASE)
_SELECT_INTO = re.compile(r"\bSELECT\b[^;]*\bINTO\s+[a-z_\"]", re.IGNORECASE)

T1 = db_util.TENANT
REPORTS_GUARD = "reports_monotonic_shield_guard"
CARDS_GUARD = "cards_monotonic_state_guard"


class TestMigration0153Contract(unittest.TestCase):
    """Zero-DB contract tests for migration 0153 and its ledger."""

    def test_migration_and_ledger_exist(self):
        self.assertTrue(
            MIG_SQL.is_file(),
            f"missing migration {MIG_SQL.relative_to(REPO)}",
        )
        self.assertTrue(
            MIG_LEDGER.is_file(),
            f"missing ledger {MIG_LEDGER.relative_to(REPO)}",
        )

    def test_self_record_and_ledger_counts_match_sql(self):
        raw = MIG_SQL.read_text(encoding="utf-8")
        sql = strip_comments(raw)
        self.assertIn("INSERT INTO spine.schema_migrations", sql)
        self.assertIn("'0153'", sql)

        ledger_text = MIG_LEDGER.read_text(encoding="utf-8")
        self.assertNotIn("'''", ledger_text)
        self.assertNotIn('"""', ledger_text)
        self.assertNotRegex(ledger_text, r'named=["\']')
        data = tomllib.loads(ledger_text)
        self.assertEqual(data.get("weakenings"), [])
        always_pairs = [(t.lower(), g.lower()) for t, g in _ENABLE_ALWAYS.findall(sql)]
        self.assertEqual(
            always_pairs,
            [
                ("spine.reports", REPORTS_GUARD),
                ("spine.cards", CARDS_GUARD),
            ],
        )
        self.assertEqual(data.get("always_triggers"), len(always_pairs))
        self.assertEqual(data.get("enable_rls"), len(_ENABLE_RLS.findall(sql)))
        self.assertEqual(data.get("enable_rls"), 0)

    def test_security_invoker_pinned_search_path_and_fail_closed_role_check(self):
        sql = strip_comments(MIG_SQL.read_text(encoding="utf-8"))
        # Zero SECURITY DEFINER (apply_harness forbids it in non-system schemas).
        self.assertNotRegex(sql, re.compile(r"\bSECURITY\s+DEFINER\b", re.IGNORECASE))
        self.assertEqual(
            len(re.findall(r"\bSECURITY\s+INVOKER\b", sql, re.IGNORECASE)),
            2,
            "both trigger functions must declare SECURITY INVOKER",
        )
        self.assertEqual(
            len(re.findall(
                r"\bSET\s+search_path\s*=\s*pg_catalog\s*,\s*pg_temp\b",
                sql,
                re.IGNORECASE,
            )),
            2,
            "both trigger functions must pin SET search_path = pg_catalog, pg_temp",
        )
        # Never allow unqualified ::text casts that pg_temp.text could hijack.
        self.assertNotRegex(sql, re.compile(r"::\s*text\b", re.IGNORECASE))
        self.assertGreaterEqual(
            len(re.findall(r"::\s*pg_catalog\.text\b", sql, re.IGNORECASE)),
            2,
            "casts to text must be explicitly pg_catalog-qualified",
        )
        self.assertIn("OPERATOR(pg_catalog.-)", sql)
        self.assertIn("spine.escalation_tasks", sql)
        # Never use pg_has_role(..., 'MEMBER') — superusers are implicit members
        # and unknown non-superuser roles would fail open.
        self.assertNotRegex(sql, re.compile(r"\bpg_has_role\b", re.IGNORECASE))
        self.assertEqual(
            len(re.findall(r"\bpg_catalog\.pg_roles\b", sql, re.IGNORECASE)),
            2,
            "both trigger functions must derive rolsuper from pg_catalog.pg_roles",
        )
        self.assertNotRegex(sql, _SELECT_INTO)

    def test_before_update_triggers_declared_for_both_tables(self):
        sql = strip_comments(MIG_SQL.read_text(encoding="utf-8"))
        self.assertRegex(
            sql,
            re.compile(
                rf"CREATE\s+TRIGGER\s+{REPORTS_GUARD}\s+BEFORE\s+UPDATE\s+"
                rf"ON\s+spine\.reports\s+FOR\s+EACH\s+ROW\s+EXECUTE\s+FUNCTION\s+"
                rf"spine\.{REPORTS_GUARD}\(\)",
                re.IGNORECASE,
            ),
        )
        self.assertRegex(
            sql,
            re.compile(
                rf"CREATE\s+TRIGGER\s+{CARDS_GUARD}\s+BEFORE\s+UPDATE\s+"
                rf"ON\s+spine\.cards\s+FOR\s+EACH\s+ROW\s+EXECUTE\s+FUNCTION\s+"
                rf"spine\.{CARDS_GUARD}\(\)",
                re.IGNORECASE,
            ),
        )
        # Never touch DELETE/TRUNCATE on spine.reports (preserves
        # test_schema_immutability's discriminator probe).
        self.assertNotRegex(
            sql,
            re.compile(r"\bBEFORE\s+(?:DELETE|TRUNCATE)\b", re.IGNORECASE),
        )

    def test_statespec_reachable_values_covered_in_sql(self):
        """Ensure every base/resolve/protect/overlay token in statespec appears
        in the guard logic so no reachable value is omitted by drift."""
        sql = strip_comments(MIG_SQL.read_text(encoding="utf-8"))
        acts = actions(1, 1)
        seen = {INITIAL}
        queue = [INITIAL]
        bases, resolves, protects, overlays = set(), set(), set(), set()
        while queue:
            s = queue.pop()
            bases.add(s.base.value)
            resolves.add(s.resolve.value)
            protects.add(s.protect.value)
            overlays.add(s.overlay.value)
            for a in enabled(s, acts):
                n = a.effect(s)
                if n not in seen:
                    seen.add(n)
                    queue.append(n)
        for token in sorted(bases | resolves | protects | overlays):
            self.assertIn(
                f"'{token}'",
                sql,
                f"statespec value {token!r} missing from 0153 guard SQL",
            )


class TestCardsReportsMonotonicTriggersLive(unittest.TestCase):
    """Live PG18 witnesses for 0153 under spine_app, replica mode, and postgres."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.admin.close)
        cls.admin.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def _conn(self, role: str = "spine_app"):
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        if role != "postgres":
            conn.execute(f"SET ROLE {role}")
        self.assertEqual(conn.execute("SELECT current_user").fetchone()[0], role)
        return conn

    def _seed_card(self, **cols) -> str:
        card_id = str(uuid.uuid4())
        fields = {"tenant_id": T1, "card_id": card_id, **cols}
        names = ", ".join(fields.keys())
        placeholders = ", ".join(["%s"] * len(fields))
        self.admin.execute(
            f"INSERT INTO spine.cards ({names}) VALUES ({placeholders})",
            tuple(fields.values()),
        )
        return card_id

    def _seed_report(self, card_id: str, shield_level: str = "default",
                     content_text: str = "fictional report words",
                     provenance: str = '{"via":"web"}') -> str:
        row = self.admin.execute(
            "INSERT INTO spine.reports "
            "(tenant_id, card_id, source_channel, reporter_ref, "
            " verification_tier, shield_level, content_text, provenance, "
            " intake_priority) "
            "VALUES (%s, %s, 'member_web', 'member-2176@example.edu', "
            " 'authenticated_member', %s, %s, %s::jsonb, "
            " 'normal') RETURNING report_id",
            (T1, card_id, shield_level, content_text, provenance),
        ).fetchone()
        return str(row[0])

    def _assert_refused(self, conn, sql: str, params: tuple, constraint: str,
                        why: str):
        with self.assertRaises(psycopg.errors.CheckViolation, msg=why) as caught:
            conn.execute(sql, params)
        self.assertEqual(caught.exception.sqlstate, "23514", why)
        self.assertEqual(
            caught.exception.diag.constraint_name,
            constraint,
            f"{why}: got {caught.exception}",
        )

    def test_catalog_registers_enable_always_security_invoker_pinned_triggers(self):
        rows = self.admin.execute(
            "SELECT n.nspname || '.' || c.relname, t.tgname, t.tgenabled, "
            "       p.prosecdef, p.proconfig "
            "FROM pg_trigger t "
            "JOIN pg_class c ON c.oid = t.tgrelid "
            "JOIN pg_namespace n ON n.oid = c.relnamespace "
            "JOIN pg_proc p ON p.oid = t.tgfoid "
            "WHERE NOT t.tgisinternal "
            "  AND t.tgname IN (%s, %s) "
            "ORDER BY t.tgname",
            (REPORTS_GUARD, CARDS_GUARD),
        ).fetchall()
        self.assertEqual(len(rows), 2, rows)
        by_name = {r[1]: r for r in rows}
        self.assertEqual(by_name[REPORTS_GUARD][0], "spine.reports")
        self.assertEqual(by_name[CARDS_GUARD][0], "spine.cards")
        for name in (REPORTS_GUARD, CARDS_GUARD):
            _tbl, _tg, enabled_flag, prosecdef, proconfig = by_name[name]
            self.assertEqual(enabled_flag, "A", f"{name} must be ENABLE ALWAYS")
            self.assertFalse(prosecdef, f"{name} must be SECURITY INVOKER")
            cfg = [s.replace(" ", "") for s in (proconfig or ())]
            self.assertIn(
                "search_path=pg_catalog,pg_temp",
                cfg,
                f"{name} must pin search_path=pg_catalog, pg_temp (got {proconfig!r})",
            )

    def test_reports_shield_downgrade_tampering_and_replica_mode_refused_for_spine_app(self):
        app = self._conn("spine_app")
        card = self._seed_card()
        other_card = self._seed_card()
        elevated = self._seed_report(card, shield_level="elevated",
                                     content_text="shielded report words")

        # 1. Downgrade elevated -> default refused.
        self._assert_refused(
            app,
            "UPDATE spine.reports SET shield_level = 'default' "
            "WHERE tenant_id = %s AND report_id = %s",
            (T1, elevated),
            REPORTS_GUARD,
            "spine_app must not downgrade elevated shield_level to default",
        )
        self.assertEqual(
            self.admin.execute(
                "SELECT shield_level FROM spine.reports WHERE report_id = %s",
                (elevated,),
            ).fetchone()[0],
            "elevated",
        )

        # 2. Tampering content_text to non-empty text refused.
        self._assert_refused(
            app,
            "UPDATE spine.reports SET content_text = 'forged replacement' "
            "WHERE tenant_id = %s AND report_id = %s",
            (T1, elevated),
            REPORTS_GUARD,
            "spine_app must not rewrite content_text to non-empty text",
        )

        # 3. Mutating immutable identity/metadata columns refused.
        for label, col, val in (
            ("card_id", "card_id", other_card),
            ("reporter_ref", "reporter_ref", None),
            ("source_channel", "source_channel", "operator_console"),
            ("verification_tier", "verification_tier", "unverified"),
            ("intake_priority", "intake_priority", "tripwire_lexicon"),
            ("provenance", "provenance", '{"via":"forged"}'),
        ):
            self._assert_refused(
                app,
                f"UPDATE spine.reports SET {col} = %s "
                "WHERE tenant_id = %s AND report_id = %s",
                (val, T1, elevated),
                REPORTS_GUARD,
                f"spine_app must not mutate spine.reports.{label}",
            )

        # 4. Survives session_replication_role = replica + SET LOCAL ROLE spine_app.
        with psycopg.connect(db_util.DSN) as rep:
            with rep.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                cur.execute("SET session_replication_role = replica")
                cur.execute("SET LOCAL ROLE spine_app")
                with self.assertRaises(psycopg.errors.CheckViolation) as caught:
                    cur.execute(
                        "UPDATE spine.reports SET shield_level = 'default' "
                        "WHERE tenant_id = %s AND report_id = %s",
                        (T1, elevated),
                    )
                self.assertEqual(caught.exception.diag.constraint_name, REPORTS_GUARD)
            rep.rollback()

    def test_reports_legitimate_elevation_shred_noop_and_superuser_compat(self):
        app = self._conn("spine_app")
        card = self._seed_card()
        report = self._seed_report(card, shield_level="default",
                                   content_text="ordinary report words")

        # default -> elevated succeeds.
        app.execute(
            "UPDATE spine.reports SET shield_level = 'elevated' "
            "WHERE tenant_id = %s AND report_id = %s",
            (T1, report),
        )
        # No-op succeeds.
        app.execute(
            "UPDATE spine.reports SET shield_level = shield_level "
            "WHERE tenant_id = %s AND report_id = %s",
            (T1, report),
        )
        # Shredding content_text -> '' succeeds.
        app.execute(
            "UPDATE spine.reports SET content_text = '' "
            "WHERE tenant_id = %s AND report_id = %s",
            (T1, report),
        )
        # Un-shredding '' -> 'restored' refused under spine_app.
        self._assert_refused(
            app,
            "UPDATE spine.reports SET content_text = 'restored' "
            "WHERE tenant_id = %s AND report_id = %s",
            (T1, report),
            REPORTS_GUARD,
            "spine_app must not un-shred empty content_text",
        )
        self.assertEqual(
            self.admin.execute(
                "SELECT shield_level, content_text FROM spine.reports "
                "WHERE report_id = %s",
                (report,),
            ).fetchone(),
            ("elevated", ""),
        )
        # Superuser fixture compatibility (test_verification.py:3446 /
        # test_schema_immutability.py:352-354).
        self.admin.execute(
            "UPDATE spine.reports SET shield_level = 'default' "
            "WHERE tenant_id = %s AND report_id = %s",
            (T1, report),
        )
        self.assertEqual(
            self.admin.execute(
                "SELECT shield_level FROM spine.reports WHERE report_id = %s",
                (report,),
            ).fetchone()[0],
            "default",
        )

    def test_cards_implicated_refs_monotonic_under_spine_app_replica_and_postgres(self):
        app = self._conn("spine_app")
        card = self._seed_card()

        # NULL -> initial set succeeds.
        app.execute(
            "UPDATE spine.cards SET implicated_refs = ARRAY['seat-alpha'] "
            "WHERE tenant_id = %s AND card_id = %s",
            (T1, card),
        )
        # Monotonic superset union (including reordered) succeeds.
        app.execute(
            "UPDATE spine.cards SET implicated_refs = "
            "ARRAY['seat-beta', 'seat-alpha'] "
            "WHERE tenant_id = %s AND card_id = %s",
            (T1, card),
        )
        # NULL erasure, empty array, array containing NULL, subset drop,
        # disjoint replacement, and case/whitespace rewrites are all refused.
        for label, bad_val in (
            ("NULL", None),
            ("empty", []),
            ("array_with_null", [None]),
            ("subset", ["seat-alpha"]),
            ("disjoint", ["seat-gamma"]),
            ("case_rewrite", ["SEAT-ALPHA", "seat-beta"]),
            ("whitespace_rewrite", ["seat-alpha ", "seat-beta"]),
        ):
            self._assert_refused(
                app,
                "UPDATE spine.cards SET implicated_refs = %s::text[] "
                "WHERE tenant_id = %s AND card_id = %s",
                (bad_val, T1, card),
                CARDS_GUARD,
                f"spine_app must not erase/shrink implicated_refs ({label})",
            )

        # Unconditional: postgres superuser cannot shrink or NULL it either.
        self._assert_refused(
            self.admin,
            "UPDATE spine.cards SET implicated_refs = NULL "
            "WHERE tenant_id = %s AND card_id = %s",
            (T1, card),
            CARDS_GUARD,
            "implicated_refs NULL erasure must be refused even for postgres",
        )

        # Survives session_replication_role = replica + SET LOCAL ROLE spine_app.
        with psycopg.connect(db_util.DSN) as rep:
            with rep.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                cur.execute("SET session_replication_role = replica")
                cur.execute("SET LOCAL ROLE spine_app")
                with self.assertRaises(psycopg.errors.CheckViolation) as caught:
                    cur.execute(
                        "UPDATE spine.cards SET implicated_refs = NULL "
                        "WHERE tenant_id = %s AND card_id = %s",
                        (T1, card),
                    )
                self.assertEqual(caught.exception.diag.constraint_name, CARDS_GUARD)
            rep.rollback()

    def test_cards_illegal_emergency_terminal_resolve_protect_and_identity_refused(self):
        app = self._conn("spine_app")

        # 1. Emergency overlay: cannot clear to none or skip contact_attempted.
        emerg = self._seed_card(overlay="engaged")
        self._assert_refused(
            app,
            "UPDATE spine.cards SET overlay = 'none' "
            "WHERE tenant_id = %s AND card_id = %s",
            (T1, emerg),
            CARDS_GUARD,
            "spine_app must not clear engaged overlay to none",
        )
        self._assert_refused(
            app,
            "UPDATE spine.cards SET overlay = 'handoff_confirmed' "
            "WHERE tenant_id = %s AND card_id = %s",
            (T1, emerg),
            CARDS_GUARD,
            "spine_app must not skip contact_attempted to handoff_confirmed",
        )

        # 2. Terminal resolve states are absorbing; skipping steps refused.
        verified = self._seed_card(
            base="active", resolve="verified_resolved", protect="protect_complete"
        )
        self._assert_refused(
            app,
            "UPDATE spine.cards SET resolve = 'work_done' "
            "WHERE tenant_id = %s AND card_id = %s",
            (T1, verified),
            CARDS_GUARD,
            "spine_app must not downgrade verified_resolved to work_done",
        )
        closed_unv = self._seed_card(
            base="closed_unverified",
            resolve="closed_unverified",
            protect="protect_complete",
        )
        self._assert_refused(
            app,
            "UPDATE spine.cards SET resolve = 'in_progress' "
            "WHERE tenant_id = %s AND card_id = %s",
            (T1, closed_unv),
            CARDS_GUARD,
            "spine_app must not downgrade closed_unverified resolve",
        )

        # 3. Merged card is strictly absorbing (never reopened).
        merged = self._seed_card(base="merged")
        self._assert_refused(
            app,
            "UPDATE spine.cards SET base = 'reopened_for_correction', "
            "prior_terminal = 'closed_not_campus' "
            "WHERE tenant_id = %s AND card_id = %s",
            (T1, merged),
            CARDS_GUARD,
            "spine_app must not reopen a merged card",
        )

        # 4. Resolved card cannot silently reopen to active or forge prior_terminal.
        resolved = self._seed_card(
            base="resolved", resolve="verified_resolved", protect="protect_complete"
        )
        self._assert_refused(
            app,
            "UPDATE spine.cards SET base = 'active' "
            "WHERE tenant_id = %s AND card_id = %s",
            (T1, resolved),
            CARDS_GUARD,
            "spine_app must not reopen resolved directly to active",
        )
        self._assert_refused(
            app,
            "UPDATE spine.cards SET base = 'reopened_for_correction', "
            "prior_terminal = 'closed_not_campus' "
            "WHERE tenant_id = %s AND card_id = %s",
            (T1, resolved),
            CARDS_GUARD,
            "spine_app must not forge prior_terminal on reopen",
        )
        self._assert_refused(
            app,
            "UPDATE spine.cards SET overlay = 'engaged' "
            "WHERE tenant_id = %s AND card_id = %s",
            (T1, resolved),
            CARDS_GUARD,
            "spine_app must not engage overlay on a terminal card",
        )

        # 5. prior_terminal cannot be mutated while in reopened_for_correction.
        reopened = self._seed_card(
            base="reopened_for_correction",
            resolve="verified_resolved",
            protect="protect_complete",
            prior_terminal="resolved",
        )
        self._assert_refused(
            app,
            "UPDATE spine.cards SET prior_terminal = 'closed_not_campus' "
            "WHERE tenant_id = %s AND card_id = %s",
            (T1, reopened),
            CARDS_GUARD,
            "spine_app must not rewrite prior_terminal while reopened",
        )
        self._assert_refused(
            app,
            "UPDATE spine.cards SET base = 'triaged', prior_terminal = NULL "
            "WHERE tenant_id = %s AND card_id = %s",
            (T1, reopened),
            CARDS_GUARD,
            "spine_app must not take reopen_verdict_error from resolved origin",
        )

        # 6. Immutable identity/clock columns refused under spine_app.
        self._assert_refused(
            app,
            "UPDATE spine.cards SET created_at = now() - interval '1 day' "
            "WHERE tenant_id = %s AND card_id = %s",
            (T1, emerg),
            CARDS_GUARD,
            "spine_app must not mutate spine.cards.created_at",
        )
        self._assert_refused(
            app,
            "UPDATE spine.cards SET card_id = %s "
            "WHERE tenant_id = %s AND card_id = %s",
            (str(uuid.uuid4()), T1, emerg),
            CARDS_GUARD,
            "spine_app must not mutate spine.cards.card_id",
        )
        self._assert_refused(
            app,
            "UPDATE spine.cards SET tenant_id = %s "
            "WHERE tenant_id = %s AND card_id = %s",
            ("00000000-0000-4000-8000-000000000002", T1, emerg),
            CARDS_GUARD,
            "spine_app must not mutate spine.cards.tenant_id",
        )

        # 6b. reterminalize (reopened_for_correction -> resolved_pending_proof)
        #     must be refused while stale_pending = true (model.py:341-344),
        #     and succeed once stale_pending clears.
        stale_reopened = self._seed_card(
            base="reopened_for_correction",
            resolve="verified_resolved",
            protect="protect_complete",
            prior_terminal="resolved_pending_proof",
            stale_pending=True,
        )
        self._assert_refused(
            app,
            "UPDATE spine.cards SET base = 'resolved_pending_proof', "
            "prior_terminal = NULL "
            "WHERE tenant_id = %s AND card_id = %s",
            (T1, stale_reopened),
            CARDS_GUARD,
            "spine_app must not reterminalize to resolved_pending_proof while stale_pending",
        )
        self._assert_refused(
            app,
            "UPDATE spine.cards SET base = 'resolved_pending_proof', "
            "prior_terminal = NULL, stale_pending = false "
            "WHERE tenant_id = %s AND card_id = %s",
            (T1, stale_reopened),
            CARDS_GUARD,
            "spine_app must not bypass stale_pending by clearing it in the same reterminalize UPDATE",
        )
        app.execute(
            "UPDATE spine.cards SET stale_pending = false "
            "WHERE tenant_id = %s AND card_id = %s",
            (T1, stale_reopened),
        )
        app.execute(
            "UPDATE spine.cards SET base = 'resolved_pending_proof', "
            "prior_terminal = NULL "
            "WHERE tenant_id = %s AND card_id = %s",
            (T1, stale_reopened),
        )
        self.assertEqual(
            self.admin.execute(
                "SELECT base, prior_terminal, stale_pending FROM spine.cards "
                "WHERE card_id = %s",
                (stale_reopened,),
            ).fetchone(),
            ("resolved_pending_proof", None, False),
        )

        # 7. Protect track cannot rewind to none or skip directly from none.
        self._assert_refused(
            app,
            "UPDATE spine.cards SET protect = 'none' "
            "WHERE tenant_id = %s AND card_id = %s",
            (T1, verified),
            CARDS_GUARD,
            "spine_app must not rewind protect_complete to none",
        )

    def test_cards_legitimate_lifecycle_transitions_and_noop_succeed_under_spine_app(self):
        app = self._conn("spine_app")
        card = self._seed_card()

        # Full forward lifecycle + ruling 134 reopen + U11f confession + overlay +
        # terminal reopen/reterminalize + 0126 serializer no-op touch.
        steps = [
            "UPDATE spine.cards SET base = 'understanding' WHERE tenant_id = %s AND card_id = %s",
            "UPDATE spine.cards SET base = 'triage_review', overlay = 'engaged' WHERE tenant_id = %s AND card_id = %s",
            "UPDATE spine.cards SET overlay = 'contact_attempted' WHERE tenant_id = %s AND card_id = %s",
            "UPDATE spine.cards SET overlay = 'handoff_confirmed' WHERE tenant_id = %s AND card_id = %s",
            "UPDATE spine.cards SET base = 'triaged' WHERE tenant_id = %s AND card_id = %s",
            "UPDATE spine.cards SET base = 'active', resolve = 'owner_assigned', protect = 'impact_assessing' WHERE tenant_id = %s AND card_id = %s",
            "UPDATE spine.cards SET protect = 'guiding' WHERE tenant_id = %s AND card_id = %s",
            "UPDATE spine.cards SET protect = 'protect_complete' WHERE tenant_id = %s AND card_id = %s",
            "UPDATE spine.cards SET protect = 'guiding' WHERE tenant_id = %s AND card_id = %s",
            "UPDATE spine.cards SET protect = 'protect_complete' WHERE tenant_id = %s AND card_id = %s",
            "UPDATE spine.cards SET resolve = 'acknowledged' WHERE tenant_id = %s AND card_id = %s",
            "UPDATE spine.cards SET resolve = 'in_progress' WHERE tenant_id = %s AND card_id = %s",
            "UPDATE spine.cards SET resolve = 'work_done' WHERE tenant_id = %s AND card_id = %s",
            "UPDATE spine.cards SET resolve = 'in_progress' WHERE tenant_id = %s AND card_id = %s",
            "UPDATE spine.cards SET resolve = 'work_done' WHERE tenant_id = %s AND card_id = %s",
            "UPDATE spine.cards SET resolve = 'verified_resolved' WHERE tenant_id = %s AND card_id = %s",
            "UPDATE spine.cards SET stale_pending = true WHERE tenant_id = %s AND card_id = %s",
            "UPDATE spine.cards SET stale_pending = false WHERE tenant_id = %s AND card_id = %s",
            "UPDATE spine.cards SET base = 'resolved_pending_proof' WHERE tenant_id = %s AND card_id = %s",
            "UPDATE spine.cards SET base = 'resolved' WHERE tenant_id = %s AND card_id = %s",
            # 0126 serializer no-op touch on a terminal card must succeed.
            "UPDATE spine.cards SET protect = protect WHERE tenant_id = %s AND card_id = %s",
            "UPDATE spine.cards SET base = 'reopened_for_correction', prior_terminal = 'resolved' WHERE tenant_id = %s AND card_id = %s",
            "UPDATE spine.cards SET base = 'resolved', prior_terminal = NULL WHERE tenant_id = %s AND card_id = %s",
        ]
        for stmt in steps:
            app.execute(stmt, (T1, card))

        self.assertEqual(
            self.admin.execute(
                "SELECT base, resolve, protect, overlay, prior_terminal "
                "FROM spine.cards WHERE card_id = %s",
                (card,),
            ).fetchone(),
            ("resolved", "verified_resolved", "protect_complete",
             "handoff_confirmed", None),
        )

        # Verdict-error cycle: active -> closed_not_campus -> reopened -> triaged -> active.
        verdict = self._seed_card(
            base="active", resolve="work_done", protect="protect_complete"
        )
        for stmt in (
            "UPDATE spine.cards SET base = 'closed_not_campus' WHERE tenant_id = %s AND card_id = %s",
            "UPDATE spine.cards SET base = 'reopened_for_correction', prior_terminal = 'closed_not_campus' WHERE tenant_id = %s AND card_id = %s",
            "UPDATE spine.cards SET base = 'triaged', prior_terminal = NULL WHERE tenant_id = %s AND card_id = %s",
            "UPDATE spine.cards SET base = 'active', resolve = 'owner_assigned', protect = 'impact_assessing' WHERE tenant_id = %s AND card_id = %s",
        ):
            app.execute(stmt, (T1, verdict))

        # Superuser fixture compatibility (test_terminal_organ.py:661,
        # test_verification.py:2353/3441).
        admin_card = self._seed_card(
            base="active", resolve="verified_resolved", overlay="engaged"
        )
        self.admin.execute(
            "UPDATE spine.cards SET overlay = 'none', resolve = 'work_done', "
            "created_at = now() - interval '2 hours' "
            "WHERE tenant_id = %s AND card_id = %s",
            (T1, admin_card),
        )

    def test_pg_temp_text_shadowing_cannot_bypass_or_dos_reports_guard(self):
        """Round-1 P0-1 regression: pg_temp.text enum+cast, domain, and temp
        table shadowing must neither bypass reports_monotonic_shield_guard nor
        DoS legitimate elevation/shredding."""
        card = self._seed_card()
        decoy = self._seed_card()
        elevated = self._seed_report(
            card, shield_level="elevated", content_text="shielded report words",
            provenance='{"v": 1.0}',
        )

        # EXPLOIT 1A: CREATE TYPE pg_temp.text AS ENUM + CREATE CAST (jsonb AS pg_temp.text).
        c_enum = self._conn("spine_app")
        c_enum.execute("CREATE TYPE pg_temp.text AS ENUM ('bypass')")
        c_enum.execute(
            "CREATE FUNCTION pg_temp.jsonb_to_fake_text(pg_catalog.jsonb) "
            "RETURNS pg_temp.text LANGUAGE sql IMMUTABLE AS "
            "$$ SELECT 'bypass'::pg_temp.text $$"
        )
        c_enum.execute(
            "CREATE CAST (pg_catalog.jsonb AS pg_temp.text) "
            "WITH FUNCTION pg_temp.jsonb_to_fake_text(pg_catalog.jsonb)"
        )
        self._assert_refused(
            c_enum,
            "UPDATE spine.reports SET card_id = %s, reporter_ref = NULL, "
            "intake_priority = 'normal', provenance = '{\"via\":\"forged\"}'::jsonb "
            "WHERE tenant_id = %s AND report_id = %s",
            (decoy, T1, elevated),
            REPORTS_GUARD,
            "pg_temp.text enum+cast must not bypass spine.reports immutability",
        )
        # Legitimate elevation & shredding still succeed with pg_temp.text present.
        normal_a = self._seed_report(card, shield_level="default", content_text="words a")
        c_enum.execute(
            "UPDATE spine.reports SET shield_level = 'elevated' "
            "WHERE tenant_id = %s AND report_id = %s",
            (T1, normal_a),
        )
        c_enum.execute(
            "UPDATE spine.reports SET content_text = '' "
            "WHERE tenant_id = %s AND report_id = %s",
            (T1, normal_a),
        )

        # EXPLOIT 1B: CREATE DOMAIN pg_temp.text AS pg_catalog.jsonb (numeric respelling).
        c_dom = self._conn("spine_app")
        c_dom.execute("CREATE DOMAIN pg_temp.text AS pg_catalog.jsonb")
        self._assert_refused(
            c_dom,
            "UPDATE spine.reports SET provenance = '{\"v\": 1.00}'::jsonb "
            "WHERE tenant_id = %s AND report_id = %s",
            (T1, elevated),
            REPORTS_GUARD,
            "pg_temp.text domain must not bypass byte-exact provenance immutability",
        )

        # EXPLOIT 1C: CREATE TEMP TABLE text (must not DoS legitimate writes with 42846).
        c_tbl = self._conn("spine_app")
        c_tbl.execute("CREATE TEMP TABLE text (x int)")
        normal_c = self._seed_report(card, shield_level="default", content_text="words c")
        c_tbl.execute(
            "UPDATE spine.reports SET shield_level = 'elevated' "
            "WHERE tenant_id = %s AND report_id = %s",
            (T1, normal_c),
        )
        c_tbl.execute(
            "UPDATE spine.reports SET content_text = '' "
            "WHERE tenant_id = %s AND report_id = %s",
            (T1, normal_c),
        )

        # P2 note: NULL shield_level / content_text caught by guard with 23514.
        self._assert_refused(
            c_tbl,
            "UPDATE spine.reports SET shield_level = NULL "
            "WHERE tenant_id = %s AND report_id = %s",
            (T1, elevated),
            REPORTS_GUARD,
            "NULL shield_level must be refused by reports_monotonic_shield_guard (23514)",
        )
        self._assert_refused(
            c_tbl,
            "UPDATE spine.reports SET content_text = NULL "
            "WHERE tenant_id = %s AND report_id = %s",
            (T1, elevated),
            REPORTS_GUARD,
            "NULL content_text must be refused by reports_monotonic_shield_guard (23514)",
        )

    def test_single_stmt_stale_pending_clear_and_open_escalation_tasks_refused(self):
        """Round-1 P0-2 & P1-3 regression:
        - Every terminal and resolved_pending_proof transition must refuse
          1-statement stale_pending = false while OLD.stale_pending = true.
        - Clearing stale_pending = false while an open spine.escalation_tasks
          row (resolved_at IS NULL) exists must be refused until resolved."""
        app = self._conn("spine_app")

        # P0-2: 1-statement stale_pending = false + terminal refused across all paths.
        cases = (
            (dict(base="received", stale_pending=True), "closed_not_campus", None, None),
            (dict(base="understanding", stale_pending=True), "closed_not_campus", None, None),
            (dict(base="triage_review", stale_pending=True), "closed_not_campus", None, None),
            (dict(base="triaged", stale_pending=True), "closed_not_campus", None, None),
            (dict(base="active", resolve="owner_assigned", protect="impact_assessing", stale_pending=True), "closed_not_campus", None, None),
            (dict(base="received", stale_pending=True), "merged", None, None),
            (dict(base="understanding", stale_pending=True), "merged", None, None),
            (dict(base="triage_review", stale_pending=True), "merged", None, None),
            (dict(base="triaged", stale_pending=True), "merged", None, None),
            (dict(base="routing_exception", stale_pending=True), "merged", None, None),
            (dict(base="active", resolve="owner_assigned", protect="impact_assessing", stale_pending=True), "merged", None, None),
            (dict(base="resolved_pending_proof", resolve="verified_resolved", protect="protect_complete", stale_pending=True), "resolved", None, None),
            (dict(base="active", resolve="verified_resolved", protect="protect_complete", stale_pending=True), "resolved_pending_proof", None, None),
            (dict(base="active", resolve="work_done", protect="protect_complete", stale_pending=True), "closed_unverified", "closed_unverified", None),
            (dict(base="reopened_for_correction", resolve="verified_resolved", protect="protect_complete", prior_terminal="resolved", stale_pending=True), "resolved", None, True),
        )
        for seed_kw, target_base, new_resolve, clear_prior in cases:
            cid = self._seed_card(**seed_kw)
            sets = ["stale_pending = false", "base = %s"]
            params = [target_base]
            if new_resolve is not None:
                sets.append("resolve = %s")
                params.append(new_resolve)
            if clear_prior:
                sets.append("prior_terminal = NULL")
            params.extend([T1, cid])
            self._assert_refused(
                app,
                f"UPDATE spine.cards SET {', '.join(sets)} "
                "WHERE tenant_id = %s AND card_id = %s",
                tuple(params),
                CARDS_GUARD,
                f"1-stmt stale_pending=false + {seed_kw['base']} -> {target_base} must be refused",
            )

        # P1-3: 2-statement stale_pending = false refused while open escalation task exists.
        tasked = self._seed_card(
            base="active", resolve="owner_assigned", protect="impact_assessing",
            stale_pending=True,
        )
        task_id = str(self.admin.execute(
            "INSERT INTO spine.escalation_tasks (tenant_id, card_id, kind) "
            "VALUES (%s, %s, 'waiting_card') RETURNING task_id",
            (T1, tasked),
        ).fetchone()[0])
        self._assert_refused(
            app,
            "UPDATE spine.cards SET stale_pending = false "
            "WHERE tenant_id = %s AND card_id = %s",
            (T1, tasked),
            CARDS_GUARD,
            "spine_app must not clear stale_pending while open escalation_tasks exist",
        )
        # Resolving the task first lets stale_pending clear and the card close lawfully.
        app.execute(
            "UPDATE spine.escalation_tasks "
            "SET resolved_at = now(), resolved_by = 'desk-2176', "
            "    resolution_note = 'fictional clock answered' "
            "WHERE tenant_id = %s AND task_id = %s",
            (T1, task_id),
        )
        app.execute(
            "UPDATE spine.cards SET stale_pending = false "
            "WHERE tenant_id = %s AND card_id = %s",
            (T1, tasked),
        )
        app.execute(
            "UPDATE spine.cards SET base = 'closed_not_campus' "
            "WHERE tenant_id = %s AND card_id = %s",
            (T1, tasked),
        )
        self.assertEqual(
            self.admin.execute(
                "SELECT base, stale_pending FROM spine.cards WHERE card_id = %s",
                (tasked,),
            ).fetchone(),
            ("closed_not_campus", False),
        )

    def test_single_stmt_live_overlay_release_plus_terminal_refused(self):
        """Round-1 P1-4 regression: 1-statement contact_attempted ->
        handoff_confirmed combined with any of the 4 terminals must be refused;
        2-statement release-then-close and resolved_pending_proof with live
        overlay remain allowed."""
        app = self._conn("spine_app")

        terminal_cases = (
            (dict(base="active", resolve="owner_assigned", protect="impact_assessing", overlay="contact_attempted"), "closed_not_campus", None, False),
            (dict(base="active", resolve="owner_assigned", protect="impact_assessing", overlay="contact_attempted"), "merged", None, False),
            (dict(base="active", resolve="work_done", protect="protect_complete", overlay="contact_attempted"), "closed_unverified", "closed_unverified", False),
            (dict(base="resolved_pending_proof", resolve="verified_resolved", protect="protect_complete", overlay="contact_attempted"), "resolved", None, False),
            (dict(base="reopened_for_correction", resolve="verified_resolved", protect="protect_complete", prior_terminal="resolved", overlay="contact_attempted"), "resolved", None, True),
        )
        for seed_kw, target_base, new_resolve, clear_prior in terminal_cases:
            cid = self._seed_card(**seed_kw)
            sets = ["overlay = 'handoff_confirmed'", "base = %s"]
            params = [target_base]
            if new_resolve is not None:
                sets.append("resolve = %s")
                params.append(new_resolve)
            if clear_prior:
                sets.append("prior_terminal = NULL")
            params.extend([T1, cid])
            self._assert_refused(
                app,
                f"UPDATE spine.cards SET {', '.join(sets)} "
                "WHERE tenant_id = %s AND card_id = %s",
                tuple(params),
                CARDS_GUARD,
                f"1-stmt contact_attempted->handoff_confirmed + {seed_kw['base']} -> {target_base} must be refused",
            )

        # Lawful 2-step: confirm handoff first, then close terminal.
        lawful = self._seed_card(
            base="resolved_pending_proof",
            resolve="verified_resolved",
            protect="protect_complete",
            overlay="contact_attempted",
        )
        app.execute(
            "UPDATE spine.cards SET overlay = 'handoff_confirmed' "
            "WHERE tenant_id = %s AND card_id = %s",
            (T1, lawful),
        )
        app.execute(
            "UPDATE spine.cards SET base = 'resolved' "
            "WHERE tenant_id = %s AND card_id = %s",
            (T1, lawful),
        )
        self.assertEqual(
            self.admin.execute(
                "SELECT base, overlay FROM spine.cards WHERE card_id = %s",
                (lawful,),
            ).fetchone(),
            ("resolved", "handoff_confirmed"),
        )

        # Non-terminal resolved_pending_proof still permits live overlay to ride beneath.
        pending = self._seed_card(
            base="active",
            resolve="verified_resolved",
            protect="protect_complete",
            overlay="contact_attempted",
        )
        app.execute(
            "UPDATE spine.cards SET base = 'resolved_pending_proof' "
            "WHERE tenant_id = %s AND card_id = %s",
            (T1, pending),
        )
        self.assertEqual(
            self.admin.execute(
                "SELECT base, overlay FROM spine.cards WHERE card_id = %s",
                (pending,),
            ).fetchone(),
            ("resolved_pending_proof", "contact_attempted"),
        )


if __name__ == "__main__":
    unittest.main()
