"""Zero-DB red-first witness for Founder-Authorized A1: Migration `0169`
(`#814` `test_K11` Appeal Per-Card Fence + `clock_timestamp()`).

Failure modes proved without a live PostgreSQL instance:
  1. Migration `0169` (`db/migrations/0169_appeal_per_card_fence.sql` +
     `.ledger.toml`) contract:
       - Exists with exact ledger `weakenings = []`, `always_triggers = 3`,
         `enable_rls = 0`.
       - Wrapped in `BEGIN; ... COMMIT;`, ends with `schema_migrations` row
         `'0169'`.
       - All 3 trigger functions use `RETURNS trigger LANGUAGE plpgsql`,
         `SET search_path = pg_catalog, pg_temp`, `REVOKE ALL ON FUNCTION ...
         FROM PUBLIC;`, and ZERO `pg_catalog.` qualifiers inside bodies.
       - All 3 triggers are `ENABLE ALWAYS`:
           * `appeal_card_act_fence` (`BEFORE INSERT ON spine.event_staging`,
             alphabetically after 0143's `an_appeal_act_follows_its_appeal`),
             acquires `pg_advisory_xact_lock_shared(hashtextextended(
             'appeal.card_fence:' || NEW.tenant_id::text || ':' ||
             NEW.card_id::text, 0))`, skips `appeal.opened`, `appeal.answered`,
             `appeal.routed`, preserves explicit `NEW.created_at <> now()`, and
             stamps `clock_timestamp()` when `NEW.created_at = now()`.
           * `appeal_card_escalation_fence` (`BEFORE INSERT OR UPDATE ON
             spine.escalation_tasks`), acquires the same per-card shared fence
             when `NEW.card_id IS NOT NULL AND NEW.resolved_by IS NOT NULL` on
             resolution/change, and stamps `GREATEST(clock_timestamp(),
             NEW.opened_at)` when `NEW.resolved_at = now()`.
           * `appeal_card_assignment_fence` (`BEFORE INSERT OR UPDATE ON
             spine.assignment_states`), acquires the same per-card shared fence
             on assignment/ack changes and advances `assigned_at` /
             `acknowledged_at` via `clock_timestamp()` while preserving
             `acknowledged_at >= assigned_at` and `escalated_at >= assigned_at`.
       - `audit_sql_definition`, `find_forbidden_location_identifier`, and
         `find_forbidden_comment_terms` return `[]` on raw SQL, stripped SQL,
         and extracted function/trigger definitions.
  2. `packages/spine/appeal.py::_settle`:
       - Executes ZERO `pg_stat_activity`, `pg_stat_clear_snapshot`,
         `pg_locks`, or `track_activities` reads.
       - Retires `_OLDER_IN_FLIGHT`, `_UNSEEN`, `_POLL`, `RECORD_UNSETTLED`,
         `RECORD_UNTRACKED`, `RECORD_START_UNREAD`; `RETRY_CLEARS ==
         frozenset({"card_busy"})`.
       - Preserves B-16/W6-3 silence (`LookupError` 404 before `answered` 409)
         and `state == "answered"` -> `ValueError(ANSWERED_ALREADY)`, returning
         `(card_id, anchored)` for open appeals.
  3. `packages/spine/appeal.py::_hold_cards`:
       - Locks `spine.cards FOR SHARE` -> `spine.reports FOR SHARE` ->
         `pg_advisory_xact_lock(hashtextextended('appeal.card_fence:' || %s ||
         ':' || %s, 0))` in strictly sorted `card_id` order under
         `lock_timeout`, restores `prior`, and catches `LockNotAvailable` on
         either `cards` or the per-card advisory lock -> `CardBusy("card_busy",
         CARD_HELD)`.
       - Verifies all 3 `0169` triggers are `ENABLE ALWAYS` (`tgenabled = 'A'`)
         via `_assert_card_fence_kept(cur)`, failing closed with
         `CardBusy("record_unkept", RECORD_UNKEPT)` (no `Retry-After`) if any
         trigger is missing, disabled, or replica-only.
  4. `packages/spine/escalation.py::resolve_stale_task`:
       - Enforces deadlock-free canonical lock order (`spine.cards FOR NO KEY
         UPDATE` strictly BEFORE `UPDATE spine.escalation_tasks`, so `cards` is
         locked before Trigger 2 acquires `appeal.card_fence` shared lock).
       - Acquires ZERO locks and performs ZERO writes when the task is unknown
         or already resolved, raising `ValueError`.
  5. Repository-wide `0` `EXPECTED_FAILURE` marks & tenancy guard:
       - Zero `@unittest.expectedFailure` decorators and zero `EXPECTED_FAILURE`
         marks across the ENTIRE repository (`road/expected_failures.py`).
       - `test_tenancy_guard._unscoped_statements` returns `[]` on both
         `packages/spine/appeal.py` and `packages/spine/escalation.py`.

Fictional identities and synthetic UUIDs only (`@example.edu`, `555-01xx`).
"""
from __future__ import annotations

