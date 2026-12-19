"""Regression and SQL-contract tests for issue #2635 on tools/ac5_collector.py.

No database is imported here so `road/check-fast` executes these tests on every
change. Live PostgreSQL 18 / non-superuser `spine_app` RLS witnesses live in
`test_ac5_collector_2635_db.py`.

Fictional data only.
"""
from __future__ import annotations

import os
import re
import sqlite3
import unittest
from contextlib import nullcontext
from importlib import import_module
from unittest.mock import MagicMock, patch

from packages.spine import roles
from packages.spine.console.queue import QueuePage
from packages.spine.tests.sqltext import strip_comments
from tools import ac5_collector as collector, ac5_qualification as qualifier

api = import_module("packages.spine.api.app")
console_session = import_module("packages.spine.api.session")

TENANT = "00000000-0000-4000-8000-000000000001"
OTHER_TENANT = "00000000-0000-4000-8000-000000000002"

EXPECTED_DEGRADED_FLOOR_CAUSES = frozenset({
    "transport_error",
    "first_progress",
    "hard_timeout",
    "not_dispatched",
    "card_deadline",
})
EXPECTED_ASSIGNED_CAUSES = (
    frozenset({"refusal", "breaker_open"}) | EXPECTED_DEGRADED_FLOOR_CAUSES
)


def _norm_sql(sql: str) -> str:
    return " ".join(strip_comments(sql).split())


def _extract_quoted_literals(fragment: str) -> list[str]:
    return re.findall(r"'([^']+)'", fragment)


def _sqlite_directory_conn(db: sqlite3.Connection, executed: list[str]):
    """Run `collect_database_run`'s real operator-seat SQL against SQLite."""
    state = {"tenant": None, "next_row": None}

    class _Cur:
        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

        def execute(self, sql, params=()):
            executed.append(sql)
            if "set_config('app.tenant_id'" in sql:
                state["tenant"] = params[0] if params else None
                state["next_row"] = (state["tenant"],)
            elif "spine.current_tenant()" in sql or "current_setting('app.tenant_id'" in sql:
                state["next_row"] = (state["tenant"],)
            elif "FROM spine.tenants" in sql:
                state["next_row"] = (True,)
            elif "FROM spine.operators" in sql:
                translated = (
                    sql.replace("spine.", "")
                    .replace("::text", "")
                    .replace("%s", "?")
                )
                row = db.execute(translated, params).fetchone()
                state["next_row"] = row
            else:
                state["next_row"] = None

        def fetchone(self):
            return state["next_row"]

    conn = MagicMock()
    conn.cursor.side_effect = lambda *a, **kw: _Cur()
    return conn


def _memory_sqlite() -> sqlite3.Connection:
    return sqlite3.connect(":memory:")


