"""Red-first zero-DB witnesses for Batch 53N (#3193, #3192, #3194).

Failure modes proved without a database:
  #3193 (`packages/spine/appeal.py`):
    1. W4-P2a elevated-content broadcast: on any appeal whose card has a
       report with `shield_level <> 'default'`, `open_appeals()` must withhold
       narrative prose (`content_withheld=True`, omit `"description"` and
       `uncovered_claim` prose keys so `Appeals.tsx::isConcerns` still validates)
       from ALL non-shield operational seats AND from non-holding shield seats
       (Founder Ruling 2026-12-01: only the active, non-implicated holding
       shield seat sees her words; another shield seat sees them only after
       recording a take-over).
    2. Pre-routing `implicated_refs IS NULL` (or empty/blank) fail-closed
       exposure (B-16 / W6-3): `open_appeals()`, `take_over_appeal()`, and
       `answer_appeal()` hide pre-routing elevated appeals from ALL non-shield
       seats (and `seat=None` / inactive shield seats), returning 0 rows in
       `open_appeals()` and flat `LookupError` (never 403/409/503) in
       `take_over_appeal()` / `answer_appeal()`.
    3. Implicated-chain silence (W6-3): any seat matching `c.implicated_refs`
       (including canonical case/NFKC/invisible-char/UUID alias expansion) is
       hidden from `open_appeals()`, flat-`LookupError`'d in
       `take_over_appeal()` / `answer_appeal()`, and never chosen by `_route()`.
    4. Elevated routing & adjudication vs Ruling 140 preservation:
       - Elevated appeals route ONLY to active, non-contested, non-implicated
         shield seats (`shield_officer` before `shield_backup`), and may be
         taken over / answered only by them (non-shield non-implicated seats
         on post-routing elevated appeals get `NotThisSeat("elevated_shield_only")`
         with `may_take_over=False`).
       - Retro-elevation invalidates a non-shield `routed_to` holder so
         `held_by` reads `None` and a shield seat may take over.
       - Non-elevated appeals preserve Ruling 140 (`SHIELD_SEATS` excluded from
         routing, take-over, and answering with `code="shield_seat"`).
    5. Canonical `FOR SHARE` locking on `spine.reports` (`cards -> reports ->
       appeals`) inside `_hold_cards()` and `open_appeal()`.

  #3192 (`packages/spine/ride_back.py` + `packages/spine/escalation.py`):
    1. `_seal_sent()` explicitly stamps `created_at = clock_timestamp()`.
    2. `_clock()` queries `clock_timestamp()` instead of `now()`.
    3. `receivable()` and `_LIVE_TOKEN` check `window_ends_at > clock_timestamp()`.
    4. `_send_open()` T1/T2 stamp `sending_at = clock_timestamp()` and
       `window_ends_at = clock_timestamp() + make_interval(hours => %s)`.
    5. `_recover()` and `_lapse()` evaluate & write `clock_timestamp()` after
       `_lock()`.
    6. `answer()` reads post-lock `clock_timestamp()`, stamps `unsure_at =
       clock_timestamp()`, `answered_at = post_lock_now`, passes
       `opened_at = post_lock_now` to `open_task(...)` on the 2nd No, and
       passes `staged_at = post_lock_now` to `commit_action(...)`.

  #3194 (`packages/spine/ride_back.py`):
    1. `_lock()` acquires locks in canonical order:
       `spine.cards FOR UPDATE -> spine.reports ORDER BY report_id FOR SHARE ->
       spine.ride_back_asks FOR UPDATE`.
    2. `approve()` locks `spine.reports ORDER BY report_id FOR SHARE` right
       after `spine.cards FOR UPDATE` and strictly BEFORE `askable()`.

Fictional data only (`example.edu`, `555-01xx`, synthetic UUIDs/handles).
"""
from __future__ import annotations

import json
import pathlib
import sys
import unittest
from contextlib import contextmanager, nullcontext
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import appeal, escalation, ride_back  # noqa: E402

TENANT = "00000000-0000-4000-8000-000000005393"
CARD_ID = "11111111-1111-4111-8111-111111115393"
REPORT_ID = "22222222-2222-4222-8222-222222225393"
APPROVAL_ID = "33333333-3333-4333-8333-333333335393"
ASK_ID = "44444444-4444-4444-8444-444444445393"
APPEAL_ID = "55555555-5555-4555-8555-555555555393"
TOKEN = "66666666-6666-4666-8666-666666665393"
OP_OPS_ID = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaa5301"
OP_DEAN_ID = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaa5302"
OP_SHIELD_ID = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaa5303"
OP_BACKUP_ID = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaa5304"

TX_START = datetime(2026, 12, 15, 16, 0, 0, tzinfo=timezone.utc)
POST_LOCK = datetime(2026, 12, 15, 16, 0, 12, tzinfo=timezone.utc)
OPENED_AT = datetime(2026, 12, 15, 15, 30, 0, tzinfo=timezone.utc)
SECRET_WORDS = "Fictional elevated narrative naming supervisor ops-lead in Annex B."


class _SeqCursor:
    def __init__(self, *, handler):
        self._handler = handler
        self.calls: list[tuple[str, object]] = []
        self._one = None
        self._all: list = []
        self.rowcount = 1
        self.connection = None

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def execute(self, sql, params=None):
        compact = " ".join(sql.split())
        self.calls.append((compact, params))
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


class _SeqConn:
    def __init__(self, handler):
        self.cur = _SeqCursor(handler=handler)
        self.cur.connection = self

    def cursor(self):
        return self.cur

    @contextmanager
    def transaction(self):
        yield


