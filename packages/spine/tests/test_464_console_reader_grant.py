"""Zero-DB contract witness for #464: spine_app can assume spine_console_reader.

Verifies the migration 0158 SQL contract, its ledger entry, console/queue.py's
SET LOCAL ROLE + IDLE connection guards, db/apply_harness.py's live 0158 probe
presence, and the removal of #464's standing expectedFailure mark without
weakening any assertion. Live PostgreSQL 18 execution tests live in
`test_464_console_reader_grant_pg.py`.
"""
from __future__ import annotations

import ast
import pathlib
import re
import tomllib
import unittest
from datetime import datetime, timezone

import psycopg

from packages.spine.console import queue as console_queue
from packages.spine.tests.sqltext import strip_comments

REPO = pathlib.Path(__file__).resolve().parents[3]
MIG_0158 = REPO / "db" / "migrations" / "0158_spine_app_can_assume_console_reader.sql"
LEDGER_0158 = REPO / "db" / "migrations" / "0158_spine_app_can_assume_console_reader.ledger.toml"
HARNESS = REPO / "db" / "apply_harness.py"
WALK = REPO / "packages" / "spine" / "tests" / "test_completion_walk.py"
WALK_CASE = REPO / "packages" / "spine" / "tests" / "walk_case.py"
WALK_ATTACK_CASE = REPO / "packages" / "spine" / "tests" / "walk_attack_case.py"
WALK_ATTACK_I = REPO / "packages" / "spine" / "tests" / "test_completion_walk_attack_i.py"


class _FakeInfo:
    def __init__(self, status):
        self.transaction_status = status


class _FakeTxn:
    def __init__(self, conn):
        self._conn = conn

    def __enter__(self):
        self._conn.events.append("BEGIN")
        return self

    def __exit__(self, exc_type, exc, tb):
        self._conn.events.append("ROLLBACK" if exc_type else "COMMIT")
        return False


class _FakeCursor:
    def __init__(self, conn, *, fail_assume: bool = False, rows=None, backlog=None):
        self._conn = conn
        self._fail_assume = fail_assume
        self._rows = rows or []
        self._backlog = backlog or (0, 0, None, 0)
        self.description = []
        self._last = ""

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def execute(self, sql, params=None):
        norm = " ".join(str(sql).split())
        self._last = norm
        self._conn.events.append((norm, params))
        if self._fail_assume and norm.startswith("SET LOCAL ROLE "):
            raise psycopg.errors.InsufficientPrivilege(
                f'permission denied to set role "{console_queue.READER_ROLE}"'
            )
        if "FROM console.queue" in norm:
            cols = [
                "card_id", "base", "resolve", "protect", "overlay",
                "stale_pending", "report_id", "source_channel",
                "verification_tier", "intake_priority", "intake_rank",
                "received_at", "occurred_at", "content_withheld",
                "content_text", "report_count", "floored", "card_created_at",
                "content_shredded", "assist_state", "any_degraded",
                "total_matching",
            ]
            self.description = [type("D", (), {"name": c})() for c in cols]
        elif "FROM console.intake_backlog" in norm:
            cols = ["waiting", "waiting_tripwire", "oldest_enqueued_at", "waiting_deferred"]
            self.description = [type("D", (), {"name": c})() for c in cols]
        elif "FROM console.card_evidence" in norm:
            cols = [
                "step", "model_id", "model_version", "confidence",
                "latency_ms", "created_at", "evidence_withheld", "claim",
                "prompt_hash",
            ]
            self.description = [type("D", (), {"name": c})() for c in cols]

    def fetchall(self):
        return list(self._rows)

    def fetchone(self):
        return self._backlog


class _FakeConn:
    def __init__(self, *, status=psycopg.pq.TransactionStatus.IDLE,
                 fail_assume: bool = False, rows=None):
        self.info = _FakeInfo(status)
        self.events: list = []
        self._fail_assume = fail_assume
        self._rows = rows or []

    def transaction(self):
        return _FakeTxn(self)

    def cursor(self):
        return _FakeCursor(self, fail_assume=self._fail_assume, rows=self._rows)


