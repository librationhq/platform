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
from datetime import datetime, timedelta, timezone
from unittest import mock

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
            self.assertIn("hashtextextended(", body)
            self.assertIn("clock_timestamp()", body)
            self.assertEqual(
                live_guard.audit_sql_definition(body, context=f"0169_body_{idx}"),
                [],
            )

        # Trigger 1 specifics: gated strictly to contested-eligible acts
        # matching `appeal._NON_CONTESTED_ACTS` and human/assign.assigned acts,
        # skips appeal.answered/routed, checks NEW.created_at = now(), and only
        # bumps to clock_timestamp() when non-read-committed OR tenant has an
        # appeal (preserving same-tx tied seals on un-appealed campuses).
        b1 = " ".join(bodies[0].split())
        self.assertIn("IF NEW.card_id IS NOT NULL", b1)
        self.assertIn("pg_advisory_xact_lock_shared(", b1)
        self.assertIn("'appeal.card_fence:' || NEW.tenant_id::text || ':' || NEW.card_id::text", b1)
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
        self.assertIn("current_setting('transaction_isolation') <> 'read committed'", b1)
        self.assertIn("EXISTS ( SELECT 1 FROM spine.appeals a WHERE a.tenant_id = NEW.tenant_id )", b1)
        self.assertIn("NEW.created_at := clock_timestamp();", b1)

        # Trigger 2 specifics: gates on card_id & resolved_by change, acquires
        # EXCLUSIVE `appeal.esc_fence:` (matching `appeal._hold_cards` SHARED
        # `appeal.esc_fence:` strictly before `spine.cards` so `resolve_stale_task`
        # keeps exact `escalation_tasks -> cards` lock order with zero deadlock),
        # and stamps GREATEST(clock_timestamp(), NEW.opened_at).
        b2 = " ".join(bodies[1].split())
        self.assertIn("NEW.card_id IS NOT NULL", b2)
        self.assertIn("NEW.resolved_by IS NOT NULL", b2)
        self.assertIn("pg_advisory_xact_lock(", b2)
        self.assertNotIn("pg_advisory_xact_lock_shared(", b2)
        self.assertIn("'appeal.esc_fence:' || NEW.tenant_id::text || ':' || NEW.card_id::text", b2)
        self.assertIn("TG_OP = 'INSERT'", b2)
        self.assertIn("OLD.resolved_by IS NULL", b2)
        self.assertIn("NEW.resolved_at = now()", b2)
        self.assertIn("NEW.resolved_at := GREATEST(clock_timestamp(), NEW.opened_at);", b2)

        # Trigger 3 specifics: gates on card_id & assignment/ack changes,
        # acquires SHARED `appeal.card_fence:`, samples v_now once and caps
        # assigned_at with v_cap (LEAST against explicit non-default
        # acknowledged_at / escalated_at) so 0049 CHECKs hold even when
        # acknowledged_at/escalated_at is set in the same stmt.
        b3 = " ".join(bodies[2].split())
        self.assertIn("NEW.card_id IS NOT NULL", b3)
        self.assertIn("pg_advisory_xact_lock_shared(", b3)
        self.assertIn("'appeal.card_fence:' || NEW.tenant_id::text || ':' || NEW.card_id::text", b3)
        self.assertIn("NEW.assignee_ref IS DISTINCT FROM OLD.assignee_ref", b3)
        self.assertIn("v_now timestamptz;", b3)
        self.assertIn("v_cap timestamptz;", b3)
        self.assertIn("v_now := clock_timestamp();", b3)
        self.assertIn("v_cap := v_now;", b3)
        self.assertIn("v_cap := LEAST(v_cap, NEW.acknowledged_at);", b3)
        self.assertIn("v_cap := LEAST(v_cap, NEW.escalated_at);", b3)
        self.assertIn("IF NEW.assigned_at = now() AND v_cap >= NEW.assigned_at THEN NEW.assigned_at := v_cap; END IF;", b3)
        self.assertIn("NEW.acknowledged_at := GREATEST(v_now, COALESCE(NEW.assigned_at, v_now));", b3)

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
        # 1. `_hold_cards` (BEFORE `_locked`) acquires ONLY SHARED locks:
        #    `esc_fence [SHARED] -> cards [FOR SHARE] -> reports [FOR SHARE]`
        #    and NEVER takes an exclusive advisory lock before `_locked`
        #    (so concurrent `answer_appeal`/`take_over_appeal` queue at
        #    `_locked` in exact arrival order — `test_G2`, `test_G2b`).
        prior = appeal._hold_cards(conn.cur, TENANT, [CARD_B, CARD_A, CARD_B])
        self.assertEqual(prior, "250ms")
        hold_sqls = [q for q, _ in conn.calls]
        self.assertFalse(
            any("pg_advisory_xact_lock(" in q for q in hold_sqls),
            f"_hold_cards must take ONLY shared locks before _locked: {hold_sqls}",
        )
        esc_calls = [
            (i, q, p) for i, (q, p) in enumerate(conn.calls)
            if "pg_advisory_xact_lock_shared(" in q and "appeal.esc_fence:" in q
        ]
        self.assertEqual(len(esc_calls), 2, esc_calls)
        self.assertEqual([p for _, _, p in esc_calls], [(TENANT, CARD_A), (TENANT, CARD_B)])
        for _, eq, _ in esc_calls:
            self.assertIn(
                "'appeal.esc_fence:' || (%s::uuid)::text || ':' || (%s::uuid)::text",
                eq,
            )
        set_idx = next(
            i for i, (q, p) in enumerate(conn.calls)
            if "set_config('lock_timeout'" in q and p == (f"{appeal.SETTLE_SECONDS * 1000}ms",)
        )
        cards_idx = next(i for i, q in enumerate(hold_sqls) if "FROM spine.cards" in q and "FOR SHARE" in q)
        reports_idx = next(i for i, q in enumerate(hold_sqls) if "FROM spine.reports" in q and "FOR SHARE" in q)
        restore_idx = next(
            i for i, (q, p) in enumerate(conn.calls)
            if "set_config('lock_timeout'" in q and p == ("250ms",)
        )
        self.assertTrue(
            set_idx < esc_calls[0][0] < esc_calls[1][0] < cards_idx < reports_idx < restore_idx,
            hold_sqls,
        )

        # 2. `_fence_cards` (IMMEDIATELY AFTER `_locked`) acquires EXCLUSIVE
        #    `appeal.card_fence:` sorted under `lock_timeout`, restores `prior`,
        #    and verifies all 3 `0169` triggers via `_assert_card_fence_kept`.
        start_fence = len(conn.calls)
        appeal._fence_cards(
            conn.cur, TENANT, [CARD_B, CARD_A, CARD_B], prior_lock_timeout=prior
        )
        fence_slice = conn.calls[start_fence:]
        fence_sqls = [q for q, _ in fence_slice]
        # Verify psycopg3 parameter adaptation on every parameterized query
        for q, p in conn.calls:
            if p is not None:
                PostgresQuery(Transformer()).convert(q, p)

        f_set_idx = next(
            i for i, (q, p) in enumerate(fence_slice)
            if "set_config('lock_timeout'" in q and p == (f"{appeal.SETTLE_SECONDS * 1000}ms",)
        )
        fence_calls = [
            (i, q, p) for i, (q, p) in enumerate(fence_slice)
            if q.startswith("SELECT pg_advisory_xact_lock(") and "appeal.card_fence:" in q
        ]
        self.assertEqual(len(fence_calls), 2, fence_calls)
        self.assertEqual([p for _, _, p in fence_calls], [(TENANT, CARD_A), (TENANT, CARD_B)])
        f_restore_idx = next(
            i for i, (q, p) in enumerate(fence_slice)
            if "set_config('lock_timeout'" in q and p == ("250ms",)
        )
        trig_idx = next(i for i, q in enumerate(fence_sqls) if "FROM pg_trigger" in q)
        self.assertTrue(
            f_set_idx < fence_calls[0][0] < fence_calls[1][0] < f_restore_idx < trig_idx,
            fence_sqls,
        )
        # Verify trigger check enforces ENABLE ALWAYS (`tgenabled = 'A'`),
        # pg_proc body integrity (including per-trigger lock mode & namespace),
        # tgqual IS NULL, tgattr empty, non-INSTEAD OF, and exact tgtype bitmasks
        trig_sql, trig_params = fence_slice[trig_idx]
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
            "t.tgattr = ''::int2vector",
            "(t.tgtype & 64) = 0",
            "p.proname = t.tgname",
            "p.prosrc LIKE '%pg_advisory_xact_lock_shared%'",
            "p.prosrc LIKE '%appeal.card_fence:%'",
            "p.prosrc LIKE '%pg_advisory_xact_lock(%'",
            "p.prosrc LIKE '%appeal.esc_fence:%'",
            "p.prosrc LIKE '%clock_timestamp()%'",
            "appeal_card_act_fence",
            "(t.tgtype & 7) = 7",
            "appeal_card_escalation_fence",
            "appeal_card_assignment_fence",
            "(t.tgtype & 23) = 23",
        ):
            self.assertIn(needle, trig_sql, f"_assert_card_fence_kept missing: {needle}")
        # Verify explicit UUID casts on advisory fence key operands ([P0-1])
        for _, fq, _ in fence_calls:
            self.assertIn(
                "'appeal.card_fence:' || (%s::uuid)::text || ':' || (%s::uuid)::text",
                fq,
                f"advisory fence SQL missing explicit uuid casts: {fq}",
            )

    def test_hold_cards_lock_timeout_on_advisory_fence_raises_card_busy(self):
        # Lock timeout on esc_fence inside _hold_cards -> CardBusy("card_busy")
        def esc_handler(sql, _p):
            if "current_setting('lock_timeout')" in sql:
                return ("0",)
            if "pg_advisory_xact_lock_shared(" in sql and "appeal.esc_fence:" in sql:
                raise psycopg.errors.LockNotAvailable("canceling statement due to lock timeout")
            return None

        conn_esc = _FakeConn(esc_handler)
        with self.assertRaises(appeal.CardBusy) as ctx_esc:
            appeal._hold_cards(conn_esc.cur, TENANT, [CARD_A])
        self.assertEqual(ctx_esc.exception.code, "card_busy")
        self.assertEqual(ctx_esc.exception.message, appeal.CARD_HELD)

        # Lock timeout on card_fence inside _fence_cards -> CardBusy("card_busy")
        def card_handler(sql, _p):
            if "current_setting('lock_timeout')" in sql:
                return ("0",)
            if "pg_advisory_xact_lock(" in sql and "appeal.card_fence:" in sql:
                raise psycopg.errors.LockNotAvailable("canceling statement due to lock timeout")
            return None

        conn_card = _FakeConn(card_handler)
        with self.assertRaises(appeal.CardBusy) as ctx_card:
            appeal._fence_cards(conn_card.cur, TENANT, [CARD_A])
        self.assertEqual(ctx_card.exception.code, "card_busy")
        self.assertEqual(ctx_card.exception.message, appeal.CARD_HELD)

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
                    appeal._fence_cards(conn.cur, TENANT, [CARD_A])
                self.assertEqual(ctx.exception.code, "record_unkept")
                self.assertEqual(ctx.exception.message, appeal.RECORD_UNKEPT)
                self.assertNotIn(ctx.exception.code, appeal.RETRY_CLEARS)

    def test_answer_and_take_over_acquire_hold_cards_then_locked_then_fence_cards(self):
        """Cluster 3 regression guard: `answer_appeal` and `take_over_appeal`
        MUST call `_hold_cards` (shared locks only) -> `_locked` (`appeals FOR
        UPDATE`) -> `_fence_cards` (exclusive `appeal.card_fence:` + 0169
        trigger check) in that exact order so concurrent seats on the same
        appeal serialize at `_locked` (`test_G2`, `test_G2b`)."""
        for fn_name in ("answer_appeal", "take_over_appeal"):
            with self.subTest(fn=fn_name):
                events: list[str] = []

                def handler(sql, _p):
                    if sql == "SELECT spine.current_tenant()":
                        return (TENANT,)
                    if sql == "SHOW transaction_isolation":
                        return ("read committed",)
                    if "FROM spine.appeals" in sql and "concerns->'emergency'->>'card_id'" in sql:
                        return (None,)
                    return None

                conn = _FakeConn(handler)

                def rec_hold(_cur, _t, _cards):
                    events.append("hold_cards")
                    return "0"

                def rec_locked(_cur, _t, _aid):
                    events.append("locked")
                    return ("routed", "ops-lead", CARD_A, True, OPENED_AT, "ops-lead", False, None)

                def rec_fence(_cur, _t, _cards, *, prior_lock_timeout=None):
                    events.append("fence_cards")
                    raise LookupError("stop after fence_cards")

                with (
                    mock.patch.object(appeal, "_settle", return_value=(CARD_A, True)),
                    mock.patch.object(appeal, "_lock_shield_directory"),
                    mock.patch.object(appeal, "_hold_cards", rec_hold),
                    mock.patch.object(appeal, "_locked", rec_locked),
                    mock.patch.object(appeal, "_fence_cards", rec_fence),
                ):
                    with self.assertRaisesRegex(LookupError, "stop after fence_cards"):
                        if fn_name == "answer_appeal":
                            appeal.answer_appeal(
                                conn, tenant_id=TENANT, appeal_id=APPEAL_ID,
                                by="ops-lead", outcome="handling_stands",
                                reason="Fictional: verified.",
                            )
                        else:
                            appeal.take_over_appeal(
                                conn, tenant_id=TENANT, appeal_id=APPEAL_ID,
                                by="dean-rivera", reason="Fictional: taking over.",
                            )
                self.assertEqual(events, ["hold_cards", "locked", "fence_cards"])

    def test_canonical_uuid_enforced_for_tenant_and_cards_in_settle_hold_answer_take_over(self):
        """[P0-1] Non-canonical (uppercase, braced, 32-hex) tenant_id and
        card_id values are canonicalized to lowercase hyphenated UUIDs in
        `_settle`, `_hold_cards`, `answer_appeal`, `take_over_appeal`, and
        `console_api` so advisory-fence hashes can never diverge."""
        variants = (
            ("uppercase", TENANT.upper(), CARD_A.upper()),
            ("braced", f"{{{TENANT}}}", f"{{{CARD_A}}}"),
            ("hex32", TENANT.replace("-", ""), CARD_A.replace("-", "")),
        )
        for label, raw_t, raw_c in variants:
            with self.subTest(variant=label):
                # _settle canonicalizes tenant_id before SQL
                conn = _FakeConn(
                    lambda sql, _p: (TENANT,)
                    if sql == "SELECT spine.current_tenant()"
                    else (CARD_A, True, OPENED_AT, "routed", False, None, False)
                )
                self.assertEqual(appeal._settle(conn, raw_t, APPEAL_ID, by="ops-lead"), (CARD_A, True))
                appeal_q = next(
                    (q, p) for q, p in conn.calls
                    if "FROM spine.appeals a LEFT JOIN spine.cards c" in q
                )
                self.assertEqual(appeal_q[1], (TENANT, APPEAL_ID))

                # _hold_cards and _fence_cards canonicalize tenant_id and card_ids before SQL
                conn_h = _FakeConn(
                    lambda sql, _p: ("0",)
                    if "current_setting('lock_timeout')" in sql
                    else (3,)
                    if "FROM pg_trigger" in sql
                    else None
                )
                prior = appeal._hold_cards(conn_h.cur, raw_t, [raw_c, CARD_A])
                appeal._fence_cards(conn_h.cur, raw_t, [raw_c, CARD_A], prior_lock_timeout=prior)
                esc_calls = [
                    (q, p) for q, p in conn_h.calls
                    if "pg_advisory_xact_lock_shared(" in q and "appeal.esc_fence:" in q
                ]
                self.assertEqual(len(esc_calls), 1, esc_calls)
                self.assertEqual(esc_calls[0][1], (TENANT, CARD_A))
                self.assertIn(
                    "'appeal.esc_fence:' || (%s::uuid)::text || ':' || (%s::uuid)::text",
                    esc_calls[0][0],
                )
                fence_calls = [
                    (q, p) for q, p in conn_h.calls
                    if q.startswith("SELECT pg_advisory_xact_lock(") and "appeal.card_fence:" in q
                ]
                self.assertEqual(len(fence_calls), 1, fence_calls)
                self.assertEqual(fence_calls[0][1], (TENANT, CARD_A))
                self.assertIn(
                    "'appeal.card_fence:' || (%s::uuid)::text || ':' || (%s::uuid)::text",
                    fence_calls[0][0],
                )
                for q, p in conn_h.calls:
                    if p is not None:
                        PostgresQuery(Transformer()).convert(q, p)

        # Invalid tenant_id / card_id fails closed BEFORE touching the DB
        conn_bad = _FakeConn(lambda _s, _p: (_ for _ in ()).throw(AssertionError("DB must not be called")))
        with self.assertRaises(ValueError):
            appeal._settle(conn_bad, "not-a-uuid", APPEAL_ID, by="ops-lead")
        with self.assertRaises(ValueError):
            appeal._hold_cards(conn_bad.cur, "not-a-uuid", [CARD_A])
        with self.assertRaises(ValueError):
            appeal._hold_cards(conn_bad.cur, TENANT, ["not-a-uuid"])
        with self.assertRaises(ValueError):
            appeal._fence_cards(conn_bad.cur, "not-a-uuid", [CARD_A])
        with self.assertRaises(ValueError):
            appeal._fence_cards(conn_bad.cur, TENANT, ["not-a-uuid"])
        with self.assertRaises(ValueError):
            appeal.answer_appeal(
                conn_bad, tenant_id="not-a-uuid", appeal_id=APPEAL_ID,
                by="ops-lead", outcome="handling_stands",
                reason="Fictional: checked.",
            )
        with self.assertRaises(ValueError):
            appeal.take_over_appeal(
                conn_bad, tenant_id="not-a-uuid", appeal_id=APPEAL_ID,
                by="dean-rivera", reason="Fictional: taking over.",
            )
        self.assertEqual(conn_bad.calls, [])

        # answer_appeal and take_over_appeal canonicalize tenant_id before _settle
        seen_tenants: list[str] = []

        def fake_settle(_conn, t_id, _a_id, *, by=None):
            seen_tenants.append(t_id)
            raise LookupError("stop after settle")

        with mock.patch.object(appeal, "_settle", fake_settle):
            with self.assertRaises(LookupError):
                appeal.answer_appeal(
                    conn_bad, tenant_id=TENANT.upper(), appeal_id=APPEAL_ID,
                    by="ops-lead", outcome="handling_stands",
                    reason="Fictional: checked.",
                )
            with self.assertRaises(LookupError):
                appeal.take_over_appeal(
                    conn_bad, tenant_id=f"{{{TENANT}}}", appeal_id=APPEAL_ID,
                    by="dean-rivera", reason="Fictional: taking over.",
                )
        self.assertEqual(seen_tenants, [TENANT, TENANT])

        # console_api.py binds and canonicalizes tenant_id from the witnessed
        # operator (#3290) in both appeal endpoints; _operator_tenant_id
        # delegates to _canonical_tenant_id -> require_canonical_uuid.
        console_src = (REPO / "packages" / "spine" / "api" / "console_api.py").read_text(encoding="utf-8")
        tree = ast.parse(console_src, filename="packages/spine/api/console_api.py")
        defs = {
            n.name: ast.unparse(n)
            for n in tree.body
            if isinstance(n, ast.FunctionDef)
        }
        for fn_name in ("console_answer_appeal", "console_take_over_appeal"):
            self.assertIn(
                "tenant_id = _operator_tenant_id(operator)",
                defs[fn_name],
                f"{fn_name} must derive canonical tenant_id from the witnessed operator",
            )
        self.assertIn(
            "_canonical_tenant_id(",
            defs["_operator_tenant_id"],
            "_operator_tenant_id must delegate to _canonical_tenant_id",
        )
        self.assertIn(
            "require_canonical_uuid(",
            defs["_canonical_tenant_id"],
            "_canonical_tenant_id must delegate to require_canonical_uuid",
        )

    def test_post_lock_clock_timestamp_in_route_snapshot_and_open_appeal(self):
        """[P0-2] `_route` and `_capture_open_snapshot` pass `(SELECT ts FROM _clk)`
        as `since` (never bare `now()`) and capture `_clk.ts` into
        `open_snapshot['opened_at']`; `open_appeal` writes that exact post-lock
        `opened_at` to `spine.appeals.created_at`, `appeal.opened`, and
        `appeal.routed`."""
        ts_open = datetime(2026, 12, 22, 14, 15, 0, 123456, tzinfo=timezone.utc)

        # 1. Plain & elevated `_route(..., _snapshot_out=snap)`
        for elevated in (False, True):
            with self.subTest(path="route", elevated=elevated):
                def handler(sql, _p, _elev=elevated):
                    if "SELECT EXISTS (SELECT 1 FROM spine.reports r" in sql:
                        return (_elev, None)
                    if "WITH _clk AS MATERIALIZED" in sql:
                        if _elev:
                            return ([["op-1", "shield-one"]], ["ops-lead"], ["sid-1"], ts_open)
                        return ("okafor-oncall", ["ops-lead"], ["sid-1"], ts_open)
                    return ("__rows__", [])

                conn = _FakeConn(handler)
                snap: dict = {}
                holder = appeal._route(
                    conn.cur, TENANT, CARD_A, anchored=True,
                    _shield_dir_locked=True, _snapshot_out=snap,
                )
                self.assertEqual(holder, "shield-one" if elevated else "okafor-oncall")
                self.assertEqual(snap.get("opened_at"), ts_open)
                self.assertEqual(snap.get("row_acts"), ["ops-lead"])
                self.assertEqual(snap.get("clock_ahead_sids"), ["sid-1"])
                clk_sql, clk_params = next(
                    (q, p) for q, p in conn.calls if "WITH _clk AS MATERIALIZED" in q
                )
                PostgresQuery(Transformer()).convert(clk_sql, clk_params)
                self.assertNotIn("now()", clk_sql, "route _clk query must use (SELECT ts FROM _clk), not now()")
                after_clk = clk_sql.split("AS ts)", 1)[1]
                self.assertNotIn("clock_timestamp()", after_clk)
                self.assertIn("_clk.ts", after_clk)

        # 2. Fallback `_capture_open_snapshot`
        conn_cap = _FakeConn(
            lambda sql, _p: (["ops-lead"], ["sid-2"], ts_open)
            if "WITH _clk AS MATERIALIZED" in sql else None
        )
        snap_cap: dict = {}
        appeal._capture_open_snapshot(conn_cap.cur, TENANT, CARD_A, snap_cap)
        self.assertEqual(snap_cap.get("opened_at"), ts_open)
        cap_sql, cap_params = conn_cap.calls[0]
        PostgresQuery(Transformer()).convert(cap_sql, cap_params)
        self.assertNotIn("now()", cap_sql)
        self.assertIn("_clk.ts", cap_sql.split("AS ts)", 1)[1])

        # 3. `open_appeal` anchored: propagates `opened_at` from `_route` to
        #    `spine.appeals.created_at`, `appeal.opened`, and `appeal.routed`
        ts_anchored = datetime(2026, 12, 22, 14, 16, 0, 654321, tzinfo=timezone.utc)
        report_id = "20000000-0000-4000-8000-000000000099"

        def fake_route_anchored(_cur, _t, _c, *, _snapshot_out=None, **_kw):
            if _snapshot_out is not None:
                _snapshot_out["captured"] = True
                _snapshot_out["row_acts"] = []
                _snapshot_out["clock_ahead_sids"] = []
                _snapshot_out["opened_at"] = ts_anchored
            return "okafor-oncall"

        def open_handler_anchored(sql, _p):
            if sql == "SELECT spine.current_tenant()":
                return (TENANT,)
            if sql == "SHOW transaction_isolation":
                return ("read committed",)
            if "INSERT INTO spine.appeals" in sql:
                return (APPEAL_ID,)
            return ("__rows__", [])

        conn_open = _FakeConn(open_handler_anchored)
        with (
            mock.patch.object(appeal, "_proved", return_value=(CARD_A, "verified")),
            mock.patch.object(appeal, "_same_words", return_value=None),
            mock.patch.object(appeal, "_route", fake_route_anchored),
            mock.patch.object(appeal, "start_appeal_clock", return_value=None),
        ):
            res = appeal.open_appeal(
                conn_open,
                tenant_id=TENANT,
                by=None,
                words="Fictional: the hallway lights are still out.",
                report_id=report_id,
            )
        self.assertEqual(res["appeal_id"], APPEAL_ID)
        appeals_ins = next((q, p) for q, p in conn_open.calls if "INSERT INTO spine.appeals" in q)
        self.assertIn("created_at", appeals_ins[0])
        self.assertEqual(appeals_ins[1][-1], ts_anchored)
        staged = [(q, p) for q, p in conn_open.calls if "INSERT INTO spine.event_staging" in q]
        self.assertEqual(len(staged), 2, staged)
        for q, p in staged:
            self.assertIn("created_at", q)
            self.assertEqual(p[-1], ts_anchored)
            PostgresQuery(Transformer()).convert(q, p)
        PostgresQuery(Transformer()).convert(appeals_ins[0], appeals_ins[1])

        # 4. `open_appeal` un-anchored: samples `SELECT clock_timestamp()` and
        #    propagates it to `spine.appeals`, `appeal.opened`, `appeal.routed`
        ts_unanchored = datetime(2026, 12, 22, 14, 17, 0, 111111, tzinfo=timezone.utc)

        def open_handler_unanchored(sql, _p):
            if sql == "SELECT spine.current_tenant()":
                return (TENANT,)
            if sql == "SHOW transaction_isolation":
                return ("read committed",)
            if "INSERT INTO spine.cards" in sql:
                return (CARD_A,)
            if sql == "SELECT clock_timestamp()":
                return (ts_unanchored,)
            if "INSERT INTO spine.appeals" in sql:
                return (APPEAL_ID,)
            return ("__rows__", [])

        conn_un = _FakeConn(open_handler_unanchored)
        with (
            mock.patch.object(appeal, "_same_words", return_value=None),
            mock.patch.object(appeal, "_route", return_value="okafor-oncall"),
            mock.patch.object(appeal, "start_appeal_clock", return_value=None),
        ):
            res_un = appeal.open_appeal(
                conn_un,
                tenant_id=TENANT,
                by="member-fictional-1",
                words="Fictional: I should have been notified.",
                where="North Hall (fictional)",
                when="2026-12-22 10:00",
            )
        self.assertEqual(res_un["appeal_id"], APPEAL_ID)
        appeals_ins_un = next((q, p) for q, p in conn_un.calls if "INSERT INTO spine.appeals" in q)
        self.assertIn("created_at", appeals_ins_un[0])
        self.assertEqual(appeals_ins_un[1][-1], ts_unanchored)
        staged_un = [(q, p) for q, p in conn_un.calls if "INSERT INTO spine.event_staging" in q]
        self.assertEqual(len(staged_un), 2, staged_un)
        for q, p in staged_un:
            self.assertIn("created_at", q)
            self.assertEqual(p[-1], ts_unanchored)
            PostgresQuery(Transformer()).convert(q, p)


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

    def test_resolve_stale_task_preserves_task_then_card_lock_order(self):
        """Cluster 1 regression guard: `resolve_stale_task` MUST update
        `spine.escalation_tasks` FIRST (where Trigger 2 takes exclusive
        `appeal.esc_fence:`), then `escalation.stale_pending`, then
        `spine.cards FOR NO KEY UPDATE`, then `UPDATE spine.cards`. Never lock
        `spine.cards` before `UPDATE spine.escalation_tasks` (preserves press/
        yield, living-audience W5, and operator_commands lock order)."""
        conn = _FakeConn(self._base_handler(task_card=CARD_A))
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
        upd_task_i = next(
            i for i, q in enumerate(sqls)
            if q.startswith("UPDATE spine.escalation_tasks")
        )
        adv_i = next(
            i for i, q in enumerate(sqls)
            if "escalation.stale_pending:" in q
        )
        card_lock_i = next(
            i for i, q in enumerate(sqls)
            if q.startswith("SELECT 1 FROM spine.cards")
            and "FOR NO KEY UPDATE" in q
        )
        upd_card_i = next(
            i for i, q in enumerate(sqls)
            if q.startswith("UPDATE spine.cards c SET stale_pending = false")
        )
        self.assertTrue(
            upd_task_i < adv_i < card_lock_i < upd_card_i,
            f"resolve_stale_task must keep task -> stale_pending -> cards order: {sqls}",
        )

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
        self.assertFalse(any(q.startswith("UPDATE spine.cards") for q in sqls), sqls)