# ═══════════════════════════════════════════════════════════════════════════
# [P0] #3193 — appeal.py W4-P2a elevated content + B-16/W6-3 pre-routing +
#              shield routing/adjudication + FOR SHARE on spine.reports
# ═══════════════════════════════════════════════════════════════════════════
class Issue3193AppealElevatedShieldOfflineTest(unittest.TestCase):
    OPERATORS = [
        [OP_OPS_ID, "ops-lead"],
        [OP_DEAN_ID, "dean-rivera"],
        [OP_SHIELD_ID, "shield-officer"],
        [OP_BACKUP_ID, "shield-backup"],
    ]

    def _open_appeals_conn(
        self,
        *,
        elevated: bool,
        implicated_refs,
        held_by: str | None,
        holder_is_shield: bool,
        caller_is_shield: bool,
        caller_active_shield: bool,
        contested: bool = False,
        concerns: dict | None = None,
    ):
        row_concerns = (
            dict(concerns)
            if concerns is not None
            else {"report_id": REPORT_ID, "description": SECRET_WORDS}
        )

        def handler(sql, params):
            if sql == "SELECT spine.current_tenant()":
                return (TENANT,)
            if "FROM spine.appeals a" in sql:
                # Verify SQL checks spine.reports.shield_level
                return (
                    "__rows__",
                    [
                        (
                            APPEAL_ID,
                            CARD_ID,
                            "routed" if held_by else "opened",
                            held_by,
                            row_concerns,
                            OPENED_AT,
                            "none",
                            contested,
                            caller_is_shield,
                            False,
                            elevated,
                            implicated_refs,
                            caller_active_shield,
                            holder_is_shield,
                            self.OPERATORS,
                        )
                    ],
                )
            raise AssertionError(f"Unexpected SQL in open_appeals: {sql}")

        return _SeqConn(handler)

    def test_open_appeals_sql_references_reports_shield_level_and_implicated_refs(self):
        conn = self._open_appeals_conn(
            elevated=False,
            implicated_refs=None,
            held_by="ops-lead",
            holder_is_shield=False,
            caller_is_shield=False,
            caller_active_shield=False,
        )
        items = appeal.open_appeals(conn, tenant_id=TENANT, seat="dean-rivera")
        self.assertEqual(len(items), 1)
        sql = next(q for q, _ in conn.cur.calls if "FROM spine.appeals a" in q)
        self.assertIn("spine.reports", sql)
        self.assertIn("shield_level", sql)
        self.assertIn("implicated_refs", sql)
        self.assertFalse(items[0]["content_withheld"])
        self.assertEqual(items[0]["concerns"]["description"], SECRET_WORDS)

    def test_open_appeals_hides_pre_routing_elevated_appeal_from_non_shield_and_none(self):
        for bad_refs in (None, [], ["   ", "\u200b"]):
            for seat in ("dean-rivera", "ops-lead", None):
                with self.subTest(implicated_refs=bad_refs, seat=seat):
                    conn = self._open_appeals_conn(
                        elevated=True,
                        implicated_refs=bad_refs,
                        held_by="shield-officer",
                        holder_is_shield=True,
                        caller_is_shield=False,
                        caller_active_shield=False,
                    )
                    out = appeal.open_appeals(conn, tenant_id=TENANT, seat=seat)
                    self.assertEqual(out, [])

    def test_open_appeals_hides_pre_routing_elevated_appeal_from_inactive_shield_seat(self):
        conn = self._open_appeals_conn(
            elevated=True,
            implicated_refs=None,
            held_by="shield-officer",
            holder_is_shield=True,
            caller_is_shield=True,
            caller_active_shield=False,
        )
        out = appeal.open_appeals(conn, tenant_id=TENANT, seat="shield-backup")
        self.assertEqual(out, [])

    def test_open_appeals_hides_elevated_appeal_from_implicated_seat_by_handle_or_uuid_alias(self):
        for refs in (["ops-lead"], [" OPS-LEAD\u200b "], [OP_OPS_ID], [f"{{{OP_OPS_ID.upper()}}}"]):
            with self.subTest(implicated_refs=refs):
                conn = self._open_appeals_conn(
                    elevated=True,
                    implicated_refs=refs,
                    held_by="shield-officer",
                    holder_is_shield=True,
                    caller_is_shield=False,
                    caller_active_shield=False,
                )
                out = appeal.open_appeals(conn, tenant_id=TENANT, seat="ops-lead")
                self.assertEqual(out, [])

    def test_open_appeals_withholds_elevated_narrative_from_non_shield_non_implicated(self):
        conn = self._open_appeals_conn(
            elevated=True,
            implicated_refs=["ops-lead"],
            held_by="shield-officer",
            holder_is_shield=True,
            caller_is_shield=False,
            caller_active_shield=False,
        )
        items = appeal.open_appeals(conn, tenant_id=TENANT, seat="dean-rivera")
        self.assertEqual(len(items), 1)
        row = items[0]
        self.assertTrue(row["content_withheld"])
        self.assertNotIn("description", row["concerns"])
        self.assertEqual(row["concerns"].get("report_id"), REPORT_ID)
        self.assertNotIn(SECRET_WORDS, json.dumps(row, default=str))
        self.assertEqual(row["held_by"], "shield-officer")
        self.assertEqual(
            row["this_seat"],
            {
                "may_answer": False,
                "may_take_over": False,
                "code": "elevated_shield_only",
                "message": appeal.ELEVATED_SHIELD_ONLY,
            },
        )

    def test_open_appeals_shows_elevated_words_only_to_holding_shield_seat(self):
        # Holding shield seat sees words (even pre-routing implicated_refs=None)
        conn_holder = self._open_appeals_conn(
            elevated=True,
            implicated_refs=None,
            held_by="shield-officer",
            holder_is_shield=True,
            caller_is_shield=True,
            caller_active_shield=True,
        )
        [holder_row] = appeal.open_appeals(
            conn_holder, tenant_id=TENANT, seat="shield-officer"
        )
        self.assertFalse(holder_row["content_withheld"])
        self.assertEqual(holder_row["concerns"]["description"], SECRET_WORDS)
        self.assertTrue(holder_row["this_seat"]["may_answer"])
        self.assertFalse(holder_row["this_seat"]["may_take_over"])

        # Non-holding shield backup sees metadata with content_withheld=True until take-over
        conn_backup = self._open_appeals_conn(
            elevated=True,
            implicated_refs=None,
            held_by="shield-officer",
            holder_is_shield=True,
            caller_is_shield=True,
            caller_active_shield=True,
        )
        [backup_row] = appeal.open_appeals(
            conn_backup, tenant_id=TENANT, seat="shield-backup"
        )
        self.assertTrue(backup_row["content_withheld"])
        self.assertNotIn("description", backup_row["concerns"])
        self.assertNotIn(SECRET_WORDS, json.dumps(backup_row, default=str))
        self.assertFalse(backup_row["this_seat"]["may_answer"])
        self.assertTrue(backup_row["this_seat"]["may_take_over"])
        self.assertEqual(backup_row["this_seat"]["code"], "not_yours")

    def test_open_appeals_retro_elevation_clears_non_shield_holder(self):
        # Appeal originally routed to non-shield ops-lead, later retro-elevated
        conn = self._open_appeals_conn(
            elevated=True,
            implicated_refs=["other-op"],
            held_by="ops-lead",
            holder_is_shield=False,
            caller_is_shield=True,
            caller_active_shield=True,
        )
        [row] = appeal.open_appeals(conn, tenant_id=TENANT, seat="shield-officer")
        self.assertIsNone(row["held_by"])
        self.assertTrue(row["content_withheld"])
        self.assertNotIn("description", row["concerns"])
        self.assertEqual(row["this_seat"]["code"], "not_held")
        self.assertTrue(row["this_seat"]["may_take_over"])

    def test_hold_cards_locks_cards_then_reports_for_share(self):
        executed: list[str] = []

        def handler(sql, params):
            executed.append(sql)
            if "current_setting('lock_timeout')" in sql:
                return ("0",)
            if "FROM pg_trigger" in sql:
                return (3,)
            return None

        conn = _SeqConn(handler)
        appeal._hold_cards(conn.cur, TENANT, [CARD_ID])
        cards_idx = next(
            i for i, q in enumerate(executed)
            if "FROM spine.cards" in q and "FOR SHARE" in q
        )
        reports_idx = next(
            i for i, q in enumerate(executed)
            if "FROM spine.reports" in q and "ORDER BY card_id, report_id FOR SHARE" in q
        )
        esc_idx = next(
            i for i, q in enumerate(executed)
            if "pg_advisory_xact_lock_shared(" in q and "appeal.esc_fence:" in q
        )
        self.assertTrue(esc_idx < cards_idx < reports_idx, executed)

    def test_locked_for_update_query_fits_within_pg_stat_activity_truncation_limit(self):
        raw_sqls: list[str] = []

        class _RawCaptureCursor:
            def __init__(self, *, state="routed", routed_to="ops-lead",
                         holder=None, elevated=True, implicated_refs=None):
                self._state = state
                self._routed_to = routed_to
                self._holder = holder
                self._elevated = elevated
                self._implicated_refs = implicated_refs
                self._one = None

            def execute(self, sql, params=None):
                raw_sqls.append(sql)
                if "FOR UPDATE" in sql:
                    if "LEFT JOIN spine.cards" in sql:
                        # Legacy single-statement shape (fails byte-limit assertion below).
                        self._one = (
                            self._state, self._holder, CARD_ID, True, OPENED_AT,
                            self._routed_to, self._elevated, self._implicated_refs,
                        )
                    else:
                        self._one = (
                            self._state, self._routed_to, CARD_ID, True, OPENED_AT,
                        )
                elif "FROM spine.appeals a LEFT JOIN spine.cards c" in sql:
                    self._one = (self._holder, self._elevated, self._implicated_refs)
                else:
                    raise AssertionError(f"Unexpected SQL in _locked: {sql}")

            def fetchone(self):
                return self._one

        # 1. Retro-elevated appeal: short FOR UPDATE lock + post-lock metadata read
        cur = _RawCaptureCursor(
            state="routed", routed_to="ops-lead", holder=None,
            elevated=True, implicated_refs=["ops-lead"],
        )
        got = appeal._locked(cur, TENANT, APPEAL_ID)
        self.assertEqual(
            got,
            ("routed", None, CARD_ID, True, OPENED_AT, "ops-lead", True, ["ops-lead"]),
        )
        for_update_sqls = [q for q in raw_sqls if "FOR UPDATE" in q]
        self.assertEqual(len(for_update_sqls), 1)
        lock_sql = for_update_sqls[0]
        lock_bytes = lock_sql.encode("utf-8")
        self.assertLess(
            len(lock_bytes),
            512,
            f"_locked() FOR UPDATE statement is {len(lock_bytes)} bytes; must be < 512 "
            "bytes so PostgreSQL pg_stat_activity (track_activity_query_size=1024) "
            "never truncates FROM spine.appeals ... FOR UPDATE",
        )
        head_512 = lock_bytes[:512].decode("utf-8", errors="ignore")
        self.assertIn("FROM spine.appeals", head_512)
        self.assertIn("FOR UPDATE", head_512)
        self.assertLess(head_512.index("FROM spine.appeals"), head_512.index("FOR UPDATE"))

        # Post-lock metadata query runs immediately after FOR UPDATE (same cursor)
        self.assertEqual(len(raw_sqls), 2)
        meta_sql = raw_sqls[1]
        self.assertNotIn("FOR UPDATE", meta_sql)
        self.assertIn(appeal._HOLDER_SQL, meta_sql)
        self.assertIn("shield_level <> 'default'", meta_sql)
        self.assertIn("c.implicated_refs", meta_sql)
        self.assertIn("LEFT JOIN spine.cards c", meta_sql)

        # 2. Answered appeal: elevated stays silent (returns row for caller's
        #    hidden-seat LookupError check); non-elevated raises ANSWERED_ALREADY.
        raw_sqls.clear()
        elev_ans = appeal._locked(
            _RawCaptureCursor(state="answered", routed_to="shield-officer",
                              holder="shield-officer", elevated=True,
                              implicated_refs=None),
            TENANT, APPEAL_ID,
        )
        self.assertEqual(elev_ans[0], "answered")
        self.assertTrue(elev_ans[6])

        with self.assertRaises(ValueError) as ctx:
            appeal._locked(
                _RawCaptureCursor(state="answered", routed_to="ops-lead",
                                  holder="ops-lead", elevated=False,
                                  implicated_refs=None),
                TENANT, APPEAL_ID,
            )
        self.assertEqual(str(ctx.exception), appeal.ANSWERED_ALREADY)

    def test_answer_and_take_over_hide_pre_routing_or_implicated_elevated_even_if_answered(self):
        for state in ("routed", "answered"):
            for implicated_refs, by in (
                (None, "dean-rivera"),
                ([], "dean-rivera"),
                (["ops-lead"], "ops-lead"),
                ([OP_OPS_ID], "ops-lead"),
            ):
                with self.subTest(state=state, refs=implicated_refs, by=by):
                    def handler(sql, params):
                        if sql == "SELECT spine.current_tenant()":
                            return (TENANT,)
                        if "SHOW transaction_isolation" in sql:
                            return ("read committed",)
                        if "FROM spine.operators o" in sql and "FOR SHARE" in sql:
                            return ("__rows__", [])
                        if "LOCK TABLE spine.operator_roles IN SHARE MODE" in sql:
                            return None
                        if "FROM spine.appeals a WHERE a.tenant_id = %s AND a.appeal_id = %s" in sql and "FOR UPDATE" not in sql:
                            return (None,)
                        if "current_setting('lock_timeout')" in sql:
                            return ("0",)
                        if "set_config('lock_timeout'" in sql:
                            return None
                        if "FROM spine.cards" in sql and "FOR SHARE" in sql:
                            return None
                        if "FROM spine.reports" in sql and "FOR SHARE" in sql:
                            return None
                        if "FROM pg_trigger" in sql:
                            return (3,)
                        if sql.startswith("SELECT pg_advisory_xact_lock_shared(") and "appeal.esc_fence:" in sql:
                            return None
                        if sql.startswith("SELECT pg_advisory_xact_lock(") and "appeal.card_fence:" in sql:
                            return None
                        if "FROM spine.appeals a" in sql and "FOR UPDATE" in sql:
                            return (
                                state,
                                "shield-officer",
                                CARD_ID,
                                True,
                                OPENED_AT,
                            )
                        if "FROM spine.appeals a LEFT JOIN spine.cards c" in sql:
                            return (
                                "shield-officer",
                                True,
                                implicated_refs,
                            )
                        if "spine.operator_roles" in sql:
                            return (False,)
                        if "SELECT operator_id, handle FROM spine.operators" in sql:
                            return ("__rows__", [(OP_OPS_ID, "ops-lead"), (OP_DEAN_ID, "dean-rivera")])
                        raise AssertionError(f"Unexpected SQL: {sql}")

                    conn = _SeqConn(handler)
                    with mock.patch.object(appeal, "_settle", return_value=(CARD_ID, True)):
                        with self.assertRaises(LookupError):
                            appeal.answer_appeal(
                                conn,
                                tenant_id=TENANT,
                                appeal_id=APPEAL_ID,
                                by=by,
                                outcome="covered",
                                reason="Fictional probe.",
                            )
                    conn2 = _SeqConn(handler)
                    with mock.patch.object(appeal, "_settle", return_value=(CARD_ID, True)):
                        with self.assertRaises(LookupError):
                            appeal.take_over_appeal(
                                conn2,
                                tenant_id=TENANT,
                                appeal_id=APPEAL_ID,
                                by=by,
                                reason="Fictional probe.",
                            )

    def test_answer_and_take_over_refuse_non_shield_non_implicated_on_routed_elevated(self):
        def handler(sql, params):
            if sql == "SELECT spine.current_tenant()":
                return (TENANT,)
            if "SHOW transaction_isolation" in sql:
                return ("read committed",)
            if "FROM spine.operators o" in sql and "FOR SHARE" in sql:
                return ("__rows__", [])
            if "LOCK TABLE spine.operator_roles IN SHARE MODE" in sql:
                return None
            if "FROM spine.appeals a WHERE a.tenant_id = %s AND a.appeal_id = %s" in sql and "FOR UPDATE" not in sql:
                return (None,)
            if "current_setting('lock_timeout')" in sql:
                return ("0",)
            if "set_config('lock_timeout'" in sql:
                return None
            if "FROM spine.cards" in sql and "FOR SHARE" in sql:
                return None
            if "FROM spine.reports" in sql and "FOR SHARE" in sql:
                return None
            if "FROM pg_trigger" in sql:
                return (3,)
            if sql.startswith("SELECT pg_advisory_xact_lock_shared(") and "appeal.esc_fence:" in sql:
                return None
            if sql.startswith("SELECT pg_advisory_xact_lock(") and "appeal.card_fence:" in sql:
                return None
            if "FROM spine.appeals a" in sql and "FOR UPDATE" in sql:
                return (
                    "routed",
                    "shield-officer",
                    CARD_ID,
                    True,
                    OPENED_AT,
                )
            if "FROM spine.appeals a LEFT JOIN spine.cards c" in sql:
                return (
                    "shield-officer",
                    True,
                    ["ops-lead"],
                )
            if "spine.operator_roles" in sql:
                seat = params.get("seat") if isinstance(params, dict) else None
                return (seat in ("shield-officer", "shield-backup"),)
            if "SELECT operator_id, handle FROM spine.operators" in sql:
                return (
                    "__rows__",
                    [(OP_OPS_ID, "ops-lead"), (OP_DEAN_ID, "dean-rivera"), (OP_SHIELD_ID, "shield-officer")],
                )
            raise AssertionError(f"Unexpected SQL: {sql}")

        for fn in (
            lambda c: appeal.answer_appeal(
                c, tenant_id=TENANT, appeal_id=APPEAL_ID, by="dean-rivera",
                outcome="covered", reason="Fictional attempt.",
            ),
            lambda c: appeal.take_over_appeal(
                c, tenant_id=TENANT, appeal_id=APPEAL_ID, by="dean-rivera",
                reason="Fictional attempt.",
            ),
        ):
            conn = _SeqConn(handler)
            with mock.patch.object(appeal, "_settle", return_value=(CARD_ID, True)):
                with self.assertRaises(appeal.NotThisSeat) as ctx:
                    fn(conn)
            self.assertEqual(ctx.exception.code, "elevated_shield_only")
            self.assertFalse(ctx.exception.may_take_over)

    def test_route_elevated_selects_shield_seats_only_and_excludes_implicated(self):
        def handler(sql, params):
            if "SHOW transaction_isolation" in sql:
                return ("read committed",)
            if "FROM spine.operators o" in sql and "FOR SHARE" in sql:
                return ("__rows__", [])
            if "LOCK TABLE spine.operator_roles IN SHARE MODE" in sql:
                return None
            if "shield_level <> 'default'" in sql:
                return (True, ["shield-officer"])
            if "SELECT operator_id, handle FROM spine.operators" in sql:
                return (
                    "__rows__",
                    [(OP_SHIELD_ID, "shield-officer"), (OP_BACKUP_ID, "shield-backup")],
                )
            if "shield_officer" in sql and "shield_backup" in sql:
                return (
                    "__rows__",
                    [(OP_SHIELD_ID, "shield-officer"), (OP_BACKUP_ID, "shield-backup")],
                )
            raise AssertionError(f"Unexpected SQL in _route(elevated): {sql}")

        conn = _SeqConn(handler)
        routed = appeal._route(conn.cur, TENANT, CARD_ID, anchored=True)
        self.assertEqual(routed, "shield-backup")

    def test_settle_hides_pre_routing_and_implicated_elevated_before_answered_or_poll(self):
        for state in ("routed", "answered"):
            for implicated_refs, by in (
                (None, "dean-rivera"),
                ([], "dean-rivera"),
                (["ops-lead"], "ops-lead"),
                ([OP_OPS_ID], "ops-lead"),
            ):
                with self.subTest(state=state, refs=implicated_refs, by=by):
                    def handler(sql, params):
                        if sql == "SELECT spine.current_tenant()":
                            return (TENANT,)
                        if "FROM spine.appeals a LEFT JOIN spine.cards c" in sql:
                            return (CARD_ID, True, OPENED_AT, state, True, implicated_refs)
                        if "spine.operator_roles" in sql:
                            return (False,)
                        if "SELECT operator_id, handle FROM spine.operators" in sql:
                            return (
                                "__rows__",
                                [(OP_OPS_ID, "ops-lead"), (OP_DEAN_ID, "dean-rivera")],
                            )
                        raise AssertionError(
                            f"_settle must fail closed before polling or answering: {sql}"
                        )

                    conn = _SeqConn(handler)
                    with self.assertRaises(LookupError):
                        appeal._settle(conn, TENANT, APPEAL_ID, by=by)

    def test_named_cards_refuses_hidden_elevated_card_with_flat_not_readable(self):
        for implicated_refs, by in (
            (None, "dean-rivera"),
            (["ops-lead"], "ops-lead"),
        ):
            with self.subTest(refs=implicated_refs, by=by):
                def handler(sql, params):
                    if "FROM unnest(" in sql:
                        return ("__rows__", [(CARD_ID, True, False, True, implicated_refs)])
                    if "spine.operator_roles" in sql:
                        return (False,)
                    if "SELECT operator_id, handle FROM spine.operators" in sql:
                        return (
                            "__rows__",
                            [(OP_OPS_ID, "ops-lead"), (OP_DEAN_ID, "dean-rivera")],
                        )
                    raise AssertionError(f"Unexpected SQL in _named_cards: {sql}")

                conn = _SeqConn(handler)
                with self.assertRaisesRegex(
                    ValueError,
                    "one of those it names is not readable here",
                ):
                    appeal._named_cards(
                        conn.cur, TENANT, [CARD_ID], OPENED_AT, by, APPEAL_ID
                    )

    def test_redact_elevated_concerns_strips_both_anchored_and_uncovered_prose(self):
        class _StrSub(str):
            pass

        redacted_anchored = appeal._redact_elevated_concerns(
            {
                "report_id": REPORT_ID,
                "description": SECRET_WORDS,
                "emergency": {
                    "card_id": CARD_ID,
                    "report_id": REPORT_ID,
                    "description": SECRET_WORDS,
                    "extra_secret": "must not survive",
                },
                "unexpected_free_text": "must not survive",
            }
        )
        self.assertEqual(
            redacted_anchored,
            {
                "report_id": REPORT_ID,
                "emergency": {"card_id": CARD_ID, "report_id": REPORT_ID},
            },
        )
        # Non-dict, missing key, or str-subclass values in emergency/report_id are omitted
        for bad_em in (
            "not-a-dict",
            {"card_id": CARD_ID},
            {"report_id": REPORT_ID},
            {"card_id": _StrSub(CARD_ID), "report_id": REPORT_ID},
            {"card_id": CARD_ID, "report_id": _StrSub(REPORT_ID)},
        ):
            with self.subTest(emergency=bad_em):
                got = appeal._redact_elevated_concerns(
                    {"report_id": _StrSub(REPORT_ID), "emergency": bad_em}
                )
                self.assertEqual(got, {})

        redacted_uncovered = appeal._redact_elevated_concerns(
            {
                "uncovered_claim": {
                    "description": SECRET_WORDS,
                    "where": "Annex B",
                    "when": "Tuesday",
                }
            }
        )
        self.assertEqual(redacted_uncovered, {"uncovered_claim": {}})

    def test_str_subclass_seat_and_by_rejected_everywhere_and_fail_closed(self):
        import uuid as _uuid

        class ImplicatedHijackSeat(str):
            def __iter__(self):
                return iter(())

            def __eq__(self, other):
                return False

            def __ne__(self, other):
                return True

            def __hash__(self):
                return super().__hash__()

        class UuidSub(_uuid.UUID):
            pass

        hijack = ImplicatedHijackSeat("ops-lead")
        dummy_conn = _SeqConn(lambda sql, _p: (_ for _ in ()).throw(
            AssertionError(f"SQL must not execute for str-subclass input: {sql}")
        ))

        with self.assertRaises(ValueError):
            appeal.answer_appeal(
                dummy_conn, tenant_id=TENANT, appeal_id=APPEAL_ID,
                by=hijack, outcome="covered", reason="Fictional reason.",
            )
        with self.assertRaises(ValueError):
            appeal.take_over_appeal(
                dummy_conn, tenant_id=TENANT, appeal_id=APPEAL_ID,
                by=hijack, reason="Fictional reason.",
            )
        with self.assertRaises(ValueError):
            appeal.open_appeals(dummy_conn, tenant_id=TENANT, seat=hijack)
        with self.assertRaises(ValueError):
            appeal._settle(dummy_conn, TENANT, APPEAL_ID, by=hijack)
        with self.assertRaises(ValueError):
            appeal._named_cards(
                dummy_conn.cur, TENANT, [CARD_ID], OPENED_AT, hijack, APPEAL_ID
            )
        with self.assertRaises(ValueError):
            appeal._active_shield(dummy_conn.cur, TENANT, hijack)
        with self.assertRaises(ValueError):
            appeal._shield(dummy_conn.cur, TENANT, hijack)
        with self.assertRaises(ValueError):
            appeal._appeal_hidden_from_seat(
                dummy_conn.cur, TENANT, hijack, elevated=True,
                implicated_refs=["dean-rivera"], is_active_shield=True,
            )
        with self.assertRaises(ValueError):
            appeal._canonical_implicated_set([hijack])
        with self.assertRaises(ValueError):
            appeal._canonical_implicated_set(["dean-rivera", hijack])
        with self.assertRaises(ValueError):
            appeal._canonical_implicated_set([UuidSub(OP_OPS_ID)])
        with self.assertRaises(ValueError):
            appeal._canonical_implicated_set(hijack)

        # Defensive fail-closed in _seat_matches_implicated (True = implicated)
        self.assertTrue(appeal._seat_matches_implicated(hijack, {"dean-rivera"}, []))
        self.assertTrue(appeal._seat_matches_implicated(hijack, set(), []))
        self.assertTrue(
            appeal._seat_matches_implicated("dean-rivera", {hijack}, [])
        )

    def test_braille_pattern_blank_implicated_refs_evaluates_empty_and_fails_closed(self):
        for blank_refs in (["\u2800"], ["\u2800\u2800"], [" \u2800\u200b "]):
            with self.subTest(refs=blank_refs):
                self.assertEqual(appeal._canonical_implicated_set(blank_refs), set())
                conn = self._open_appeals_conn(
                    elevated=True,
                    implicated_refs=blank_refs,
                    held_by="shield-officer",
                    holder_is_shield=True,
                    caller_is_shield=False,
                    caller_active_shield=False,
                )
                self.assertEqual(
                    appeal.open_appeals(conn, tenant_id=TENANT, seat="dean-rivera"),
                    [],
                )
        self.assertEqual(appeal._strict_canonical_seat_ref("ops-\u2800lead"), "ops-lead")

    def test_holder_sql_and_receipt_holder_sql_enforce_retro_elevated_shield_eligibility(self):
        for name, fragment in (
            ("_HOLDER_SQL", appeal._HOLDER_SQL),
            ("_RECEIPT_HOLDER_SQL", appeal._RECEIPT_HOLDER_SQL),
        ):
            with self.subTest(sql=name):
                self.assertIn(appeal._ELIGIBLE_ACTIVE_HOLDER_SQL, fragment)
                self.assertIn("shield_level <> 'default'", fragment)
                self.assertIn("shield_officer", fragment)
                self.assertIn("shield_backup", fragment)
                self.assertIn("implicated_refs", fragment)
                self.assertIn("NFKC", fragment)
                for marker in (
                    r"\u00A0",
                    r"\u00AD",
                    r"\u2000-\u200F",
                    r"\u205F-\u206F",
                    r"\u2800",
                    r"\u3164",
                ):
                    self.assertIn(marker, fragment)

    def test_receipt_contests_and_open_appeal_collapse_parity_on_unicode_nfkc_implicated_refs(self):
        def _to_fullwidth(text: str) -> str:
            return "".join(
                chr(ord(c) + 0xFEE0) if 0x21 <= ord(c) <= 0x7E else c
                for c in text
            )

        obfuscated_variants = [
            ["shield\u00a0-officer"],
            ["shield\u2060-officer"],
            ["shield\u00ad-officer"],
            ["shield\u200e-officer"],
            ["shield\u3164-officer"],
            ["shield\u2800-officer"],
            [_to_fullwidth("shield-officer")],
            [_to_fullwidth(OP_SHIELD_ID)],
            ["\uff5b" + _to_fullwidth(OP_SHIELD_ID) + "\uff5d"],
        ]

        # 1. _strict_canonical_seat_ref parity across every variant + extra fillers
        for variant in obfuscated_variants[:7]:
            self.assertEqual(
                appeal._strict_canonical_seat_ref(variant[0]),
                "shield-officer",
            )
        for variant in obfuscated_variants[7:]:
            self.assertEqual(
                appeal._strict_canonical_seat_ref(variant[0]),
                OP_SHIELD_ID,
            )
        for extra in ("\U00013441", "\U00013442", "\U00016FE4", "\U0001BC9D", "\U0001D159"):
            self.assertEqual(
                appeal._strict_canonical_seat_ref(f"shield{extra}-officer"),
                "shield-officer",
            )

        # 2. receipt(), contests(), and calm open_appeal() collapse all nullify
        #    implicated shield holder even if SQL returned raw routed_to.
        for refs in obfuscated_variants:
            with self.subTest(implicated_refs=refs):
                rcur = _SeqConn(
                    lambda _sql, _p, _refs=refs: (
                        "shield-officer", None, None, False, True, _refs, self.OPERATORS
                    )
                ).cur
                self.assertEqual(
                    appeal.receipt(rcur, tenant_id=TENANT, appeal_id=APPEAL_ID),
                    appeal.UNHELD,
                )

                ccur = _SeqConn(
                    lambda _sql, _p, _refs=refs: (
                        "__rows__",
                        [(
                            "shield-officer", None, None, None, OPENED_AT,
                            False, True, _refs, self.OPERATORS,
                        )],
                    )
                ).cur
                self.assertEqual(
                    appeal.contests(ccur, tenant_id=TENANT, report_id=REPORT_ID),
                    (appeal.UNHELD,),
                )

                def collapse_handler(sql, _p, _refs=refs):
                    if sql == "SELECT spine.current_tenant()":
                        return (TENANT,)
                    if "SHOW transaction_isolation" in sql:
                        return ("read committed",)
                    if "FROM spine.operators o" in sql and "FOR SHARE" in sql:
                        return ("__rows__", [])
                    if "LOCK TABLE spine.operator_roles IN SHARE MODE" in sql:
                        return None
                    if "FROM spine.cards" in sql and "FOR KEY SHARE" in sql:
                        return (1,)
                    if "FROM spine.reports" in sql and "FOR SHARE" in sql:
                        return ("__rows__", [(1,)])
                    if "FROM spine.reports r JOIN spine.tenants" in sql:
                        return (CARD_ID, "unverified")
                    if "pg_advisory_xact_lock" in sql:
                        return None
                    if "FROM spine.appeals a WHERE" in sql:
                        return (
                            APPEAL_ID, CARD_ID, "shield-officer", REPORT_ID,
                            True, _refs, self.OPERATORS,
                        )
                    raise AssertionError(f"Unexpected SQL on calm collapse: {sql}")

                c_conn = _SeqConn(collapse_handler)
                collapsed = appeal.open_appeal(
                    c_conn, tenant_id=TENANT, by=None,
                    words="Fictional calm repeat.", report_id=REPORT_ID,
                )
                self.assertTrue(collapsed["collapsed"])
                self.assertEqual(collapsed["appeal_id"], APPEAL_ID)
                self.assertIsNone(collapsed["held_by"])

    def test_open_appeal_calm_anchored_uses_cards_for_key_share_then_reports_for_share(self):
        executed: list[str] = []

        def handler(sql, _p):
            executed.append(sql)
            if sql == "SELECT spine.current_tenant()":
                return (TENANT,)
            if "SHOW transaction_isolation" in sql:
                return ("read committed",)
            if "FROM spine.operators o" in sql and "FOR SHARE" in sql:
                return ("__rows__", [])
            if "LOCK TABLE spine.operator_roles IN SHARE MODE" in sql:
                return None
            if "FROM spine.reports r JOIN spine.tenants" in sql:
                return (CARD_ID, "unverified")
            if "pg_advisory_xact_lock" in sql:
                return None
            if "FROM spine.appeals a WHERE" in sql:
                return None
            if "FROM spine.cards WHERE tenant_id" in sql:
                return (1,)
            if "FROM spine.reports WHERE tenant_id" in sql:
                return ("__rows__", [(1,)])
            if "INSERT INTO spine.appeals" in sql:
                return (APPEAL_ID,)
            return None

        conn = _SeqConn(handler)
        with (
            mock.patch.object(appeal, "_same_words", return_value=None),
            mock.patch.object(appeal, "_route", return_value="ops-lead"),
            mock.patch.object(appeal, "start_appeal_clock"),
            mock.patch.object(appeal, "_stage"),
        ):
            res = appeal.open_appeal(
                conn, tenant_id=TENANT, by=None, words="Fictional calm contest.",
                report_id=REPORT_ID,
            )
        self.assertEqual(res["appeal_id"], APPEAL_ID)
        card_idx = next(
            i for i, q in enumerate(executed)
            if "FROM spine.cards" in q and "FOR KEY SHARE" in q
        )
        rep_idx = next(
            i for i, q in enumerate(executed)
            if "FROM spine.reports" in q and "ORDER BY report_id FOR SHARE" in q
        )
        self.assertLess(card_idx, rep_idx)
        # Must NOT take FOR SHARE on spine.cards for a calm anchored appeal
        self.assertFalse(
            any("FROM spine.cards" in q and "FOR SHARE" in q for q in executed)
        )


