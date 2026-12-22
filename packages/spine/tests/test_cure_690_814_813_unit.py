"""Zero-DB red-first unit and contract witnesses for curing standing appeal
expected-failure marks `#690` and `#813`×3 (`test_K13`, `test_L6`, `test_O2`)
plus all P1/P2 attacker findings, while leaving `#814` (`test_K11`) untouched
and marked.

Failure modes proved without a live PostgreSQL instance:
  1. `#690` + `[P1-1]` (`packages/spine/appeal.py::open_appeal`):
     - An anchored emergency appeal locks `spine.cards` `FOR NO KEY UPDATE`
       ONLY where `overlay = 'none'` (the only state where `_CAN_ENGAGE` can
       still change), and defers `spine.reports FOR SHARE` when `card_row is
       None` (`overlay <> 'none'`).
     - A folded repeat alarm (`same is not None`) on an already-non-`none`
       card acquires ZERO lock on `spine.cards` (never waits behind
       `handoff._rows` `FOR UPDATE`), acquires `spine.reports FOR SHARE` AFTER
       `_same_words`, and re-evaluates `#3725` elevated-holder filtering under
       that lock.
     - A non-folding new alarm (`same is None`) on an already-non-`none` card
       acquires `SELECT {_HELD_NOW} FROM spine.cards ... FOR SHARE` strictly
       BEFORE `spine.reports ... FOR SHARE`, preserving canonical `operators ->
       operator_roles -> cards -> reports` lock order while serializing behind
       `confirm_handoff`'s `FOR NO KEY UPDATE` (DD-009 `_born_emergency` vs
       `W-1` live hold).
  2. `#813` + `[P1-2]` + `[P2-1]` (`test_K13` and `test_L6` + poison-row
     quarantine safety + single `clock_timestamp()` snapshot):
     - `open_appeal` captures the opening snapshot inside `_route`'s SINGLE
       SQL statement (for both non-elevated and elevated anchored appeals)
       using `WITH _clk AS MATERIALIZED (SELECT clock_timestamp() AS ts)` so
       routing and the opening snapshot share ONE MVCC snapshot and ONE frozen
       `clock_timestamp()` reading with zero bare `clock_timestamp()` calls.
     - `appeal.opened` NEVER snapshots opaque handles from ordinary due
       `spine.event_staging` rows (which would permanently launder unfolded
       poison rows after `fold_staging` quarantines them). Instead it seals:
         (a) `contested_row_acts_at_open`: sorted distinct handles from
             `ROW_ONLY_SEAT_ACTS` (`spine.escalation_tasks` and mirrored
             `spine.assignment_states`, curing `test_L6`); and
         (b) `contested_clock_ahead_staging_ids`: sorted distinct `staging_id`
             UUID strings of non-quarantined clock-ahead staged acts
             (`s.created_at > (SELECT ts FROM _clk)`, curing `test_K13`),
             joined back in `_contested_sql` to `spine.event_staging s` with
             `_PG_UUID_ARE` guard, both human-act and `assign.assigned` handle
             extraction, AND `NOT EXISTS (... spine.staging_quarantine ...)`
             so later quarantine automatically excludes the row.
  3. `#813` + `[P1-3]` + `[P2-3]` (`test_O2`, post-fold E2 clock-ahead
     visibility for `_named_cards`/historical appeals, `assign.assigned`
     quarantine):
     - Both `spine.event_staging` branches in `_contested_sql` use
       `(((<chain_seq>) IS NULL AND <before_her>) OR (s.created_at >
       clock_timestamp() AND s.staging_seq < <seq>))` AND both filter
       `NOT EXISTS (... spine.staging_quarantine ...)`, so `test_O2` due acts
       agree with `spine.events` (`e.seq < chain_seq`), E2 (`test_K6`) remains
       live after `appeal.opened` folds for un-anchored `_named_cards` and
       historical appeals, and quarantined `assign.assigned` rows never ban
       their assignee.
     - 3-argument callers (`paging.py` passing `_opened_seq_sql(...)`) inherit
       every `#813` cure automatically with zero new bind parameters.
  4. `[P2-2]` (`_acted_after_appeal_sql`):
     - Aligns with `_opened_chain_seq_sql(appeal)` once `appeal.opened` is
       sealed in `spine.events` (`e.seq > chain_seq` + unfolded non-clock-ahead
       staging rows) so a `test_O2` act is treated consistently between
       `already_contested` and `not_before`.
  5. Standing marks, psycopg3 parameter adaptation, and AST tenancy guard:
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
STAGING_ID_1 = "00000000-0000-4000-8000-000000006908"
STAGING_ID_2 = "00000000-0000-4000-8000-000000006909"
OP_SHIELD = "00000000-0000-4000-8000-000000006910"
OP_BACKUP = "00000000-0000-4000-8000-000000006911"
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
    """#690 + [P1-1]: anchored emergency alarms lock `spine.cards` `FOR NO KEY
    UPDATE` only where `overlay = 'none'`, deferring `spine.reports FOR SHARE`
    when `overlay <> 'none'` so folding repeats never lock `spine.cards` while
    non-folding alarms lock `spine.cards FOR SHARE` before `spine.reports FOR
    SHARE` (serializing behind `confirm_handoff`)."""

    def test_690_folding_repeat_skips_card_lock_defers_reports_lock_and_refilters_elevated_holder(self):
        events: list[str] = []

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
                events.append("cards_nokey_none")
                if "overlay = 'none'" not in sql.split("WHERE", 1)[1]:
                    raise AssertionError(
                        "anchored alarm card lock is missing `AND overlay = 'none'` "
                        f"in WHERE clause: {sql}"
                    )
                return None
            if "FROM spine.reports" in sql and "FOR SHARE" in sql:
                events.append("reports_for_share")
                return ("__rows__", [(1,)])
            if "concerns->'emergency'" in sql and "FROM spine.appeals" in sql:
                events.append("post_lock_collapse_read")
                # Must re-evaluate `_HOLDER_SQL` (shield-role eligibility) AND
                # `#3725` elevated/implicated filtering under deferred
                # `spine.reports FOR SHARE` (also verify psycopg3 adapts cleanly).
                if "shield_level <> 'default'" in sql:
                    self.assertIn("shield_officer", sql)
                    self.assertIn("shield_backup", sql)
                    q = PostgresQuery(Transformer())
                    q.convert(sql, params)
                    self.assertTrue(q.params)
                    # Simulate concurrent retro-elevation committing before
                    # `spine.reports FOR SHARE` returned: holder `ops-lead` is
                    # now implicated on the elevated card and must filter to None!
                    return (
                        None,
                        "ops-lead",
                        True,
                        ["ops-lead"],
                        [[OP_SHIELD, "ops-lead"]],
                    )
                return (None,)
            return None

        def fake_same_words(*args, **kwargs):
            events.append("same_words")
            return (EXISTING_APPEAL, CARD_ID, "ops-lead")

        conn = _SeqConn(handler)
        with mock.patch.object(
            appeal, "_same_words", side_effect=fake_same_words,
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
        # Concurrent retro-elevation detected under deferred `reports FOR SHARE`
        # must filter implicated holder `ops-lead` -> None (#3725).
        self.assertIsNone(
            out["held_by"],
            "folding repeat with deferred reports lock must re-filter held_by "
            "under `spine.reports FOR SHARE`",
        )
        self.assertIs(same_mock.call_args.args[6], False)
        # `reports FOR SHARE` MUST run AFTER `_same_words` (never before, so
        # non-folding alarms can acquire `cards FOR SHARE` before `reports FOR SHARE`).
        self.assertEqual(
            events,
            ["cards_nokey_none", "same_words", "reports_for_share", "post_lock_collapse_read"],
            events,
        )
        # Only the single `overlay = 'none' FOR NO KEY UPDATE` card query ran;
        # no second read, no UPDATE, no FOR SHARE / FOR KEY SHARE on `spine.cards`.
        card_queries = [
            q for q, _ in conn.cur.calls
            if "FROM spine.cards" in q and "WHERE tenant_id" in q
        ]
        self.assertEqual(len(card_queries), 1, card_queries)
        self.assertIn("AND overlay = 'none' FOR NO KEY UPDATE", card_queries[0])

    def test_690_p1_1_non_folding_alarm_locks_cards_for_share_before_reports_for_share(self):
        """[P1-1]: non-folding emergency alarm on a non-`none` card MUST lock
        `spine.cards FOR SHARE` strictly BEFORE `spine.reports FOR SHARE`,
        preserving canonical lock order while serializing behind
        `confirm_handoff`'s `FOR NO KEY UPDATE` (DD-009 vs W-1)."""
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

                # Verify canonical lock order:
                # operators FOR SHARE -> operator_roles SHARE ->
                # cards (_HELD_NOW) FOR SHARE -> reports FOR SHARE (on CARD_ID).
                calls = [q for q, _ in conn.cur.calls]
                op_i = next(i for i, q in enumerate(calls) if "FROM spine.operators o" in q)
                role_i = next(
                    i for i, q in enumerate(calls)
                    if "LOCK TABLE spine.operator_roles IN SHARE MODE" in q
                )
                card_share_matches = [
                    (i, q) for i, q in enumerate(calls)
                    if "FROM spine.cards" in q
                    and appeal._HELD_NOW in q
                    and "FOR SHARE" in q
                    and "FOR NO KEY UPDATE" not in q
                ]
                self.assertEqual(
                    len(card_share_matches),
                    1,
                    f"expected `SELECT _HELD_NOW FROM spine.cards ... FOR SHARE` "
                    f"for confirm_handoff serialization; calls={calls}",
                )
                card_share_i = card_share_matches[0][0]
                rep_share_i = next(
                    i for i, (q, p) in enumerate(conn.cur.calls)
                    if "FROM spine.reports" in q
                    and "FOR SHARE" in q
                    and p == (TENANT, CARD_ID)
                )
                self.assertTrue(
                    op_i < role_i < card_share_i < rep_share_i,
                    f"lock order violation: op={op_i}, role={role_i}, "
                    f"card_share={card_share_i}, rep_share={rep_share_i}; calls={calls}",
                )


class Cure813ContestedSnapshotAndChainOrderTest(unittest.TestCase):
    """#813×3 + [P1-2] + [P1-3] + [P2-1] + [P2-2] + [P2-3]."""

    def test_813_p1_2_p2_1_single_materialized_clock_snapshot_in_route_for_plain_and_elevated(self):
        """[P1-2] + [P2-1]: `open_appeal` captures BOTH `contested_row_acts_at_open`
        (from `ROW_ONLY_SEAT_ACTS` only — never ordinary staged rows) and
        `contested_clock_ahead_staging_ids` (`s.created_at > clock`) inside
        `_route`'s SINGLE SQL statement using ONE `WITH _clk AS MATERIALIZED
        (SELECT clock_timestamp() AS ts)` CTE, for both plain and elevated
        anchored cards."""
        for elevated_mode in (False, True):
            with self.subTest(elevated=elevated_mode):
                staged_rows: list[tuple[str, dict]] = []
                route_sqls: list[tuple[str, dict]] = []

                def handler(sql, params, _elev=elevated_mode):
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
                    if "ORDER BY a.created_at LIMIT 1" in sql:
                        return None
                    if "shield_level <> 'default'" in sql and "implicated_refs" in sql:
                        return (_elev, ["shield-officer"] if _elev else None)
                    if "contested AS (" in sql:
                        route_sqls.append((sql, params))
                        if _elev:
                            return (
                                [[OP_SHIELD, "shield-officer"], [OP_BACKUP, "shield-backup"]],
                                ["r-okafor", "ops-lead", "r-okafor"],
                                [STAGING_ID_2, STAGING_ID_1, STAGING_ID_2],
                            )
                        return (
                            "dean-rivera",
                            ["r-okafor", "ops-lead", "r-okafor"],
                            [STAGING_ID_2, STAGING_ID_1, STAGING_ID_2],
                        )
                    if "SELECT operator_id, handle FROM spine.operators" in sql:
                        return (
                            "__rows__",
                            [(OP_SHIELD, "shield-officer"), (OP_BACKUP, "shield-backup")],
                        )
                    if sql.startswith("INSERT INTO spine.appeals"):
                        return (APPEAL_ID,)
                    if sql.startswith("INSERT INTO spine.event_staging"):
                        staged_rows.append((params[2], json.loads(params[3])))
                        return None
                    return ("__rows__", [])

                conn = _SeqConn(handler)
                with (
                    mock.patch.object(appeal, "_same_words", return_value=None),
                    mock.patch.object(appeal, "start_appeal_clock"),
                ):
                    out = appeal.open_appeal(
                        conn,
                        tenant_id=TENANT,
                        by=None,
                        words="The second look was wrong too.",
                        report_id=REPORT_ID,
                        provenance=PROVENANCE,
                    )

                self.assertEqual(
                    out["held_by"],
                    "shield-backup" if elevated_mode else "dean-rivera",
                )
                # Exactly ONE routing+snapshot statement ran (no second
                # `_contested_at_open` query under a separate READ COMMITTED snapshot).
                self.assertEqual(len(route_sqls), 1, route_sqls)
                route_sql, route_params = route_sqls[0]
                self.assertIn(
                    "WITH _clk AS MATERIALIZED (SELECT clock_timestamp() AS ts)",
                    route_sql,
                    "routing + opening snapshot must share one MATERIALIZED clock_timestamp() CTE",
                )
                self.assertIn("(SELECT ts FROM _clk)", route_sql)
                # Outside the single `_clk` CTE definition, zero bare `clock_timestamp()` calls!
                after_clk = route_sql.split("AS ts)", 1)[1]
                self.assertNotIn(
                    "clock_timestamp()",
                    after_clk,
                    "all clock reads inside single-statement route+snapshot must use (SELECT ts FROM _clk)",
                )
                # Clock-ahead staging snapshot checks `s.created_at > (SELECT ts FROM _clk)`
                # AND excludes quarantined rows.
                self.assertIn("s.staging_id::text AS sid", route_sql)
                self.assertIn("s.created_at > (SELECT ts FROM _clk)", route_sql)
                self.assertIn("spine.staging_quarantine", route_sql)
                # Verify psycopg3 parameter adaptation cleanly succeeds on the combined SQL.
                q = PostgresQuery(Transformer())
                q.convert(route_sql, route_params)
                self.assertTrue(q.params)

                # No legacy second snapshot query ran.
                self.assertFalse(
                    any("SELECT DISTINCT k.handle FROM (" in q_str for q_str, _ in conn.cur.calls),
                    "legacy separate _contested_at_open query must not run",
                )

                # Payload seals row-only handles + clock-ahead staging_ids (sorted, distinct),
                # NEVER legacy opaque `contested_at_open`.
                opened = [payload for lit, payload in staged_rows if lit == "appeal.opened"]
                self.assertEqual(len(opened), 1, staged_rows)
                self.assertNotIn("contested_at_open", opened[0])
                self.assertEqual(
                    opened[0].get("contested_row_acts_at_open"),
                    ["ops-lead", "r-okafor"],
                )
                self.assertEqual(
                    opened[0].get("contested_clock_ahead_staging_ids"),
                    [STAGING_ID_1, STAGING_ID_2],
                )

    def test_813_unanchored_open_appeal_does_not_snapshot_or_emit_contested_keys(self):
        staged_rows: list[tuple[str, dict]] = []

        def handler(sql, params):
            if sql == "SELECT spine.current_tenant()":
                return (TENANT,)
            if sql.startswith("INSERT INTO spine.cards"):
                return (CARD_ID,)
            if "ORDER BY a.created_at LIMIT 1" in sql:
                return None
            if "shield_level <> 'default'" in sql and "implicated_refs" in sql:
                return (False, None)
            if "WITH contested AS (" in sql:
                return ("ops-lead",)
            if sql.startswith("INSERT INTO spine.appeals"):
                return (APPEAL_ID,)
            if sql.startswith("INSERT INTO spine.event_staging"):
                staged_rows.append((params[2], json.loads(params[3])))
                return None
            return ("__rows__", [])

        conn = _SeqConn(handler)
        with (
            mock.patch.object(appeal, "_same_words", return_value=None),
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
            any("WITH _clk AS MATERIALIZED" in q for q, _ in conn.cur.calls)
        )
        opened = [payload for lit, payload in staged_rows if lit == "appeal.opened"]
        self.assertEqual(len(opened), 1)
        self.assertNotIn("contested_at_open", opened[0])
        self.assertNotIn("contested_row_acts_at_open", opened[0])
        self.assertNotIn("contested_clock_ahead_staging_ids", opened[0])

    def test_813_p1_2_p1_3_p2_3_contested_sql_snapshot_quarantine_e2_after_fold_and_assign_quarantine(self):
        sql_contests = appeal._contested_sql(
            "%(c)s", "%(since)s", appeal._opened_seq_sql("%(appeal)s")
        )
        sql_paging = appeal._contested_sql(
            "ap.card_id", "ap.created_at", appeal._opened_seq_sql("ap.appeal_id::text")
        )
        sql_named = appeal._contested_sql(
            "n.card", "%(since)s", appeal._opened_seq_sql("%(appeal)s")
        )
        sql_route = appeal._contested_sql("%(contested)s", "now()", appeal._BEFORE_ANY_SEQ)

        for label, sql, appeal_expr, card_expr, since_expr in (
            ("contests", sql_contests, "%(appeal)s", "%(c)s", "%(since)s"),
            ("paging_3arg", sql_paging, "ap.appeal_id::text", "ap.card_id", "ap.created_at"),
            ("named_cards", sql_named, "%(appeal)s", "n.card", "%(since)s"),
        ):
            with self.subTest(caller=label):
                chain_seq = appeal._opened_chain_seq_sql(appeal_expr)
                seq_expr = appeal._opened_seq_sql(appeal_expr)
                before_her = appeal._before_her_sql(
                    "s.created_at", "s.staging_seq", since_expr, seq_expr
                )
                expected_staged_cond = (
                    f"((({chain_seq}) IS NULL AND {before_her}) "
                    f"OR (s.created_at > clock_timestamp() AND s.staging_seq < {seq_expr}))"
                )
                # [P1-3]: BOTH `spine.event_staging` branches (human acts AND
                # `assign.assigned`) must keep E2 (`s.created_at > clock_timestamp()
                # AND s.staging_seq < seq`) live even after `appeal.opened` folds!
                self.assertEqual(
                    sql.count(expected_staged_cond),
                    2,
                    "both human-act and assign.assigned staging branches must keep "
                    "E2 clock-ahead live after fold while gating due rows on chain_seq IS NULL",
                )
                # [P2-3]: `assign.assigned` staging branch MUST exclude quarantined rows!
                assign_idx = sql.index("UNION SELECT s.payload->>'assignee' FROM spine.event_staging s")
                next_union_idx = sql.index("UNION ", assign_idx + 1)
                assign_branch = sql[assign_idx:next_union_idx]
                self.assertIn(
                    "spine.staging_quarantine",
                    assign_branch,
                    "assign.assigned staging branch must exclude quarantined rows (P2-3)",
                )
                # Sealed chain agreement for O2
                self.assertIn("FROM spine.events oe", sql)
                self.assertIn("FROM spine.events e", sql)
                self.assertIn(f"e.seq < {chain_seq}", sql)
                self.assertIn("e.actor_ref", sql)
                self.assertIn("e.payload->>'assignee'", sql)
                # [P1-2]: NO opaque `contested_at_open` (which laundered poison rows);
                # instead separate `contested_row_acts_at_open` (ROW_ONLY_SEAT_ACTS)
                # + `contested_clock_ahead_staging_ids` joined back to `spine.event_staging`
                # with `_PG_UUID_ARE`, both human + `assign.assigned` handles, AND
                # `staging_quarantine` exclusion on BOTH `o` and `s`!
                self.assertNotIn("contested_at_open", sql)
                self.assertIn("jsonb_typeof(o.payload->'contested_row_acts_at_open') = 'array'", sql)
                self.assertIn(
                    "jsonb_typeof(o.payload->'contested_clock_ahead_staging_ids') = 'array'",
                    sql,
                )
                ca_idx = sql.index("contested_clock_ahead_staging_ids")
                ca_tail = sql[ca_idx:]
                self.assertIn("JOIN spine.event_staging s", ca_tail)
                self.assertIn(f"s.card_id = {card_expr}", ca_tail)
                self.assertIn(appeal._PG_UUID_ARE, ca_tail)
                self.assertIn("s.payload->'_actor'->>'ref'", ca_tail)
                self.assertIn("s.literal = 'assign.assigned'", ca_tail)
                self.assertIn("s.payload->>'assignee'", ca_tail)
                self.assertIn("qs.staging_row->>'staging_id' = s.staging_id::text", ca_tail)

        # Route / pre-open call has no appeal expression -> no sealed-chain/snapshot branch
        self.assertNotIn("FROM spine.events e", sql_route)
        self.assertNotIn("contested_row_acts_at_open", sql_route)
        self.assertNotIn("contested_clock_ahead_staging_ids", sql_route)

        # Verify psycopg3 parameter adaptation across caller param dicts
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

    def test_813_p2_2_acted_after_appeal_sql_aligns_with_sealed_chain_seq_and_adapts(self):
        """[P2-2]: `_acted_after_appeal_sql` aligns `not_before` with
        `_opened_chain_seq_sql(appeal)` once `appeal.opened` is folded, so a
        `test_O2` act (dated before appeal #1, sealed after at `x.seq > o.seq`)
        is treated consistently between `already_contested` and `not_before`."""
        sql = appeal._acted_after_appeal_sql(
            "a.card_id",
            "a.created_at",
            appeal._opened_seq_sql("a.appeal_id::text"),
            "a.appeal_id::text",
        )
        chain_seq = appeal._opened_chain_seq_sql("a.appeal_id::text")
        # Must read sealed post-appeal acts from `spine.events e` with `e.seq > chain_seq`
        self.assertIn(f"AND e.seq > {chain_seq}", sql)
        self.assertIn("FROM spine.events e", sql)
        self.assertIn("AND e.literal <> ALL(%(fold_ignored)s)", sql)
        self.assertIn("AND NOT (e.literal = 'appeal.routed'", sql)
        self.assertIn("UNION ALL SELECT e.payload->>'assignee' FROM spine.events e", sql)
        # Staged branches must handle unfolded post-fold acts (`NOT s.folded`)
        # while excluding clock-ahead pre-appeal acts.
        self.assertIn(f"({chain_seq}) IS NOT NULL AND NOT s.folded", sql)
        # Verify psycopg3 parameter adaptation inside `_SAME_IDENTITY_OPEN`
        q = PostgresQuery(Transformer())
        q.convert(
            "SELECT EXISTS (SELECT 1 " + appeal._SAME_IDENTITY_OPEN + ")",
            {
                "t": TENANT,
                "report": REPORT_ID,
                "by": f"reporter-of:{REPORT_ID}",
                "window": appeal.APPEAL_BURST["window_seconds"],
                "non_contested": list(appeal._NON_CONTESTED_ACTS),
                "fold_ignored": list(appeal._FOLD_IGNORED_ACTS),
            },
        )
        self.assertTrue(q.params)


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
        hits = test_tenancy_guard._unscoped_statements(src, rel)
        self.assertEqual(
            hits,
            [],
            f"unscoped SQL statements detected in {rel}: {hits}",
        )


if __name__ == "__main__":
    unittest.main()