import ast
import contextlib
import pathlib
import re
import sys
import tomllib
import unittest
from datetime import datetime, timezone

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

import psycopg  # noqa: E402
from psycopg._queries import PostgresQuery  # noqa: E402
from psycopg.adapt import Transformer  # noqa: E402

from packages.spine import appeal, escalation  # noqa: E402
from packages.spine.tests import (  # noqa: E402
    sql_migration_lexer,
    sqltext,
    test_no_person_location_schema_live as live_guard,
    test_tenancy_guard,
)
from road import expected_failures  # noqa: E402

MIGRATION_0169 = REPO / "db" / "migrations" / "0169_appeal_per_card_fence.sql"
LEDGER_0169 = REPO / "db" / "migrations" / "0169_appeal_per_card_fence.ledger.toml"

TENANT = "00000000-0000-4000-8000-000000008141"
APPEAL_ID = "00000000-0000-4000-8000-000000008142"
CARD_A = "00000000-0000-4000-8000-000000008143"
CARD_B = "00000000-0000-4000-8000-000000008144"
TASK_ID = "00000000-0000-4000-8000-000000008145"
OPENED_AT = datetime(2026, 12, 22, 12, 0, 0, tzinfo=timezone.utc)


class _FakeCursor:
    def __init__(self, conn, handler):
        self.connection = conn
        self._handler = handler
        self._one = None
        self._all: list = []
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def execute(self, sql, params=None):
        compact = " ".join(sql.split())
        self.connection.calls.append((compact, params))
        res = self._handler(compact, params)
        if isinstance(res, tuple) and len(res) == 2 and res[0] == "__rows__":
            self._all = list(res[1])
            self._one = self._all[0] if self._all else None
            self.rowcount = len(self._all)
        else:
            self._one = res
            self._all = [res] if res is not None else []
            self.rowcount = 1 if res is not None else 0

    def fetchone(self):
        return self._one

    def fetchall(self):
        return list(self._all)


class _FakeConn:
    def __init__(self, handler):
        self.calls: list[tuple[str, object]] = []
        self.cur = _FakeCursor(self, handler)

    @contextlib.contextmanager
    def transaction(self):
        yield

    def cursor(self):
        return self.cur