# ═══════════════════════════════════════════════════════════════════════════
# [P1] #3192 — ride_back.py post-lock clock_timestamp() & staged_at
# ═══════════════════════════════════════════════════════════════════════════
class Issue3192RideBackPostLockClockOfflineTest(unittest.TestCase):
    def test_seal_sent_explicitly_stamps_created_at_clock_timestamp(self):
        conn = _SeqConn(lambda _sql, _p: None)
        ride_back._seal_sent(
            conn.cur,
            TENANT,
            {"ask_id": ASK_ID, "card_id": CARD_ID, "approval_id": APPROVAL_ID, "leaf": "access.entrance"},
            window=POST_LOCK + timedelta(hours=72),
            wire="fictional_sms",
            outcome="dispatched",
        )
        sql, _params = conn.cur.calls[0]
        self.assertIn("created_at", sql)
        self.assertIn("clock_timestamp()", sql)

    def test_clock_receivable_and_live_token_use_clock_timestamp_not_now(self):
        self.assertIn("clock_timestamp()", ride_back._LIVE_TOKEN)
        self.assertNotIn("now()", ride_back._LIVE_TOKEN)

        conn_clk = _SeqConn(lambda _sql, _p: (POST_LOCK, "UTC", None))
        ride_back._clock(conn_clk.cur, TENANT)
        self.assertIn("clock_timestamp()", conn_clk.cur.calls[0][0])
        self.assertNotIn("now()", conn_clk.cur.calls[0][0])

        conn_rec = _SeqConn(
            lambda sql, _p: (TENANT,)
            if sql == "SELECT spine.current_tenant()"
            else (True, True, True, False, True, True)
        )
        self.assertEqual(ride_back.receivable(conn_rec.cur, TENANT, ASK_ID), (True, None))
        rec_sql = next(q for q, _ in conn_rec.cur.calls if "FROM spine.ride_back_asks" in q)
        self.assertIn("clock_timestamp()", rec_sql)
        self.assertNotIn("now()", rec_sql)

    def test_send_open_recover_and_lapse_use_clock_timestamp_not_now(self):
        # _send_open T1 & T2
        ask = {
            "ask_id": ASK_ID, "card_id": CARD_ID, "report_id": REPORT_ID,
            "approval_id": APPROVAL_ID, "leaf": "access.entrance",
            "state": "approved", "answer": None, "why": None,
            "created_at": TX_START, "window_ends_at": None,
            "wire": "fictional_sms", "page_token": TOKEN,
        }
        conn = _SeqConn(
            lambda sql, _p: (POST_LOCK + timedelta(hours=72),)
            if "RETURNING window_ends_at" in sql
            else None
        )
        wire_open = mock.MagicMock()
        wire_open.send.return_value = "SM-fictional-1"
        adapter = mock.MagicMock(wire="fictional_sms")
        with (
            mock.patch.object(ride_back, "_checked", return_value=(ask, "hello", "+12015550191")),
            mock.patch.object(ride_back, "_window_hours", return_value=72),
        ):
            outcome = ride_back._send_open(
                conn, TENANT, ASK_ID, adapter, "worker-1", wire_open, "hello", "+12015550191"
            )
        self.assertEqual(outcome, "sent")
        t1_sql = next(q for q, _ in conn.cur.calls if "SET state = 'sending'" in q)
        t2_sql = next(q for q, _ in conn.cur.calls if "RETURNING window_ends_at" in q)
        seal_sql = next(q for q, _ in conn.cur.calls if "INSERT INTO spine.event_staging" in q)
        for q in (t1_sql, t2_sql, seal_sql):
            self.assertIn("clock_timestamp()", q)
            self.assertNotIn("now()", q)

        # _recover
        conn_rec = _SeqConn(
            lambda sql, _p: (POST_LOCK + timedelta(hours=72),)
            if "RETURNING window_ends_at" in sql
            else None
        )
        rep = {}
        with (
            mock.patch.object(ride_back, "_asks_in", return_value=[ASK_ID]),
            mock.patch.object(ride_back, "_lock", return_value=ask),
            mock.patch.object(ride_back, "_window_hours", return_value=72),
        ):
            ride_back._recover(conn_rec, TENANT, rep)
        self.assertEqual(rep, {"recovered": 1})
        rec_upd = next(q for q, _ in conn_rec.cur.calls if "SET state = 'outcome_ambiguous'" in q)
        self.assertIn("clock_timestamp()", rec_upd)
        self.assertNotIn("now()", rec_upd)

        # _lapse (both candidate query extra and post-lock UPDATE)
        conn_lap = _SeqConn(lambda _sql, _p: (1,))
        extras: list[str] = []

        def fake_asks_in(_c, _t, _states, extra=""):
            extras.append(extra)
            return [ASK_ID]

        rep_lap = {}
        with (
            mock.patch.object(ride_back, "_asks_in", side_effect=fake_asks_in),
            mock.patch.object(ride_back, "_lock", return_value=ask),
        ):
            ride_back._lapse(conn_lap, TENANT, rep_lap)
        self.assertEqual(rep_lap, {"lapsed": 1})
        self.assertIn("clock_timestamp()", extras[0])
        self.assertNotIn("now()", extras[0])
        lap_upd = next(q for q, _ in conn_lap.cur.calls if "SET state = 'lapsed'" in q)
        self.assertIn("clock_timestamp()", lap_upd)
        self.assertNotIn("now()", lap_upd)

    def test_answer_stamps_post_lock_clock_timestamp_across_unsure_answered_task_and_commit_action(self):
        ask = {
            "ask_id": ASK_ID, "card_id": CARD_ID, "report_id": REPORT_ID,
            "approval_id": APPROVAL_ID, "leaf": "access.entrance",
            "state": "sent", "answer": None, "why": None,
            "created_at": TX_START, "window_ends_at": POST_LOCK + timedelta(hours=1),
            "wire": "fictional_sms", "page_token": TOKEN,
        }

        approved_place = "Aspen Hall west entrance"
        approved_hash = ride_back._hash(ride_back.SMS.replace("{place}", approved_place))

        # 1. unsure -> single post-lock clock_timestamp() stamped on unsure_at (#3446)
        def handler_unsure(sql, _p):
            if sql == "SELECT spine.current_tenant()":
                return (TENANT,)
            if "FROM spine.ride_back_asks a JOIN spine.tenants" in sql:
                return (ASK_ID, CARD_ID, "access.entrance", TOKEN, approved_hash)
            if "SELECT rendering_hash FROM spine.approvals" in sql:
                return (approved_hash,)
            if sql == "SELECT clock_timestamp()":
                return (POST_LOCK,)
            return None

        conn_u = _SeqConn(handler_unsure)
        with (
            mock.patch.object(ride_back, "_lock", return_value=ask),
            mock.patch.object(ride_back, "receivable", return_value=(True, None)),
            mock.patch.object(ride_back, "_place_of", return_value=approved_place),
        ):
            self.assertTrue(
                ride_back.answer(conn_u, tenant_id=TENANT, token=TOKEN, word="unsure")
            )
        unsure_sql, unsure_params = next(
            (q, p) for q, p in conn_u.cur.calls if "SET unsure_at" in q
        )
        self.assertNotIn("now()", unsure_sql)
        self.assertIn(POST_LOCK, unsure_params)

        # 2. second No -> post-lock clock_timestamp() passed to open_task(opened_at=),
        #    answered_at, AND commit_action(staged_at=)
        def handler_no(sql, _p):
            if sql == "SELECT spine.current_tenant()":
                return (TENANT,)
            if "FROM spine.ride_back_asks a JOIN spine.tenants" in sql:
                return (ASK_ID, CARD_ID, "access.entrance", TOKEN, approved_hash)
            if "SELECT rendering_hash FROM spine.approvals" in sql:
                return (approved_hash,)
            if sql == "SELECT clock_timestamp()":
                return (POST_LOCK,)
            if "SELECT count(*) FROM spine.ride_back_asks" in sql:
                return (1,)  # 2nd negative -> triggers open_task
            if "INSERT INTO spine.escalation_tasks" in sql:
                return ("77777777-7777-4777-8777-777777775393",)
            return None

        conn_no = _SeqConn(handler_no)
        commit_calls = []

        def fake_commit(*args, **kwargs):
            commit_calls.append((args, kwargs))

        with (
            mock.patch.object(ride_back, "_lock", return_value=ask),
            mock.patch.object(ride_back, "receivable", return_value=(True, None)),
            mock.patch.object(ride_back, "_place_of", return_value=approved_place),
            mock.patch.object(ride_back, "commit_action", side_effect=fake_commit),
        ):
            self.assertTrue(
                ride_back.answer(conn_no, tenant_id=TENANT, token=TOKEN, word="no")
            )
        self.assertEqual(len(commit_calls), 1)
        self.assertEqual(commit_calls[0][1].get("staged_at"), POST_LOCK)
        task_sql, task_params = next(
            (q, p) for q, p in conn_no.cur.calls if "INSERT INTO spine.escalation_tasks" in q
        )
        self.assertIn("opened_at", task_sql)
        self.assertIn(POST_LOCK, task_params)
        ans_sql, ans_params = next(
            (q, p) for q, p in conn_no.cur.calls if "SET state = 'answered'" in q
        )
        self.assertNotIn("now()", ans_sql)
        self.assertIn(POST_LOCK, ans_params)

    def test_open_task_rejects_naive_subclass_infinity_and_bool_opened_at_before_sql(self):
        class _DatetimeSub(datetime):
            pass

        bad_values = (
            datetime(2026, 12, 15, 16, 0, 0),  # naive datetime
            _DatetimeSub(2026, 12, 15, 16, 0, 0, tzinfo=timezone.utc),  # subclass
            "infinity",
            True,
        )
        for bad in bad_values:
            with self.subTest(opened_at=bad):
                conn = _SeqConn(
                    lambda sql, _p: (_ for _ in ()).throw(
                        AssertionError(f"SQL must not execute for invalid opened_at: {sql}")
                    )
                )
                with self.assertRaisesRegex(
                    ValueError, "opened_at must be a timezone-aware exact datetime"
                ):
                    escalation.open_task(
                        conn.cur,
                        tenant_id=TENANT,
                        card_id=CARD_ID,
                        kind=ride_back.ESCALATION_KIND,
                        opened_at=bad,
                    )
                self.assertEqual(conn.cur.calls, [])