class Migration0158ContractTest(unittest.TestCase):
    def test_migration_0158_exists_and_grants_strict_least_privilege(self):
        self.assertTrue(MIG_0158.is_file(), f"missing {MIG_0158.name}")
        raw = MIG_0158.read_text(encoding="utf-8")
        sql = strip_comments(raw)

        self.assertRegex(sql, r"\bBEGIN\s*;", "0158 must wrap DDL in BEGIN")
        self.assertRegex(sql, r"\bCOMMIT\s*;", "0158 must end with COMMIT")
        self.assertIn("INSERT INTO spine.schema_migrations", sql)
        self.assertIn("'0158'", sql)

        grants = re.findall(r"\bGRANT\b[^;]*;", sql, flags=re.IGNORECASE | re.DOTALL)
        self.assertEqual(
            len(grants), 1,
            f"0158 must contain exactly one GRANT statement, found {grants!r}",
        )
        stmt = " ".join(grants[0].split())
        match = re.fullmatch(
            r"GRANT\s+spine_console_reader\s+TO\s+spine_app\s+WITH\s+(.+);",
            stmt,
            flags=re.IGNORECASE,
        )
        self.assertIsNotNone(
            match,
            f"0158 GRANT must be GRANT spine_console_reader TO spine_app WITH ..., got {stmt!r}",
        )
        opts = {}
        for part in match.group(1).split(","):
            tokens = part.strip().upper().split()
            self.assertEqual(
                len(tokens), 2,
                f"0158 GRANT WITH option must be '<OPTION> <BOOL>', got {part!r}",
            )
            self.assertNotIn(tokens[0], opts, f"duplicate option {tokens[0]}")
            opts[tokens[0]] = tokens[1]
        self.assertEqual(
            opts,
            {"ADMIN": "FALSE", "INHERIT": "FALSE", "SET": "TRUE"},
            f"0158 must specify ADMIN FALSE, INHERIT FALSE, SET TRUE; got {opts!r}",
        )

        # Strict negative checks: never grant console owner, never alter roles, never touch PUBLIC.
        for forbidden in (
            r"\bspine_console_owner\b",
            r"\bCREATE\s+ROLE\b",
            r"\bALTER\s+ROLE\b",
            r"\bSUPERUSER\b",
            r"\bBYPASSRLS\b",
            r"\bLOGIN\b",
            r"\bPUBLIC\b",
            r"\bGRANT\s+spine_app\b",
        ):
            self.assertNotRegex(
                sql, re.compile(forbidden, re.IGNORECASE),
                f"0158 SQL must not contain {forbidden}",
            )

    def test_ledger_0158_declares_grant_and_cites_live_harness_probe(self):
        self.assertTrue(LEDGER_0158.is_file(), f"missing {LEDGER_0158.name}")
        text = LEDGER_0158.read_text(encoding="utf-8")
        data = tomllib.loads(text)
        self.assertEqual(data.get("weakenings"), ["GRANT"])
        self.assertEqual(data.get("always_triggers", 0), 0)
        self.assertEqual(data.get("enable_rls", 0), 0)
        self.assertNotIn("widening", data)

        harness_text = HARNESS.read_text(encoding="utf-8")
        cited = set(re.findall(r'named=["\']([^"\']+)["\']', text))
        self.assertTrue(cited, "0158 ledger must cite its harness named= probe")
        live = set(re.findall(r'named=["\']([^"\']+)["\']', harness_text))
        self.assertEqual(sorted(cited - live), [], f"phantom citations: {cited - live}")