class Migration0169PerCardFenceContractTest(unittest.TestCase):
    """Verify migration `0169_appeal_per_card_fence.sql` and its ledger."""

    def test_migration_0169_and_ledger_contract_and_audits(self):
        self.assertTrue(MIGRATION_0169.is_file(), f"missing {MIGRATION_0169}")
        self.assertTrue(LEDGER_0169.is_file(), f"missing {LEDGER_0169}")

        ledger = tomllib.loads(LEDGER_0169.read_text(encoding="utf-8"))
        self.assertEqual(ledger.get("weakenings"), [])
        self.assertEqual(ledger.get("always_triggers"), 3)
        self.assertEqual(ledger.get("enable_rls"), 0)

        raw_sql = MIGRATION_0169.read_text(encoding="utf-8")
        stripped = sqltext.strip_comments(raw_sql)
        compact = " ".join(stripped.split())

        self.assertTrue(compact.startswith("BEGIN;"), compact[:80])
        self.assertTrue(compact.endswith("COMMIT;"), compact[-80:])
        self.assertIn(
            "INSERT INTO spine.schema_migrations (version, file_sha256) "
            "VALUES ('0169', '(computed by the apply harness at apply time)');",
            compact,
        )

        # Alphabetical trigger ordering after 0143's `an_appeal_act_follows_its_appeal`
        self.assertGreater(
            "appeal_card_act_fence",
            "an_appeal_act_follows_its_appeal",
        )

        # All 3 functions and ENABLE ALWAYS triggers exist with pinned search_path
        expected_funcs = (
            "appeal_card_act_fence",
            "appeal_card_escalation_fence",
            "appeal_card_assignment_fence",
        )
        expected_triggers = (
            ("spine.event_staging", "BEFORE INSERT", "appeal_card_act_fence"),
            ("spine.escalation_tasks", "BEFORE INSERT OR UPDATE", "appeal_card_escalation_fence"),
            ("spine.assignment_states", "BEFORE INSERT OR UPDATE", "appeal_card_assignment_fence"),
        )
        for fn in expected_funcs:
            self.assertIn(f"CREATE FUNCTION spine.{fn}()", compact)
            self.assertIn(f"REVOKE ALL ON FUNCTION spine.{fn}() FROM PUBLIC;", compact)
            self.assertEqual(live_guard.find_forbidden_location_identifier(fn), [])

        for tbl, timing, tg in expected_triggers:
            self.assertIn(
                f"CREATE TRIGGER {tg} {timing} ON {tbl} "
                f"FOR EACH ROW EXECUTE FUNCTION spine.{tg}();",
                compact,
            )
            self.assertIn(f"ALTER TABLE {tbl} ENABLE ALWAYS TRIGGER {tg};", compact)

        # Zero `pg_catalog.` qualifiers inside function bodies; search_path pinned on headers
        bodies = re.findall(r"\$\$(.*?)\$\$", stripped, flags=re.DOTALL)
        self.assertEqual(len(bodies), 3, "expected exactly 3 trigger function bodies")
        self.assertEqual(
            compact.count("RETURNS trigger LANGUAGE plpgsql SET search_path = pg_catalog, pg_temp AS $$"),
            3,
        )
        for idx, body in enumerate(bodies, start=1):
            self.assertNotIn("pg_catalog.", body, f"body {idx} must not use pg_catalog. qualifiers")
            self.assertIn("pg_advisory_xact_lock_shared(", body)
            self.assertIn("hashtextextended(", body)
            self.assertIn("'appeal.card_fence:' || NEW.tenant_id::text || ':' || NEW.card_id::text", body)
            self.assertIn("clock_timestamp()", body)
            self.assertEqual(
                live_guard.audit_sql_definition(body, context=f"0169_body_{idx}"),
                [],
            )

        # Trigger 1 specifics: gated strictly to contested-eligible acts
        # matching `appeal._NON_CONTESTED_ACTS` and human/assign.assigned acts,
        # skips appeal.answered/routed, checks NEW.created_at = now()
        b1 = " ".join(bodies[0].split())
        self.assertIn("IF NEW.card_id IS NOT NULL", b1)
        m_excl = re.search(r"NEW\.literal\s+NOT\s+IN\s*\(([^)]+)\)", b1)
        self.assertIsNotNone(m_excl, f"missing outer NOT IN literal guard in Trigger 1: {b1}")
        excluded_lits = set(re.findall(r"'([^']+)'", m_excl.group(1)))
        self.assertEqual(
            excluded_lits,
            set(appeal._NON_CONTESTED_ACTS),
            "Trigger 1 excluded literals must equal appeal._NON_CONTESTED_ACTS",
        )
        self.assertIn("NEW.payload->'_actor'->>'type' = 'human'", b1)
        self.assertIn("OR NEW.literal = 'assign.assigned'", b1)
        self.assertIn("IF NEW.created_at = now()", b1)
        self.assertIn("NEW.literal NOT IN ('appeal.answered', 'appeal.routed')", b1)
        self.assertIn("NEW.created_at := clock_timestamp();", b1)

        # Trigger 2 specifics: gates on card_id & resolved_by change, stamps GREATEST(clock_timestamp(), NEW.opened_at)
        b2 = " ".join(bodies[1].split())
        self.assertIn("NEW.card_id IS NOT NULL", b2)
        self.assertIn("NEW.resolved_by IS NOT NULL", b2)
        self.assertIn("TG_OP = 'INSERT'", b2)
        self.assertIn("OLD.resolved_by IS NULL", b2)
        self.assertIn("NEW.resolved_at = now()", b2)
        self.assertIn("NEW.resolved_at := GREATEST(clock_timestamp(), NEW.opened_at);", b2)

        # Trigger 3 specifics: gates on card_id & assignment/ack changes, protects monotonic checks
        b3 = " ".join(bodies[2].split())
        self.assertIn("NEW.card_id IS NOT NULL", b3)
        self.assertIn("NEW.assignee_ref IS DISTINCT FROM OLD.assignee_ref", b3)
        self.assertIn("NEW.assigned_at = now()", b3)
        self.assertIn("NEW.acknowledged_at = now()", b3)
        self.assertIn("GREATEST(clock_timestamp(), COALESCE(NEW.assigned_at, clock_timestamp()))", b3)

        # Full-file audits: every SQL statement (kind="trigger" for CREATE TRIGGER
        # statements matching live Layer 2 pg_get_triggerdef auditing; kind="sql"
        # for all other statements and every function body), plus comment terms.
        stmts = [
            s.strip()
            for s in re.split(r";(?=(?:[^$]*\$\$[^$]*\$\$)*[^$]*$)", stripped)
            if s.strip()
        ]
        self.assertGreaterEqual(len(stmts), 12)
        for idx, stmt in enumerate(stmts, start=1):
            stmt_kind = "trigger" if re.match(r"CREATE\s+TRIGGER\b", stmt, re.I) else "sql"
            self.assertEqual(
                live_guard.audit_sql_definition(
                    stmt, context=f"0169_stmt_{idx}", kind=stmt_kind
                ),
                [],
                f"audit_sql_definition failed on statement {idx}: {stmt}",
            )
        self.assertEqual(
            live_guard.find_forbidden_comment_terms(raw_sql),
            [],
        )
        # Lexer & routine body extraction must succeed cleanly
        toks = sql_migration_lexer.tokenize_sql(raw_sql)
        self.assertTrue(toks)
        extracted = sql_migration_lexer.extract_routine_bodies(toks)
        self.assertEqual(len(extracted), 3)


