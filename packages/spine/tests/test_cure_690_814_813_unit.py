"""Zero-DB red-first unit and contract witnesses for curing standing appeal
expected-failure marks `#690` and `#813`×3 (`test_K13`, `test_L6`, `test_O2`)
while leaving `#814` (`test_K11`) untouched and marked.

Failure modes proved without a live PostgreSQL instance:
  1. `#690` (`packages/spine/appeal.py::open_appeal`):
     - An anchored emergency appeal must take `FOR NO KEY UPDATE` on
       `spine.cards` ONLY where `overlay = 'none'` (the only state where
       `_CAN_ENGAGE` can still change), so PostgreSQL filters already-held
       cards (`engaged` / `contact_attempted` / `handoff_confirmed`) before
       `LockRows` and acquires zero row lock on them.
     - A folded repeat alarm on an already-non-`none` card (`overlay = 'none'`
       lock returns 0 rows) returns immediately without reading or locking
       `spine.cards` again.
     - A non-folding new alarm on a non-`none` card reads `_HELD_NOW` unlocked
       (preserving `cards -> reports` canonical lock order) so
       `handoff_confirmed` still enters DD-009 `_born_emergency` (`#678`)
       while `engaged` / `contact_attempted` does not (`W-1`).
  2. `#813` (`test_K13` and `test_L6`):
     - `open_appeal` snapshots already-contested seats for an anchored appeal
       at opening time and seals sorted distinct `contested_at_open` on
       `appeal.opened` (omitted when empty or un-anchored).
     - `_contested_sql` unions `contested_at_open` from `appeal.opened`
       (non-quarantined, guarded by `jsonb_typeof(...) = 'array'`, scoped to
       `tenant_id`, `card_id`, `appeal_id`), so a seat contested at opening
       stays contested even after a clock-ahead moment passes (`test_K13`) or
       a row-only `escalation_tasks.resolved_at` is dated after open (`test_L6`).
  3. `#813` (`test_O2`):
     - `_contested_sql` computes `_opened_chain_seq_sql(appeal)` from
       `spine.events` (via `0140`'s `appeal_opened_events_by_id` index): once
       `appeal.opened` is sealed in `spine.events`, event precedence is read
       from `spine.events` (`e.seq < o_chain_seq`) while staged branches are
       gated by `(<chain_seq>) IS NULL`, keeping the reading in exact
       agreement with the sealed chain.
     - 3-argument callers (`paging.py` passing `_opened_seq_sql(...)`) get
       both `#813` cures automatically with zero new bind parameters.
  4. Standing marks, psycopg3 parameter adaptation, and AST tenancy guard:
     - All 4 cured tests carry no `@unittest.expectedFailure` and no
       `EXPECTED_FAILURE` lines, `#814` (`test_K11`) stays marked, and
       `test_tenancy_guard._unscoped_statements` reports zero hits on
       `packages/spine/appeal.py`.

Fictional campus identities and synthetic UUIDs only (`example.edu`).
"""
from __future__ import annotations

import ast
import contextlib
import json
import pathlib
import sys
import unittest
from datetime import datetime, timezone
from unittest import mock

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

from psycopg._queries import PostgresQuery  # noqa: E402
from psycopg.adapt import Transformer  # noqa: E402

from packages.spine import appeal  # noqa: E402
from packages.spine.tests import test_tenancy_guard  # noqa: E402
from road import expected_failures  # noqa: E402

TENANT = "00000000-0000-4000-8000-000000006901"
CARD_ID = "00000000-0000-4000-8000-000000006902"
REPORT_ID = "00000000-0000-4000-8000-000000006903"
APPEAL_ID = "00000000-0000-4000-8000-000000006904"
EXISTING_APPEAL = "00000000-0000-4000-8000-000000006905"
BORN_CARD = "00000000-0000-4000-8000-000000006906"
BORN_REPORT = "00000000-0000-4000-8000-000000006907"
OPENED_AT = datetime(2026, 12, 20, 16, 0, 0, tzinfo=timezone.utc)
PROVENANCE = {
    "source": "member_web",
    "chain": "direct",
    "time": "2026-12-20T16:00:00+00:00",
}