# ═══════════════════════════════════════════════════════════════════════════
# [P1] #3194 — ride_back.py canonical FOR SHARE locking on spine.reports
# ═══════════════════════════════════════════════════════════════════════════
class Issue3194RideBackReportsForShareOfflineTest(unittest.TestCase):
    def test_lock_acquires_cards_then_reports_for_share_then_ask_for_update(self):
        executed: list[str] = []

        def handler(sql, _p):
            executed.append(sql)
            if sql.startswith("SELECT card_id FROM spine.ride_back_asks"):
                return (CARD_ID,)
            if sql.startswith("SELECT 1 FROM spine.cards"):
                return (1,)
            if sql.startswith("SELECT report_id FROM spine.reports"):
                return ("__rows__", [(REPORT_ID,)])
            if "FROM spine.ride_back_asks a" in sql and "FOR UPDATE" in sql:
                return (
                    ASK_ID, CARD_ID, REPORT_ID, APPROVAL_ID, "access.entrance",
                    "approved", None, None, TX_START, None, None, TOKEN,
                )
            raise AssertionError(f"Unexpected SQL in _lock: {sql}")

        conn = _SeqConn(handler)
        got = ride_back._lock(conn.cur, TENANT, ASK_ID)
        self.assertIsNotNone(got)
        card_idx = next(
            i for i, q in enumerate(executed)
            if "FROM spine.cards" in q and "FOR UPDATE" in q
        )
        rep_idx = next(
            i for i, q in enumerate(executed)
            if "FROM spine.reports" in q and "ORDER BY report_id FOR SHARE" in q
        )
        ask_idx = next(
            i for i, q in enumerate(executed)
            if "FROM spine.ride_back_asks a" in q and "FOR UPDATE" in q
        )
        self.assertLess(card_idx, rep_idx)
        self.assertLess(rep_idx, ask_idx)

    def test_approve_locks_reports_for_share_after_card_and_before_askable(self):
        order: list[str] = []

        def handler(sql, _p):
            if sql == "SELECT spine.current_tenant()":
                return (TENANT,)
            if sql == "SHOW TRANSACTION_ISOLATION" or sql.upper() == "SHOW TRANSACTION_ISOLATION":
                return ("read committed",)
            if "LOCK TABLE spine.operator_roles" in sql:
                return None
            if "FROM spine.operators o" in sql:
                return (True,)
            if "FROM spine.operator_roles" in sql:
                return (False,)
            if sql.startswith("SELECT synthetic FROM spine.tenants"):
                return (True,)
            if sql.startswith("SELECT 1 FROM spine.cards") and "FOR UPDATE" in sql:
                order.append("cards_for_update")
                return (1,)
            if sql.startswith("SELECT report_id FROM spine.reports"):
                if "ORDER BY report_id FOR SHARE" in sql:
                    order.append("reports_for_share")
                else:
                    order.append("reports_select_id")
                return (REPORT_ID,)
            if sql.startswith("SELECT EXISTS (SELECT 1 FROM spine.reports"):
                return (False,)
            if sql.startswith("SELECT implicated_refs FROM spine.cards"):
                return (None,)
            if sql == "SELECT clock_timestamp()":
                return (POST_LOCK,)
            if sql.startswith("INSERT INTO spine.approvals"):
                return (APPROVAL_ID,)
            if sql.startswith("INSERT INTO spine.ride_back_asks"):
                return (ASK_ID,)
            if sql.startswith("INSERT INTO spine.event_staging"):
                return ("88888888-8888-4888-8888-888888885393", POST_LOCK)
            raise AssertionError(f"Unexpected SQL in approve: {sql}")

        def fake_askable(*_a, **_kw):
            order.append("askable")
            return (True, None)

        conn = _SeqConn(handler)
        with (
            mock.patch.object(ride_back, "askable", side_effect=fake_askable),
            mock.patch.object(ride_back, "newest_ask", return_value=None),
            mock.patch.object(ride_back, "_escalation_open", return_value=False),
            mock.patch.object(
                ride_back,
                "leaf_class_and_source",
                return_value=("access.entrance", "machine", "reporter_ride_back", {}),
            ),
            mock.patch.object(ride_back, "words", return_value="Fictional SMS"),
        ):
            out = ride_back.approve(
                conn,
                tenant_id=TENANT,
                card_id=CARD_ID,
                approver_ref="dean-rivera",
                reason="Fictional: confirm fix held.",
            )
        self.assertEqual(out["state"], "approved")
        self.assertEqual(
            order[:3],
            ["cards_for_update", "reports_for_share", "askable"],
        )


if __name__ == "__main__":
    unittest.main()