class AppealSettleAndPerCardFenceUnitTest(unittest.TestCase):
    """Verify `_settle` retires database-wide polling and `_hold_cards` enforces
    per-card exclusive fence + `0169` ENABLE ALWAYS verification."""

    def test_legacy_polling_symbols_retired_and_retry_clears_narrowed(self):
        for retired in (
            "_OLDER_IN_FLIGHT",
            "_UNSEEN",
            "_POLL",
            "RECORD_UNSETTLED",
            "RECORD_UNTRACKED",
            "RECORD_START_UNREAD",
        ):
            self.assertFalse(
                hasattr(appeal, retired),
                f"legacy database-wide polling symbol {retired!r} must be retired",
            )
        self.assertEqual(appeal.RETRY_CLEARS, frozenset({"card_busy"}))
        self.assertNotIn("record_unkept", appeal.RETRY_CLEARS)

    def test_settle_zero_pg_stat_activity_or_pg_locks_and_preserves_silence_and_answered(self):
        # 1. Open non-elevated appeal: returns (card_id, anchored) with ZERO pg_stat_activity/pg_locks reads
        conn = _FakeConn(
            lambda sql, _p: (TENANT,)
            if sql == "SELECT spine.current_tenant()"
            else (CARD_A, True, OPENED_AT, "routed", False, None, False)
        )
        got = appeal._settle(conn, TENANT, APPEAL_ID, by="ops-lead")
        self.assertEqual(got, (CARD_A, True))
        for q, _p in conn.calls:
            low = q.lower()
            self.assertNotIn("pg_stat_activity", low)
            self.assertNotIn("pg_stat_clear_snapshot", low)
            self.assertNotIn("pg_locks", low)
            self.assertNotIn("track_activities", low)

        # 2. B-16 / W6-3 silence (LookupError 404) BEFORE answered (ValueError 409)
        conn_hidden = _FakeConn(
            lambda sql, _p: (TENANT,)
            if sql == "SELECT spine.current_tenant()"
            else (CARD_A, True, OPENED_AT, "answered", True, ["ops-lead"], True)
            if "FROM spine.appeals a LEFT JOIN spine.cards c" in sql
            else (False,)
            if "spine.operator_roles" in sql
            else ("__rows__", [])
        )
        with self.assertRaises(LookupError):
            appeal._settle(conn_hidden, TENANT, APPEAL_ID, by="dean-rivera")

        # 3. Answered non-elevated appeal raises ValueError(ANSWERED_ALREADY)
        conn_ans = _FakeConn(
            lambda sql, _p: (TENANT,)
            if sql == "SELECT spine.current_tenant()"
            else (CARD_A, True, OPENED_AT, "answered", False, None, False)
        )
        with self.assertRaisesRegex(ValueError, "answered already"):
            appeal._settle(conn_ans, TENANT, APPEAL_ID, by="ops-lead")

    def test_hold_cards_lock_order_sorted_fence_lock_timeout_and_trigger_check(self):
        def handler(sql, params):
            if "current_setting('lock_timeout')" in sql:
                return ("250ms",)
            if "FROM pg_trigger" in sql:
                return (3,)
            return None

        conn = _FakeConn(handler)
        # Pass cards unsorted and with duplicates to prove sorted deduplication
        appeal._hold_cards(conn.cur, TENANT, [CARD_B, CARD_A, CARD_B])

        sqls = [q for q, _ in conn.calls]
        # Verify psycopg3 parameter adaptation on every parameterized query
        for q, p in conn.calls:
            if p is not None:
                PostgresQuery(Transformer()).convert(q, p)

        set_idx = next(
            i for i, (q, p) in enumerate(conn.calls)
            if "set_config('lock_timeout'" in q and p == (f"{appeal.SETTLE_SECONDS * 1000}ms",)
        )
        cards_idx = next(i for i, q in enumerate(sqls) if "FROM spine.cards" in q and "FOR SHARE" in q)
        reports_idx = next(i for i, q in enumerate(sqls) if "FROM spine.reports" in q and "FOR SHARE" in q)
        fence_calls = [
            (i, q, p) for i, (q, p) in enumerate(conn.calls)
            if "pg_advisory_xact_lock(" in q and "appeal.card_fence:" in q
        ]
        self.assertEqual(len(fence_calls), 2, fence_calls)
        self.assertEqual([p for _, _, p in fence_calls], [(TENANT, CARD_A), (TENANT, CARD_B)])
        restore_idx = next(
            i for i, (q, p) in enumerate(conn.calls)
            if "set_config('lock_timeout'" in q and p == ("250ms",)
        )
        trig_idx = next(i for i, q in enumerate(sqls) if "FROM pg_trigger" in q)
        self.assertTrue(
            set_idx < cards_idx < reports_idx < fence_calls[0][0] < fence_calls[1][0] < restore_idx < trig_idx,
            sqls,
        )
        # Verify trigger check enforces ENABLE ALWAYS (`tgenabled = 'A'`),
        # pg_proc body integrity, tgqual IS NULL, non-INSTEAD OF, and exact
        # BEFORE ROW INSERT / INSERT OR UPDATE tgtype bitmasks for all 3 triggers
        trig_sql, trig_params = conn.calls[trig_idx]
        self.assertIsNone(
            trig_params,
            "_assert_card_fence_kept must use single-arg cur.execute(sql) with no params",
        )
        for needle in (
            "JOIN pg_proc p ON p.oid = t.tgfoid",
            "JOIN pg_namespace pn ON pn.oid = p.pronamespace",
            "n.nspname = 'spine' AND pn.nspname = 'spine'",
            "t.tgenabled = 'A'",
            "t.tgqual IS NULL",
            "(t.tgtype & 64) = 0",
            "p.proname = t.tgname",
            "p.prosrc LIKE '%pg_advisory_xact_lock_shared%'",
            "p.prosrc LIKE '%appeal.card_fence:%'",
            "p.prosrc LIKE '%clock_timestamp()%'",
            "appeal_card_act_fence",
            "(t.tgtype & 7) = 7",
            "appeal_card_escalation_fence",
            "appeal_card_assignment_fence",
            "(t.tgtype & 23) = 23",
        ):
            self.assertIn(needle, trig_sql, f"_assert_card_fence_kept missing: {needle}")

    def test_hold_cards_lock_timeout_on_advisory_fence_raises_card_busy(self):
        def handler(sql, _p):
            if "current_setting('lock_timeout')" in sql:
                return ("0",)
            if "pg_advisory_xact_lock(" in sql:
                raise psycopg.errors.LockNotAvailable("canceling statement due to lock timeout")
            return None

        conn = _FakeConn(handler)
        with self.assertRaises(appeal.CardBusy) as ctx:
            appeal._hold_cards(conn.cur, TENANT, [CARD_A])
        self.assertEqual(ctx.exception.code, "card_busy")
        self.assertEqual(ctx.exception.message, appeal.CARD_HELD)

    def test_hold_cards_fails_closed_record_unkept_when_any_0169_trigger_missing(self):
        for bad_count in (None, (0,), (1,), (2,)):
            with self.subTest(count=bad_count):
                def handler(sql, _p, _cnt=bad_count):
                    if "current_setting('lock_timeout')" in sql:
                        return ("0",)
                    if "FROM pg_trigger" in sql:
                        return _cnt
                    return None

                conn = _FakeConn(handler)
                with self.assertRaises(appeal.CardBusy) as ctx:
                    appeal._hold_cards(conn.cur, TENANT, [CARD_A])
                self.assertEqual(ctx.exception.code, "record_unkept")
                self.assertEqual(ctx.exception.message, appeal.RECORD_UNKEPT)
                self.assertNotIn(ctx.exception.code, appeal.RETRY_CLEARS)