class _SeqCursor:
    def __init__(self, conn, handler):
        self.connection = conn
        self._handler = handler
        self.calls: list[tuple[str, object]] = []
        self._one = None
        self._all: list = []

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def execute(self, sql, params=None):
        compact = " ".join(sql.split())
        self.calls.append((compact, params))
        res = self._handler(compact, params)
        if isinstance(res, tuple) and len(res) == 2 and res[0] == "__rows__":
            self._all = list(res[1])
            self._one = self._all[0] if self._all else None
        else:
            self._one = res
            self._all = [res] if res is not None else []

    def fetchone(self):
        return self._one

    def fetchall(self):
        return list(self._all)


class _SeqConn:
    def __init__(self, handler):
        self.cur = _SeqCursor(self, handler)

    @contextlib.contextmanager
    def transaction(self):
        yield

    def cursor(self):
        return self.cur


class Cure690CardLockScopingTest(unittest.TestCase):
    """#690: anchored emergency alarms lock `spine.cards` ONLY where
    `overlay = 'none'`, so already-held cards never wait on `FOR UPDATE`."""

    def test_690_anchored_alarm_gates_card_lock_on_overlay_none_and_folds_without_second_card_query(self):
        def handler(sql, params):
            if sql == "SELECT spine.current_tenant()":
                return (TENANT,)
            if "SHOW transaction_isolation" in sql:
                return ("read committed",)
            if "FROM spine.reports r JOIN spine.tenants" in sql:
                return (CARD_ID, "unverified")
            if "FROM spine.operators o" in sql and "FOR SHARE" in sql:
                return ("__rows__", [])
            if "LOCK TABLE spine.operator_roles IN SHARE MODE" in sql:
                return None
            if "FROM spine.cards" in sql and "FOR NO KEY UPDATE" in sql:
                # Simulates PG18 filtering an already-held (`engaged`) card
                # before `LockRows` when `AND overlay = 'none'` is present.
                if "overlay = 'none'" not in sql.split("WHERE", 1)[1]:
                    raise AssertionError(
                        "anchored alarm card lock is missing `AND overlay = 'none'` "
                        f"in WHERE clause: {sql}"
                    )
                return None
            if "FROM spine.reports" in sql and "FOR SHARE" in sql:
                return ("__rows__", [(1,)])
            if sql.startswith("SELECT concerns->'emergency' FROM spine.appeals"):
                return (None,)
            return None

        conn = _SeqConn(handler)
        with mock.patch.object(
            appeal, "_same_words",
            return_value=(EXISTING_APPEAL, CARD_ID, "ops-lead"),
        ) as same_mock:
            out = appeal.open_appeal(
                conn,
                tenant_id=TENANT,
                by=None,
                words="There is smoke in the fictional west hall.",
                report_id=REPORT_ID,
                provenance=PROVENANCE,
            )

        self.assertTrue(out["collapsed"])
        self.assertEqual(out["appeal_id"], EXISTING_APPEAL)
        self.assertEqual(out["held_by"], "ops-lead")
        # `_same_words` received `can_engage=False`
        self.assertIs(same_mock.call_args.args[6], False)
        # Only the single `overlay = 'none' FOR NO KEY UPDATE` card query ran;
        # no second read, no UPDATE, no FOR KEY SHARE on `spine.cards`.
        card_queries = [q for q, _ in conn.cur.calls if "spine.cards" in q]
        self.assertEqual(len(card_queries), 1, card_queries)
        self.assertIn("AND overlay = 'none' FOR NO KEY UPDATE", card_queries[0])

    def test_690_non_folding_alarm_on_non_none_card_reads_held_now_unlocked_for_dd009_and_w1(self):
        for label, overlay_held_now, expect_born in (
            ("released_handoff_confirmed_births_emergency", False, True),
            ("live_contact_attempted_births_nothing", True, False),
        ):
            with self.subTest(case=label):
                def handler(sql, params, _held=overlay_held_now):
                    if sql == "SELECT spine.current_tenant()":
                        return (TENANT,)
                    if "SHOW transaction_isolation" in sql:
                        return ("read committed",)
                    if "FROM spine.reports r JOIN spine.tenants" in sql:
                        return (CARD_ID, "unverified")
                    if "FROM spine.operators o" in sql and "FOR SHARE" in sql:
                        return ("__rows__", [])
                    if "LOCK TABLE spine.operator_roles IN SHARE MODE" in sql:
                        return None
                    if "FROM spine.cards" in sql and "FOR NO KEY UPDATE" in sql:
                        return None  # filtered out by `AND overlay = 'none'`
                    if "FROM spine.cards" in sql and "FOR KEY SHARE" in sql:
                        return (1,)
                    if "FROM spine.cards" in sql and appeal._HELD_NOW in sql:
                        # Fallback unlocked read MUST NOT take a row lock.
                        self.assertNotIn("FOR UPDATE", sql)
                        self.assertNotIn("FOR NO KEY UPDATE", sql)
                        self.assertNotIn("FOR SHARE", sql)
                        self.assertNotIn("FOR KEY SHARE", sql)
                        return (_held,)
                    if "FROM spine.reports" in sql and "FOR SHARE" in sql:
                        return ("__rows__", [(1,)])
                    if sql.startswith("INSERT INTO spine.appeals"):
                        return (params[0] or APPEAL_ID,)
                    return ("__rows__", [])

                conn = _SeqConn(handler)
                with (
                    mock.patch.object(appeal, "_same_words", return_value=None),
                    mock.patch.object(appeal, "_route", return_value="ops-lead"),
                    mock.patch.object(appeal, "start_appeal_clock"),
                    mock.patch.object(
                        appeal, "_born_emergency",
                        return_value={"card_id": BORN_CARD, "report_id": BORN_REPORT},
                    ) as born_mock,
                ):
                    out = appeal.open_appeal(
                        conn,
                        tenant_id=TENANT,
                        by=None,
                        words="There is a fire in the fictional north annex.",
                        report_id=REPORT_ID,
                        provenance=PROVENANCE,
                    )

                if expect_born:
                    born_mock.assert_called_once()
                    self.assertEqual(
                        out["emergency"],
                        {"card_id": BORN_CARD, "report_id": BORN_REPORT},
                    )
                else:
                    born_mock.assert_not_called()
                    self.assertIsNone(out["emergency"])
                # Confirm the unlocked fallback read ran after `overlay = 'none'` returned None
                fallback_reads = [
                    q for q, _ in conn.cur.calls
                    if "FROM spine.cards" in q
                    and appeal._HELD_NOW in q
                    and "FOR NO KEY UPDATE" not in q
                ]
                self.assertEqual(len(fallback_reads), 1, conn.cur.calls)