class AppealClockOpenedAtSyncTest(unittest.TestCase):
    """R6 witness: `open_appeal` forwards post-lock `opened_at` to
    `escalation.start_appeal_clock`, which clamps future door times against
    `LEAST(clock_timestamp(), opened_at, received)` so `appeal_clocks.started_at`
    matches `appeals.created_at` (never backdated to transaction-start `now()`),
    while preserving legacy 4-tuple SQL when `opened_at is None` and failing
    closed on invalid `opened_at` before SQL."""

    def test_open_appeal_forwards_exact_opened_at_to_start_appeal_clock(self):
        ts_anchored = datetime(2026, 12, 22, 16, 59, 56, 150445, tzinfo=timezone.utc)
        report_id = "20000000-0000-4000-8000-000000000099"
        prov = {
            "source": "member_web",
            "chain": "direct",
            "time": "2026-12-22T17:59:56+00:00",
        }

        def fake_route(_cur, _t, _c, *, _snapshot_out=None, **_kw):
            if _snapshot_out is not None:
                _snapshot_out["captured"] = True
                _snapshot_out["row_acts"] = []
                _snapshot_out["clock_ahead_sids"] = []
                _snapshot_out["opened_at"] = ts_anchored
            return "okafor-oncall"

        def open_handler(sql, _p):
            if sql == "SELECT spine.current_tenant()":
                return (TENANT,)
            if sql == "SHOW transaction_isolation":
                return ("read committed",)
            if "INSERT INTO spine.appeals" in sql:
                return (APPEAL_ID,)
            return ("__rows__", [])

        conn = _FakeConn(open_handler)
        clock_calls: list[dict] = []

        def capture_clock(_cur, **kwargs):
            clock_calls.append(kwargs)

        with (
            mock.patch.object(appeal, "_proved", return_value=(CARD_A, "verified")),
            mock.patch.object(appeal, "_same_words", return_value=None),
            mock.patch.object(appeal, "_route", fake_route),
            mock.patch.object(appeal, "start_appeal_clock", side_effect=capture_clock),
        ):
            appeal.open_appeal(
                conn,
                tenant_id=TENANT,
                by=None,
                words="Fictional: the hallway lights are still out.",
                report_id=report_id,
                provenance=prov,
            )

        self.assertEqual(len(clock_calls), 1)
        self.assertEqual(
            clock_calls[0],
            {
                "tenant_id": TENANT,
                "appeal_id": APPEAL_ID,
                "provenance": prov,
                "opened_at": ts_anchored,
            },
        )
        appeals_ins = next((q, p) for q, p in conn.calls if "INSERT INTO spine.appeals" in q)
        self.assertEqual(appeals_ins[1][-1], ts_anchored)

    def test_start_appeal_clock_with_opened_at_clamps_to_clock_timestamp_and_opened_at(self):
        opened_plus2 = datetime(2026, 12, 22, 18, 59, 56, 150445, tzinfo=timezone(timedelta(hours=2)))
        expected_utc_opened = datetime(2026, 12, 22, 16, 59, 56, 150445, tzinfo=timezone.utc)
        future_iso = "2026-12-22T17:59:56+00:00"
        expected_received = datetime(2026, 12, 22, 17, 59, 56, tzinfo=timezone.utc)

        conn = _FakeConn(lambda _s, _p: None)
        escalation.start_appeal_clock(
            conn.cur,
            tenant_id=TENANT,
            appeal_id=APPEAL_ID,
            provenance={"source": "member_web", "time": future_iso},
            opened_at=opened_plus2,
        )
        self.assertEqual(len(conn.calls), 1)
        sql, params = conn.calls[0]
        self.assertEqual(
            sql,
            "INSERT INTO spine.appeal_clocks (tenant_id, appeal_id, started_at) "
            "VALUES (%s, %s, GREATEST(LEAST(clock_timestamp(), %s::timestamptz, "
            "%s::timestamptz), %s::timestamptz))",
        )
        self.assertEqual(
            params,
            (TENANT, APPEAL_ID, expected_utc_opened, expected_received, escalation.APPEAL_INSTANTS[0]),
        )
        self.assertIs(type(params[2]), datetime)
        self.assertIs(params[2].tzinfo, timezone.utc)
        PostgresQuery(Transformer()).convert(sql, params)

    def test_start_appeal_clock_with_opened_at_none_preserves_legacy_4_tuple_sql(self):
        conn = _FakeConn(lambda _s, _p: None)
        escalation.start_appeal_clock(
            conn.cur,
            tenant_id=TENANT,
            appeal_id=APPEAL_ID,
            provenance={"time": "2026-12-22T17:59:56+00:00"},
            opened_at=None,
        )
        self.assertEqual(len(conn.calls), 1)
        sql, params = conn.calls[0]
        self.assertEqual(
            sql,
            "INSERT INTO spine.appeal_clocks (tenant_id, appeal_id, started_at) "
            "VALUES (%s, %s, GREATEST(LEAST(now(), %s::timestamptz), "
            "%s::timestamptz))",
        )
        self.assertEqual(len(params), 4)
        self.assertEqual(
            params,
            (TENANT, APPEAL_ID, datetime(2026, 12, 22, 17, 59, 56, tzinfo=timezone.utc), escalation.APPEAL_INSTANTS[0]),
        )
        PostgresQuery(Transformer()).convert(sql, params)

    def test_start_appeal_clock_rejects_invalid_opened_at_before_sql(self):
        class _DtSub(datetime):
            pass

        class _BadOffsetTz(timezone.__base__):
            def utcoffset(self, dt):
                return timedelta(hours=20)

            def tzname(self, dt):
                return "BAD"

            def dst(self, dt):
                return timedelta(0)

        bad_values = (
            ("naive", datetime(2026, 12, 22, 16, 59, 56)),
            ("dt_subclass", _DtSub(2026, 12, 22, 16, 59, 56, tzinfo=timezone.utc)),
            ("bad_offset", datetime(2026, 12, 22, 16, 59, 56, tzinfo=_BadOffsetTz())),
            ("str", "2026-12-22T16:59:56+00:00"),
            ("int", 1700000000),
        )
        for label, bad in bad_values:
            with self.subTest(opened_at=label):
                conn = _FakeConn(
                    lambda _s, _p: (_ for _ in ()).throw(AssertionError("SQL must not run on bad opened_at"))
                )
                with self.assertRaises(ValueError):
                    escalation.start_appeal_clock(
                        conn.cur,
                        tenant_id=TENANT,
                        appeal_id=APPEAL_ID,
                        provenance=None,
                        opened_at=bad,
                    )
                self.assertEqual(conn.calls, [])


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