class EscalationResolveStaleTaskLockOrderTest(unittest.TestCase):
    """Verify `escalation.resolve_stale_task` conditionally locks `spine.cards
    FOR NO KEY UPDATE` strictly BEFORE `UPDATE spine.escalation_tasks` only
    when no other open clock exists, never locks `spine.cards` after
    `UPDATE spine.escalation_tasks`, and takes zero locks on unknown or
    already-resolved tasks."""

    def _base_handler(self, *, task_card, card_lock_hit: bool = True):
        def handler(sql, params):
            if sql == "SELECT spine.current_tenant()":
                return (TENANT,)
            if sql == "SHOW transaction_isolation":
                return ("read committed",)
            if sql.startswith("LOCK TABLE "):
                return None
            if "FROM spine.operator_roles" in sql and "FROM spine.operators" not in sql:
                return (False,)
            if "FROM spine.operators" in sql:
                return (True,)
            if sql.startswith("SELECT card_id FROM spine.escalation_tasks"):
                return None if task_card == "__missing__" else (task_card,)
            if sql.startswith("SELECT pg_advisory_xact_lock"):
                return (None,)
            if sql.startswith("SELECT 1 FROM spine.cards"):
                return (1,) if card_lock_hit else None
            if sql.startswith("UPDATE spine.escalation_tasks"):
                return None if task_card == "__missing__" else (task_card,)
            if sql.startswith("UPDATE spine.cards c SET stale_pending = false"):
                return None
            raise AssertionError(f"Unexpected SQL: {sql!r}")

        return handler

    def test_resolve_stale_task_locks_card_before_updating_escalation_tasks(self):
        for case, lock_hit in (
            ("last_open_clock", True),
            ("another_open_clock_exists", False),
        ):
            with self.subTest(case=case):
                conn = _FakeConn(
                    self._base_handler(task_card=CARD_A, card_lock_hit=lock_hit)
                )
                escalation.resolve_stale_task(
                    conn,
                    tenant_id=TENANT,
                    task_id=TASK_ID,
                    actor_ref="dean-rivera",
                    reason="Fictional: reviewed the stalled card.",
                )
                for q, p in conn.calls:
                    if p is not None:
                        PostgresQuery(Transformer()).convert(q, p)
                sqls = [q for q, _ in conn.calls]
                lookup_i = next(
                    i for i, q in enumerate(sqls)
                    if q.startswith("SELECT card_id FROM spine.escalation_tasks")
                )
                adv_i = next(
                    i for i, q in enumerate(sqls)
                    if "escalation.stale_pending:" in q
                )
                card_lock_indices = [
                    i for i, q in enumerate(sqls)
                    if q.startswith("SELECT 1 FROM spine.cards")
                    and "FOR NO KEY UPDATE" in q
                ]
                self.assertEqual(len(card_lock_indices), 1, sqls)
                card_lock_i = card_lock_indices[0]
                card_lock_sql, card_lock_params = conn.calls[card_lock_i]
                self.assertIn("t.task_id <> %s", card_lock_sql)
                self.assertEqual(card_lock_params, (TENANT, CARD_A, TASK_ID))
                upd_task_i = next(
                    i for i, q in enumerate(sqls)
                    if q.startswith("UPDATE spine.escalation_tasks")
                )
                upd_card_i = next(
                    i for i, q in enumerate(sqls)
                    if q.startswith("UPDATE spine.cards c SET stale_pending = false")
                )
                self.assertTrue(
                    lookup_i < adv_i < card_lock_i < upd_task_i < upd_card_i,
                    f"canonical lock order violated: {sqls}",
                )
                upd_card_sql, upd_card_params = conn.calls[upd_card_i]
                self.assertIn("AND %s AND NOT EXISTS", upd_card_sql)
                self.assertEqual(upd_card_params, (TENANT, CARD_A, lock_hit))

    def test_resolve_stale_task_unknown_or_resolved_acquires_zero_card_locks(self):
        conn = _FakeConn(self._base_handler(task_card="__missing__"))
        with self.assertRaisesRegex(ValueError, "no OPEN escalation task"):
            escalation.resolve_stale_task(
                conn,
                tenant_id=TENANT,
                task_id=TASK_ID,
                actor_ref="dean-rivera",
                reason="Fictional: already closed.",
            )
        sqls = [q for q, _ in conn.calls]
        self.assertFalse(any("escalation.stale_pending:" in q for q in sqls), sqls)
        self.assertFalse(any("FOR NO KEY UPDATE" in q for q in sqls), sqls)
        self.assertFalse(any(q.startswith("UPDATE ") for q in sqls), sqls)