class Cure813ContestedSnapshotAndChainOrderTest(unittest.TestCase):
    """#813×3 (`test_K13`, `test_L6`, `test_O2`): opening-time contested
    snapshot on `appeal.opened` + sealed-chain order agreement."""

    def test_813_open_appeal_seals_sorted_contested_at_open_on_anchored_appeal_opened(self):
        staged_rows: list[tuple[str, dict]] = []

        def handler(sql, params):
            if sql == "SELECT spine.current_tenant()":
                return (TENANT,)
            if "SHOW transaction_isolation" in sql:
                return ("read committed",)
            if "FROM spine.reports r JOIN spine.tenants" in sql:
                return (CARD_ID, "unverified")
            if "FROM spine.operators o" in sql and "FOR SHARE" in sql:
                return ("__rows__", [])
            if "LOCK TABLE spine.operator_roles IN SHARE MODE" in sql:
                return None
            if "FROM spine.cards" in sql and "FOR KEY SHARE" in sql:
                return (1,)
            if "FROM spine.reports" in sql and "FOR SHARE" in sql:
                return ("__rows__", [(1,)])
            if "SELECT DISTINCT k.handle FROM (" in sql:
                return ("__rows__", [("dean-rivera",), ("ops-lead",), ("r-okafor",)])
            if sql.startswith("INSERT INTO spine.appeals"):
                return (APPEAL_ID,)
            if sql.startswith("INSERT INTO spine.event_staging"):
                staged_rows.append((params[2], json.loads(params[3])))
                return None
            return ("__rows__", [])

        conn = _SeqConn(handler)
        with (
            mock.patch.object(appeal, "_same_words", return_value=None),
            mock.patch.object(appeal, "_route", return_value=None),
            mock.patch.object(appeal, "start_appeal_clock"),
        ):
            appeal.open_appeal(
                conn,
                tenant_id=TENANT,
                by=None,
                words="The second look was wrong too.",
                report_id=REPORT_ID,
                provenance=PROVENANCE,
            )

        opened = [payload for lit, payload in staged_rows if lit == "appeal.opened"]
        self.assertEqual(len(opened), 1, staged_rows)
        self.assertEqual(
            opened[0].get("contested_at_open"),
            ["dean-rivera", "ops-lead", "r-okafor"],
            "anchored appeal.opened must seal contested_at_open snapshot for #813 (K13, L6)",
        )

    def test_813_unanchored_open_appeal_does_not_snapshot_or_emit_contested_at_open(self):
        staged_rows: list[tuple[str, dict]] = []

        def handler(sql, params):
            if sql == "SELECT spine.current_tenant()":
                return (TENANT,)
            if sql.startswith("INSERT INTO spine.cards"):
                return (CARD_ID,)
            if sql.startswith("INSERT INTO spine.appeals"):
                return (APPEAL_ID,)
            if sql.startswith("INSERT INTO spine.event_staging"):
                staged_rows.append((params[2], json.loads(params[3])))
                return None
            return ("__rows__", [])

        conn = _SeqConn(handler)
        with (
            mock.patch.object(appeal, "_same_words", return_value=None),
            mock.patch.object(appeal, "_route", return_value="ops-lead"),
            mock.patch.object(appeal, "start_appeal_clock"),
        ):
            appeal.open_appeal(
                conn,
                tenant_id=TENANT,
                by="member@example.edu",
                words="Nobody told me about the fictional hall closure.",
                where="Loop Hall",
                when="Tuesday",
                provenance=PROVENANCE,
            )

        self.assertFalse(
            any("SELECT DISTINCT k.handle FROM (" in q for q, _ in conn.cur.calls)
        )
        opened = [payload for lit, payload in staged_rows if lit == "appeal.opened"]
        self.assertEqual(len(opened), 1)
        self.assertNotIn("contested_at_open", opened[0])

    def test_813_contested_sql_reads_sealed_chain_and_contested_at_open_and_adapts_in_psycopg3(self):
        # 1. Explicit 4-arg and 3-arg (_opened_seq_sql auto-extract for paging.py)
        sql_contests = appeal._contested_sql(
            "%(c)s", "%(since)s", appeal._opened_seq_sql("%(appeal)s")
        )
        sql_paging = appeal._contested_sql(
            "ap.card_id", "ap.created_at", appeal._opened_seq_sql("ap.appeal_id::text")
        )
        sql_route = appeal._contested_sql("%(contested)s", "now()", appeal._BEFORE_ANY_SEQ)

        for label, sql, appeal_expr, card_expr in (
            ("contests", sql_contests, "%(appeal)s", "%(c)s"),
            ("paging_3arg", sql_paging, "ap.appeal_id::text", "ap.card_id"),
        ):
            with self.subTest(caller=label):
                # Sealed chain agreement for O2
                self.assertIn("FROM spine.events oe", sql)
                self.assertIn("IS NULL", sql)
                self.assertIn("FROM spine.events e", sql)
                self.assertIn("e.seq <", sql)
                self.assertIn("e.actor_ref", sql)
                self.assertIn("e.payload->>'assignee'", sql)
                self.assertIn(f"oe.payload->>'appeal_id' = {appeal_expr}", sql)
                # Opening-time snapshot for K13 and L6
                self.assertIn("contested_at_open", sql)
                self.assertIn("jsonb_array_elements_text", sql)
                self.assertIn("jsonb_typeof(o.payload->'contested_at_open') = 'array'", sql)
                self.assertIn(f"o.card_id = {card_expr}", sql)
                self.assertIn(f"o.payload->>'appeal_id' = {appeal_expr}", sql)

        # Route / pre-open call has no appeal expression -> no sealed-chain/snapshot branch
        self.assertNotIn("FROM spine.events e", sql_route)
        self.assertNotIn("contested_at_open", sql_route)

        # 2. Verify psycopg3 parameter adaptation across caller param dicts
        q1 = PostgresQuery(Transformer())
        q1.convert(
            "SELECT EXISTS (SELECT 1 FROM (" + sql_contests + ") k WHERE k.handle = %(seat)s)",
            {
                "t": TENANT,
                "c": CARD_ID,
                "since": OPENED_AT,
                "seat": "dean-rivera",
                "appeal": APPEAL_ID,
                "non_contested": list(appeal._NON_CONTESTED_ACTS),
            },
        )
        self.assertTrue(q1.params)

        # paging.py passes only {"t", "appeal", "non_contested"} (tuple!) with ap.* columns
        q2 = PostgresQuery(Transformer())
        q2.convert(
            "SELECT EXISTS (SELECT 1 FROM spine.appeals ap "
            "WHERE ap.tenant_id = %(t)s AND ap.appeal_id = %(appeal)s "
            "AND EXISTS (SELECT 1 FROM (" + sql_paging + ") k))",
            {
                "t": TENANT,
                "appeal": APPEAL_ID,
                "non_contested": appeal._NON_CONTESTED_ACTS,
            },
        )
        self.assertTrue(q2.params)