class ConsoleQueueAssumeReaderContractTest(unittest.TestCase):
    def test_read_queue_assumes_reader_inside_repeatable_read_transaction(self):
        self.assertEqual(console_queue.READER_ROLE, "spine_console_reader")
        ts = datetime(2026, 12, 7, 12, 0, tzinfo=timezone.utc)
        row = (
            "00000000-0000-4000-8000-000000000464",
            "triaged", "open", "none", "none", False,
            "00000000-0000-4000-8000-000000000465",
            "member_web", "unverified", "normal", 2,
            ts, None, False, "fictional queue row", 1, False, ts, False,
            "not_run", False, 1,
        )
        conn = _FakeConn(rows=[row])
        page = console_queue.read_queue(
            conn, tenant_id="00000000-0000-4000-8000-000000000001"
        )
        self.assertEqual(page.total, 1)
        self.assertEqual(len(page.rows), 1)
        self.assertEqual(conn.events[0], "BEGIN")
        self.assertEqual(conn.events[-1], "COMMIT")
        sqls = [e[0] for e in conn.events if isinstance(e, tuple)]
        self.assertEqual(sqls[0], "SET LOCAL TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
        self.assertEqual(sqls[1], "SET LOCAL ROLE spine_console_reader")
        self.assertEqual(sqls[2], "SELECT set_config('app.tenant_id', %s, true)")
        self.assertIn("FROM console.queue", sqls[3])
        self.assertIn("FROM console.intake_backlog", sqls[4])

    def test_read_queue_and_read_evidence_refuse_busy_connection_before_set_role(self):
        for name, fn, kwargs in (
            ("read_queue", console_queue.read_queue,
             {"tenant_id": "00000000-0000-4000-8000-000000000001"}),
            ("read_evidence", console_queue.read_evidence,
             {"tenant_id": "00000000-0000-4000-8000-000000000001",
              "card_id": "00000000-0000-4000-8000-000000000464"}),
        ):
            with self.subTest(fn=name):
                conn = _FakeConn(status=psycopg.pq.TransactionStatus.INTRANS)
                with self.assertRaisesRegex(RuntimeError, "IDLE connection"):
                    fn(conn, **kwargs)
                self.assertEqual(conn.events, [], f"{name} ran SQL on a busy connection")

    def test_read_queue_and_read_evidence_fail_closed_when_set_role_refused(self):
        for name, fn, kwargs in (
            ("read_queue", console_queue.read_queue,
             {"tenant_id": "00000000-0000-4000-8000-000000000001"}),
            ("read_evidence", console_queue.read_evidence,
             {"tenant_id": "00000000-0000-4000-8000-000000000001",
              "card_id": "00000000-0000-4000-8000-000000000464"}),
        ):
            with self.subTest(fn=name):
                conn = _FakeConn(fail_assume=True)
                with self.assertRaises(RuntimeError) as caught:
                    fn(conn, **kwargs)
                self.assertIn("spine_console_reader", str(caught.exception))
                self.assertIn("Q-12", str(caught.exception))
                self.assertEqual(conn.events[-1], "ROLLBACK")
                sqls = [e[0] for e in conn.events if isinstance(e, tuple)]
                self.assertFalse(
                    any("FROM console." in s for s in sqls),
                    f"{name} queried console.* after SET LOCAL ROLE failed",
                )


class Mark464BurnedAndHarnessWiredTest(unittest.TestCase):
    def test_mark_464_is_removed_from_test_14_and_assertions_stay_intact(self):
        tree = ast.parse(WALK.read_text(encoding="utf-8"), filename=str(WALK))
        target = None
        for node in ast.walk(tree):
            if (isinstance(node, ast.FunctionDef)
                    and node.name == "test_14_the_operator_reads_her_queue_in_her_own_session"):
                target = node
                break
        self.assertIsNotNone(target, "test_14 not found in test_completion_walk.py")
        self.assertEqual(
            target.decorator_list, [],
            "test_14 still carries a decorator (@unittest.expectedFailure not burned)",
        )
        doc = ast.get_docstring(target) or ""
        self.assertNotIn("EXPECTED_FAILURE", doc)
        source = ast.get_source_segment(WALK.read_text(encoding="utf-8"), target) or ""
        for required in (
            'self.need("a_card")',
            "RolesSeen(case.QUEUE_VIEW)",
            '/api/console/queue',
            "self.assertEqual(queue.status_code, 200",
            "self.assertTrue(seen.roles",
            "self.assertEqual(set(seen.roles), {case.READER_ROLE}",
            'self.assertIn(card, [row["card_id"] for row in queue.json()["rows"]]',
        ):
            self.assertIn(required, source, f"test_14 lost required assertion: {required}")

    def test_walk_sound_and_marked_sets_reflect_464_landed(self):
        attack_case_tree = ast.parse(
            WALK_ATTACK_CASE.read_text(encoding="utf-8"),
            filename=str(WALK_ATTACK_CASE),
        )
        sound = None
        for node in ast.walk(attack_case_tree):
            if (isinstance(node, ast.Assign)
                    and any(isinstance(t, ast.Name) and t.id == "SOUND" for t in node.targets)):
                sound = ast.literal_eval(node.value)
        self.assertIsNotNone(sound, "SOUND not found in walk_attack_case.py")
        self.assertNotIn("1.3", sound, "walk_attack_case.py SOUND still marks 1.3")
        attack_i_tree = ast.parse(
            WALK_ATTACK_I.read_text(encoding="utf-8"), filename=str(WALK_ATTACK_I)
        )
        marked = None
        for node in ast.walk(attack_i_tree):
            if (isinstance(node, ast.Assign)
                    and any(isinstance(t, ast.Name) and t.id == "MARKED" for t in node.targets)):
                marked = ast.literal_eval(node.value)
        self.assertIsNotNone(marked, "MARKED not found in test_completion_walk_attack_i.py")
        self.assertNotIn("1.3", marked, "1.3 is still listed in MARKED")

        walk_case_text = WALK_CASE.read_text(encoding="utf-8")
        self.assertIn("[READER_ROLE]", walk_case_text,
                      "walk_case.py BECOME_EXPECTED must expect [READER_ROLE] for spine_app")

    def test_apply_harness_defines_and_calls_probe_0158(self):
        src = HARNESS.read_text(encoding="utf-8")
        tree = ast.parse(src, filename=str(HARNESS))
        funcs = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
        self.assertIn("probe_0158_app_assumes_console_reader", funcs)
        main_src = ast.get_source_segment(src, funcs["main"]) or ""
        self.assertIn("probe_0158_app_assumes_console_reader()", main_src)
        probe_src = ast.get_source_segment(
            src, funcs["probe_0158_app_assumes_console_reader"]
        ) or ""
        for token in (
            "pg_auth_members",
            "inherit_option",
            "set_option",
            "admin_option",
            "SET LOCAL ROLE spine_console_reader",
            "SET LOCAL ROLE spine_console_owner",
            "GRANT spine_console_reader TO spine_console_owner",
            "'default'",
            "spine.reports",
            "spine.cards",
            "console.queue",
            'user="spine_app"',
            'named="permission denied"',
        ):
            self.assertIn(token, probe_src, f"probe_0158 missing {token!r}")
        self.assertNotIn("'standard'", probe_src)
        self.assertNotIn("TO PUBLIC", probe_src)


if __name__ == "__main__":
    unittest.main()