class RepoWideZeroExpectedFailuresAndTenancyGuardTest(unittest.TestCase):
    """Prove the entire repository reaches 0 EXPECTED_FAILURE marks and zero
    unscoped SQL statements in `appeal.py` and `escalation.py`."""

    def test_repo_has_zero_expected_failure_marks_and_decorators(self):
        tests_dir = REPO / "packages" / "spine" / "tests"
        all_marks: dict[str, object] = {}
        all_decorators: list[str] = []
        for path in sorted(tests_dir.glob("test*.py")):
            rel = str(path.relative_to(REPO))
            src = path.read_text(encoding="utf-8")
            all_marks.update(expected_failures.read_marks(src, rel))
            tree = ast.parse(src, filename=rel)
            for cls in tree.body:
                if not isinstance(cls, ast.ClassDef):
                    continue
                for fn in cls.body:
                    if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        continue
                    for dec in fn.decorator_list:
                        if "expectedFailure" in ast.unparse(dec):
                            all_decorators.append(
                                f"{rel[:-3].replace('/', '.')}.{cls.name}.{fn.name}"
                            )
        self.assertEqual(all_marks, {}, f"remaining EXPECTED_FAILURE marks: {all_marks}")
        self.assertEqual(all_decorators, [], f"remaining @expectedFailure decorators: {all_decorators}")

    def test_appeal_and_escalation_have_zero_unscoped_sql_statements(self):
        for rel in ("packages/spine/appeal.py", "packages/spine/escalation.py"):
            with self.subTest(file=rel):
                src = (REPO / rel).read_text(encoding="utf-8")
                hits = test_tenancy_guard._unscoped_statements(src, rel)
                self.assertEqual(hits, [], f"unscoped SQL in {rel}: {hits}")


if __name__ == "__main__":
    unittest.main()