class Ac5Collector2635Contracts(unittest.TestCase):
    def _build_fictional_directory(self) -> sqlite3.Connection:
        db = _memory_sqlite()
        self.addCleanup(db.close)
        db.execute(
            "CREATE TABLE operators ("
            "operator_id TEXT PRIMARY KEY, tenant_id TEXT NOT NULL, "
            "handle TEXT NOT NULL, active INTEGER NOT NULL)"
        )
        db.execute(
            "CREATE TABLE operator_roles ("
            "tenant_id TEXT NOT NULL, handle TEXT NOT NULL, role TEXT NOT NULL)"
        )
        db.executemany(
            "INSERT INTO operators (operator_id, tenant_id, handle, active) VALUES (?, ?, ?, ?)",
            [
                ("00000000-0000-4000-8000-000000000001", TENANT, "shield-officer", 1),
                ("00000000-0000-4000-8000-000000000002", TENANT, "shield-backup", 1),
                ("00000000-0000-4000-8000-000000000003", TENANT, "dual-role-shield", 1),
                ("00000000-0000-4000-8000-000000000004", TENANT, "inactive-ops", 0),
                ("00000000-0000-4000-8000-000000000005", TENANT, "ops-lead", 1),
                ("00000000-0000-4000-8000-000000000006", TENANT, "dean-rivera", 1),
                ("00000000-0000-4000-8000-000000000007", OTHER_TENANT, "ops-lead", 1),
            ],
        )
        db.executemany(
            "INSERT INTO operator_roles (tenant_id, handle, role) VALUES (?, ?, ?)",
            [
                (TENANT, "shield-officer", "shield_officer"),
                (TENANT, "shield-backup", "shield_backup"),
                (TENANT, "dual-role-shield", "approver"),
                (TENANT, "dual-role-shield", "shield_officer"),
                (TENANT, "inactive-ops", "on_call"),
                (TENANT, "ops-lead", "on_call"),
                (TENANT, "dean-rivera", "approver"),
                # A shield grant on ANOTHER tenant must not exclude this tenant's ops-lead.
                (OTHER_TENANT, "ops-lead", "shield_officer"),
            ],
        )
        return db

    def test_collect_database_run_excludes_ruling_140_shield_seats_and_fails_closed(self):
        db = self._build_fictional_directory()
        executed: list[str] = []
        conn = _sqlite_directory_conn(db, executed)
        minted: list[tuple[str, str]] = []
        sentinel = qualifier.Run("fictional-2635-seat", ())
        expected_op = "00000000-0000-4000-8000-000000000005"

        seat = console_session.WitnessedOperator(
            operator_id=expected_op,
            handle="ops-lead",
            display_name="Ops Lead (fictional)",
            tenant_id=TENANT,
            campus="Fictional Campus",
        )
        empty_queue = QueuePage(
            rows=[],
            total=0,
            backlog={
                "waiting": 0,
                "waiting_tripwire": 0,
                "waiting_deferred": 0,
                "oldest_enqueued_at": None,
            },
        )
        real_mint = console_session.mint_token

        def record_mint(op_id: str, tid: str) -> str:
            minted.append((op_id, tid))
            return real_mint(op_id, tid)

        with (
            patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT}),
            patch.object(api, "_conn", side_effect=lambda: nullcontext(conn)),
            patch.object(api, "read_queue", return_value=empty_queue),
            patch.object(
                console_session,
                "_resolve_operator",
                side_effect=lambda op, tid: seat if (op, tid) == (expected_op, TENANT) else None,
            ),
            patch.object(console_session, "_session_is_open", return_value=True),
            patch.object(console_session, "mint_token", side_effect=record_mint),
            patch.object(collector, "collect_run", return_value=sentinel) as mock_collect,
        ):
            got = collector.collect_database_run(
                "fictional-2635-seat",
                taxonomy_release="issue-taxonomy/v0",
                pace_seconds=0.0,
                roster=qualifier.fixtures()[:1],
            )

        self.assertIs(got, sentinel)
        mock_collect.assert_called_once()
        self.assertEqual(minted, [(expected_op, TENANT)])

        seat_queries = [sql for sql in executed if "FROM spine.operators" in sql]
        self.assertEqual(len(seat_queries), 1, seat_queries)
        self.assertIn(
            _norm_sql(roles.SHIELD_SEATS_CORRELATED),
            _norm_sql(seat_queries[0]),
            "seat lookup must exclude Ruling-140 shield seats using roles.SHIELD_SEATS_CORRELATED",
        )

        # Fail closed when ONLY shield seats remain active on the fictional tenant.
        db.execute(
            "UPDATE operators SET active = 0 "
            "WHERE tenant_id = ? AND handle IN ('ops-lead', 'dean-rivera')",
            (TENANT,),
        )
        executed.clear()
        minted.clear()
        conn_only_shield = _sqlite_directory_conn(db, executed)
        with (
            patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT}),
            patch.object(api, "_conn", side_effect=lambda: nullcontext(conn_only_shield)),
            patch.object(api, "read_queue", side_effect=AssertionError("must not read queue")),
            patch.object(console_session, "mint_token", side_effect=record_mint),
            patch.object(collector, "collect_run", side_effect=AssertionError("must not collect")),
        ):
            with self.assertRaisesRegex(ValueError, "non-shield operator seat"):
                collector.collect_database_run(
                    "fictional-2635-only-shield",
                    taxonomy_release="issue-taxonomy/v0",
                    pace_seconds=0.0,
                    roster=qualifier.fixtures()[:1],
                )
        self.assertEqual(minted, [])

    def test_assigned_step_cause_allowlist_matches_degraded_floor_causes_in_lockstep(self):
        assigned = _norm_sql(collector._ASSIGNED_STEP)
        committed = _norm_sql(collector._COMMITTED_SOURCE)

        in_match = re.search(r"a\.output->>'cause'\s+IN\s*\(([^)]+)\)", assigned)
        self.assertIsNotNone(in_match, f"missing a.output->>'cause' IN (...) in {assigned}")
        assigned_in = set(_extract_quoted_literals(in_match.group(1)))

        deg_match = re.search(
            r"deg\.payload->'cause'\s+\?\|\s+ARRAY\[([^\]]+)\]", assigned
        )
        self.assertIsNotNone(deg_match, "missing deg.payload->'cause' ?| ARRAY[...] in _ASSIGNED_STEP")
        assigned_deg = set(_extract_quoted_literals(deg_match.group(1)))

        com_match = re.search(
            r"s\.payload->'cause'\s+\?\|\s+ARRAY\[([^\]]+)\]", committed
        )
        self.assertIsNotNone(com_match, "missing s.payload->'cause' ?| ARRAY[...] in _COMMITTED_SOURCE")
        committed_deg = set(_extract_quoted_literals(com_match.group(1)))

        self.assertEqual(assigned_deg, EXPECTED_DEGRADED_FLOOR_CAUSES)
        self.assertEqual(committed_deg, EXPECTED_DEGRADED_FLOOR_CAUSES)
        self.assertEqual(assigned_in, EXPECTED_ASSIGNED_CAUSES)
        self.assertIn("not_dispatched", assigned_in)
        self.assertIn("card_deadline", assigned_in)

    def test_assigned_step_and_committed_source_exclude_quarantined_staging_rows(self):
        assigned = _norm_sql(collector._ASSIGNED_STEP)
        committed = _norm_sql(collector._COMMITTED_SOURCE)

        for label, sql, aliases in (
            ("_ASSIGNED_STEP", assigned, ("deg", "s")),
            ("_COMMITTED_SOURCE", committed, ("s",)),
        ):
            for alias in aliases:
                with self.subTest(query=label, alias=alias):
                    pattern = (
                        r"NOT EXISTS\s*\(\s*SELECT 1 FROM spine\.staging_quarantine\s+(\w+)\s+"
                        r"WHERE\s+\1\.tenant_id\s*=\s*" + re.escape(alias) + r"\.tenant_id\s+"
                        r"AND\s+\1\.staging_row->>'staging_id'\s*=\s*"
                        + re.escape(alias)
                        + r"\.staging_id::text\s*\)"
                    )
                    self.assertRegex(
                        sql,
                        pattern,
                        f"{label} must exclude quarantined rows for {alias} via tenant-scoped NOT EXISTS",
                    )
            self.assertNotIn(
                "reconciled_at",
                sql,
                f"{label} must not weaken quarantine exclusion with reconciled_at",
            )

    def test_committed_source_orders_monotonically_by_staging_seq_matching_assigned_step(self):
        assigned = _norm_sql(collector._ASSIGNED_STEP)
        committed = _norm_sql(collector._COMMITTED_SOURCE)

        order_match = re.search(r"ORDER BY\s+(.+)$", committed)
        self.assertIsNotNone(order_match, "missing ORDER BY in _COMMITTED_SOURCE")
        order_clause = order_match.group(1).strip()

        self.assertEqual(
            order_clause,
            "r.report_id, (s.literal = 'understand.abstained') DESC, s.staging_seq ASC",
        )
        self.assertNotIn("s.created_at", order_clause)
        self.assertNotIn("s.staging_id", order_clause)
        self.assertIn("ORDER BY deg.staging_seq ASC LIMIT 1", assigned)
        self.assertIn("ORDER BY s.staging_seq ASC LIMIT 1", assigned)


if __name__ == "__main__":
    unittest.main()