class StandingMarksAndTenancyGuardTest(unittest.TestCase):
    """Pin mark hygiene for all 4 lifted marks, preservation of #814, and
    zero unscoped SQL statements in `packages/spine/appeal.py`."""

    def test_four_marks_lifted_and_814_remains_marked(self):
        checked_files = {
            "packages/spine/tests/test_repeat_alarm_holds_attack.py": [],
            "packages/spine/tests/test_appeal_holder_answers.py": [],
            "packages/spine/tests/test_appeal_holder_answers_attack.py": [
                "packages.spine.tests.test_appeal_holder_answers_attack."
                "RoundThree."
                "test_K11_another_campus_s_open_transaction_refuses_her_holder_at_all",
            ],
        }
        for rel, expected_ids in checked_files.items():
            with self.subTest(file=rel):
                src = (REPO / rel).read_text(encoding="utf-8")
                marks = expected_failures.read_marks(src, rel)
                self.assertEqual(sorted(marks), sorted(expected_ids), marks)

                tree = ast.parse(src, filename=rel)
                decorated_xfail = []
                for cls in tree.body:
                    if not isinstance(cls, ast.ClassDef):
                        continue
                    for fn in cls.body:
                        if not isinstance(fn, ast.FunctionDef):
                            continue
                        for dec in fn.decorator_list:
                            if "expectedFailure" in ast.unparse(dec):
                                decorated_xfail.append(
                                    f"{rel[:-3].replace('/', '.')}.{cls.name}.{fn.name}"
                                )
                self.assertEqual(
                    sorted(decorated_xfail),
                    sorted(expected_ids),
                    f"decorator mismatch in {rel}",
                )

    def test_appeal_py_has_zero_unscoped_sql_statements(self):
        rel = "packages/spine/appeal.py"
        src = (REPO / rel).read_text(encoding="utf-8")
        self.assertEqual(
            test_tenancy_guard._unscoped_statements(src, rel),
            [],
            "appeal.py introduced an unscoped tenant-table SQL literal",
        )


if __name__ == "__main__":
    unittest.main()
